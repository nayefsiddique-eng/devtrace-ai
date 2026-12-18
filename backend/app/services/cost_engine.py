from datetime import datetime
from typing import Sequence
from app.models.procurement import ProcurementOutcome, Quotation, Vendor
from app.schemas.procurement import CostAssumption, TCOBreakdown


def _naive_dt(dt: datetime | None) -> datetime:
    if dt is None:
        return datetime.min
    return dt.replace(tzinfo=None) if dt.tzinfo is not None else dt


def compute_recency_weighted_hidden_costs(
    outcomes: Sequence[ProcurementOutcome],
) -> tuple[float, float, float]:
    """
    Compute recency-weighted historical rework, delivery delay, and additional expenses
    from verified procurement outcomes. More recent outcomes carry higher weight so
    rehabilitated vendors are not permanently penalized for outdated incidents.
    Returns (rework_cost, delay_cost, additional_expenses).
    """
    verified = [o for o in outcomes if o.human_decision in {"verified", "approved", "modified"}]
    if not verified:
        return 0.0, 0.0, 0.0

    # Sort oldest -> newest
    ordered = sorted(verified, key=lambda o: _naive_dt(o.created_at))
    n = len(ordered)
    # Exponentially increasing weights: 1, 2, 4, ... (capped for numerical stability)
    weights = [2.0 ** min(i, 6) for i in range(n)]
    total_w = sum(weights)

    rework = sum(o.rework_cost * w for o, w in zip(ordered, weights)) / total_w
    delay = sum(o.delivery_delay_cost * w for o, w in zip(ordered, weights)) / total_w
    extra = sum(o.additional_expenses * w for o, w in zip(ordered, weights)) / total_w
    return round(rework, 2), round(delay, 2), round(extra, 2)


def compute_vendor_metrics(outcomes: Sequence[ProcurementOutcome]) -> dict[str, float | str]:
    """Deterministically compute reliability, on-time rate, quality rate, and rehabilitation status."""
    verified = [o for o in outcomes if o.human_decision in {"verified", "approved", "modified"}]
    if not verified:
        return {
            "reliability_score": 0.70,
            "on_time_rate": 0.75,
            "quality_acceptance_rate": 0.80,
            "rehabilitation_status": "insufficient_history",
        }

    ordered = sorted(verified, key=lambda o: _naive_dt(o.created_at))
    n = len(ordered)
    weights = [2.0 ** min(i, 6) for i in range(n)]
    total_w = sum(weights)

    on_time = (
        sum((1.0 if o.actual_delivery_days <= o.promised_delivery_days else 0.0) * w for o, w in zip(ordered, weights))
        / total_w
    )
    quality = sum((1.0 if o.quality_accepted else 0.0) * w for o, w in zip(ordered, weights)) / total_w

    # Cost predictability penalty based on ratio of hidden costs to final price
    hidden_ratios = [
        min(1.0, (o.rework_cost + o.delivery_delay_cost + o.additional_expenses) / max(o.final_price, 1.0))
        for o in ordered
    ]
    avg_hidden_ratio = sum(r * w for r, w in zip(hidden_ratios, weights)) / total_w
    reliability = max(0.1, min(0.99, (0.45 * on_time) + (0.45 * quality) + (0.10 * (1.0 - avg_hidden_ratio))))

    # Detect rehabilitation: earlier failures followed by >= 2 recent clean deliveries
    rehab_status = "stable"
    if n >= 3:
        early_failures = any((not o.quality_accepted) or o.actual_delivery_days > o.promised_delivery_days for o in ordered[:-2])
        recent_clean = all(o.quality_accepted and o.actual_delivery_days <= o.promised_delivery_days for o in ordered[-2:])
        if early_failures and recent_clean:
            rehab_status = "rehabilitated"
        elif reliability < 0.60:
            rehab_status = "flagged"
        elif early_failures and ordered[-1].quality_accepted:
            rehab_status = "rehabilitating"
    elif reliability < 0.60:
        rehab_status = "flagged"

    return {
        "reliability_score": round(reliability, 3),
        "on_time_rate": round(on_time, 3),
        "quality_acceptance_rate": round(quality, 3),
        "rehabilitation_status": rehab_status,
    }


def calculate_tco_comparisons(
    quotations: Sequence[Quotation],
    vendors_by_id: dict[str, Vendor],
    outcomes_by_vendor: dict[str, list[ProcurementOutcome]],
    hidden_cost_overrides: dict[str, float] | None = None,
    replacement_guarantee_vendors: set[str] | None = None,
) -> list[TCOBreakdown]:
    """
    Deterministic True Cost Intelligence Engine.
    Never uses an LLM for arithmetic. Distinguishes confirmed costs, historical observations,
    and future estimates with explicit assumptions.
    """
    overrides = hidden_cost_overrides or {}
    guarantees = replacement_guarantee_vendors or set()
    items: list[TCOBreakdown] = []

    for q in quotations:
        vendor = vendors_by_id[q.vendor_id]
        outcomes = outcomes_by_vendor.get(q.vendor_id, [])

        rework, delay, extra = compute_recency_weighted_hidden_costs(outcomes)
        # If vendor has a replacement guarantee (e.g. counterfactual), rework is covered
        if q.vendor_id in guarantees:
            rework = 0.0

        historical_hidden = round(rework + delay + extra, 2)
        if q.vendor_id in overrides:
            historical_hidden = round(overrides[q.vendor_id], 2)
            rework = round(historical_hidden * 0.6, 2)
            delay = round(historical_hidden * 0.4, 2)
            extra = 0.0

        # Expected replacement exposure if warranty < 12 months and no guarantee
        replacement_exposure = 0.0
        if q.vendor_id not in guarantees and q.warranty_months < 12 and outcomes:
            avg_fail_rate = 1.0 - float(compute_vendor_metrics(outcomes)["quality_acceptance_rate"])
            replacement_exposure = round(q.quoted_price * avg_fail_rate * 0.15, 2)

        total_adjusted = round(
            q.quoted_price
            + q.shipping_cost
            + q.additional_charges
            + historical_hidden
            + replacement_exposure
            - q.confirmed_discount,
            2,
        )

        assumptions: list[CostAssumption] = [
            CostAssumption(
                label="Quoted Base Price",
                amount_inr=round(q.quoted_price, 2),
                category="confirmed_cost",
                rationale=f"Supplier quotation ({q.source_type}) valid for {q.payment_terms}.",
            )
        ]
        if q.shipping_cost > 0:
            assumptions.append(
                CostAssumption(
                    label="Shipping & Freight",
                    amount_inr=round(q.shipping_cost, 2),
                    category="confirmed_cost",
                    rationale="Explicit freight line item on quotation.",
                )
            )
        if q.additional_charges > 0:
            assumptions.append(
                CostAssumption(
                    label="Handling / Surcharges",
                    amount_inr=round(q.additional_charges, 2),
                    category="confirmed_cost",
                    rationale="Explicit ancillary charges stated in quotation.",
                )
            )
        if q.confirmed_discount > 0:
            assumptions.append(
                CostAssumption(
                    label="Confirmed Discount",
                    amount_inr=-round(q.confirmed_discount, 2),
                    category="confirmed_discount",
                    rationale="Contractually confirmed discount applied to quotation.",
                )
            )
        if historical_hidden > 0:
            assumptions.append(
                CostAssumption(
                    label="Recency-Weighted Historical Hidden Costs",
                    amount_inr=historical_hidden,
                    category="historical_observation",
                    rationale=(
                        f"Derived from {len(outcomes)} verified past outcome(s): "
                        f"rework ₹{rework:,.0f}, delay ₹{delay:,.0f}, ancillary ₹{extra:,.0f}."
                    ),
                )
            )
        if replacement_exposure > 0:
            assumptions.append(
                CostAssumption(
                    label="Warranty Gap Replacement Exposure",
                    amount_inr=replacement_exposure,
                    category="future_estimate",
                    rationale=f"Warranty is {q.warranty_months} months (<12m); estimated 15% defect exposure.",
                )
            )

        metrics = compute_vendor_metrics(outcomes)
        items.append(
            TCOBreakdown(
                vendor_id=vendor.id,
                vendor_name=vendor.name,
                quoted_price=round(q.quoted_price, 2),
                shipping_cost=round(q.shipping_cost, 2),
                additional_charges=round(q.additional_charges, 2),
                historical_rework_cost=rework,
                historical_delay_cost=delay,
                expected_replacement_cost=replacement_exposure,
                confirmed_discount=round(q.confirmed_discount, 2),
                total_historical_hidden_cost=historical_hidden,
                total_adjusted_cost=total_adjusted,
                price_rank=1,
                tco_rank=1,
                reliability_score=float(metrics["reliability_score"]),
                rehabilitation_status=str(metrics["rehabilitation_status"]),
                assumptions=assumptions,
            )
        )

    # Assign deterministic ranks
    by_price = sorted(items, key=lambda x: x.quoted_price)
    for idx, item in enumerate(by_price, start=1):
        item.price_rank = idx

    by_tco = sorted(items, key=lambda x: x.total_adjusted_cost)
    for idx, item in enumerate(by_tco, start=1):
        item.tco_rank = idx

    return by_tco
