from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.models.procurement import (
    AuditLog,
    BenchmarkRun,
    Commitment,
    ProcurementOutcome,
    ProcurementRequest,
    Quotation,
    Vendor,
)
from app.services.cost_engine import compute_vendor_metrics


def seed_demo_workspace(db: Session, org_id: str, force_reset: bool = False) -> dict:
    """
    Seed clearly labelled synthetic demonstration data for the 3-stage NEGOTIA AI demo:
    Stage 1: Hidden Cost Problem (Supplier A ₹45k + ₹14k = ₹59k vs Supplier B ₹48k + ₹1k = ₹49k)
    Stage 2: Experience Retention
    Stage 3: Adaptive Vendor Rehabilitation
    """
    existing = db.query(Vendor).filter(Vendor.org_id == org_id, Vendor.is_demo.is_(True)).count()
    if existing > 0 and not force_reset:
        return {"seeded": False, "message": "Demo data already present."}

    if force_reset:
        db.query(Quotation).filter(Quotation.org_id == org_id, Quotation.is_demo.is_(True)).delete()
        db.query(Commitment).filter(Commitment.org_id == org_id, Commitment.is_demo.is_(True)).delete()
        db.query(ProcurementOutcome).filter(
            ProcurementOutcome.org_id == org_id, ProcurementOutcome.is_demo.is_(True)
        ).delete()
        db.query(ProcurementRequest).filter(
            ProcurementRequest.org_id == org_id, ProcurementRequest.is_demo.is_(True)
        ).delete()
        db.query(Vendor).filter(Vendor.org_id == org_id, Vendor.is_demo.is_(True)).delete()
        db.commit()

    now = datetime.now(timezone.utc)

    vendors = [
        Vendor(
            id=f"{org_id}-vendor-a",
            org_id=org_id,
            name="Apex Precision Components (Supplier A)",
            category="CNC Machined Assemblies",
            reliability_score=0.42,
            on_time_rate=0.50,
            quality_acceptance_rate=0.50,
            rehabilitation_status="flagged",
            notes="[SYNTHETIC DEMO] Lowest upfront bidder with historical rework and late-delivery penalties.",
            is_demo=True,
        ),
        Vendor(
            id=f"{org_id}-vendor-b",
            org_id=org_id,
            name="Bharat Industrial Works (Supplier B)",
            category="CNC Machined Assemblies",
            reliability_score=0.95,
            on_time_rate=1.0,
            quality_acceptance_rate=1.0,
            rehabilitation_status="stable",
            notes="[SYNTHETIC DEMO] Consistent on-time delivery and minimal post-delivery variance.",
            is_demo=True,
        ),
        Vendor(
            id=f"{org_id}-vendor-c",
            org_id=org_id,
            name="Crestline Alloys (Supplier C)",
            category="CNC Machined Assemblies",
            reliability_score=0.88,
            on_time_rate=0.90,
            quality_acceptance_rate=0.95,
            rehabilitation_status="stable",
            notes="[SYNTHETIC DEMO] Premium pricing with dependable quality and minor freight surcharges.",
            is_demo=True,
        ),
    ]
    db.add_all(vendors)

    req_main = ProcurementRequest(
        id=f"{org_id}-req-demo-1",
        org_id=org_id,
        title="Q4 Precision Valve Housing Batch (500 Units) [Demo]",
        category="CNC Machined Assemblies",
        quantity=500,
        budget_limit=55000.0,
        delivery_deadline_days=14,
        status="awaiting_approval",
        recommended_vendor_id=f"{org_id}-vendor-b",
        created_by="previous-manager-ananya",
        is_demo=True,
        created_at=now - timedelta(hours=2),
    )
    db.add(req_main)

    quotations = [
        Quotation(
            id=f"{org_id}-q-a1",
            org_id=org_id,
            request_id=req_main.id,
            vendor_id=f"{org_id}-vendor-a",
            quoted_price=45000.0,
            shipping_cost=0.0,
            additional_charges=0.0,
            confirmed_discount=0.0,
            delivery_days=12,
            warranty_months=12,
            payment_terms="50% Advance, 50% on Dispatch",
            replacement_policy="14-day inspection window; buyer bears return freight",
            notes="[SYNTHETIC DEMO] Aggressive upfront pricing; standard 12-month warranty.",
            source_type="csv",
            is_demo=True,
        ),
        Quotation(
            id=f"{org_id}-q-b1",
            org_id=org_id,
            request_id=req_main.id,
            vendor_id=f"{org_id}-vendor-b",
            quoted_price=48000.0,
            shipping_cost=0.0,
            additional_charges=0.0,
            confirmed_discount=0.0,
            delivery_days=12,
            warranty_months=18,
            payment_terms="Net 30",
            replacement_policy="Zero-cost 48-hour defect replacement",
            notes="[SYNTHETIC DEMO] Includes CMM inspection certificate and 18-month warranty.",
            source_type="pdf",
            is_demo=True,
        ),
        Quotation(
            id=f"{org_id}-q-c1",
            org_id=org_id,
            request_id=req_main.id,
            vendor_id=f"{org_id}-vendor-c",
            quoted_price=52000.0,
            shipping_cost=0.0,
            additional_charges=0.0,
            confirmed_discount=0.0,
            delivery_days=14,
            warranty_months=24,
            payment_terms="Net 45",
            replacement_policy="Full 24-month replacement SLA",
            notes="[SYNTHETIC DEMO] Premium alloy grade with extended Net 45 terms.",
            source_type="manual",
            is_demo=True,
        ),
    ]
    db.add_all(quotations)

    # Historical verified outcomes producing exact ₹14,000 / ₹1,000 / ₹2,000 hidden cost averages
    outcomes = [
        ProcurementOutcome(
            id=f"{org_id}-out-a-hist1",
            org_id=org_id,
            vendor_id=f"{org_id}-vendor-a",
            quoted_price=44000.0,
            final_price=58000.0,
            promised_delivery_days=12,
            actual_delivery_days=21,
            quality_accepted=False,
            additional_expenses=2000.0,
            rework_cost=8000.0,
            delivery_delay_cost=4000.0,
            negotiation_strategy_used="Price-only discount push without SLA penalty",
            negotiation_succeeded=False,
            human_decision="verified",
            verified_by="previous-manager-ananya",
            notes="[SYNTHETIC DEMO] 18% batch tolerance failure caused ₹8,000 rework and 9-day line delay.",
            is_demo=True,
            created_at=now - timedelta(days=90),
        ),
        ProcurementOutcome(
            id=f"{org_id}-out-a-hist2",
            org_id=org_id,
            vendor_id=f"{org_id}-vendor-a",
            quoted_price=45000.0,
            final_price=59000.0,
            promised_delivery_days=12,
            actual_delivery_days=19,
            quality_accepted=False,
            additional_expenses=2000.0,
            rework_cost=8000.0,
            delivery_delay_cost=4000.0,
            negotiation_strategy_used="Verbal delivery assurance without escrow",
            negotiation_succeeded=False,
            human_decision="verified",
            verified_by="previous-manager-ananya",
            notes="[SYNTHETIC DEMO] Repeat surface-finish rejection; ₹14,000 total hidden overrun.",
            is_demo=True,
            created_at=now - timedelta(days=45),
        ),
        ProcurementOutcome(
            id=f"{org_id}-out-b-hist1",
            org_id=org_id,
            vendor_id=f"{org_id}-vendor-b",
            quoted_price=47500.0,
            final_price=48500.0,
            promised_delivery_days=14,
            actual_delivery_days=13,
            quality_accepted=True,
            additional_expenses=1000.0,
            rework_cost=0.0,
            delivery_delay_cost=0.0,
            negotiation_strategy_used="SLA-backed Net 30 + CMM report requirement",
            negotiation_succeeded=True,
            human_decision="verified",
            verified_by="previous-manager-ananya",
            notes="[SYNTHETIC DEMO] Delivered 1 day early; ₹1,000 minor palletization fee only.",
            is_demo=True,
            created_at=now - timedelta(days=60),
        ),
        ProcurementOutcome(
            id=f"{org_id}-out-c-hist1",
            org_id=org_id,
            vendor_id=f"{org_id}-vendor-c",
            quoted_price=51500.0,
            final_price=53500.0,
            promised_delivery_days=14,
            actual_delivery_days=14,
            quality_accepted=True,
            additional_expenses=2000.0,
            rework_cost=0.0,
            delivery_delay_cost=0.0,
            negotiation_strategy_used="Extended Net 45 payment terms trade-off",
            negotiation_succeeded=True,
            human_decision="verified",
            verified_by="previous-manager-ananya",
            notes="[SYNTHETIC DEMO] Zero defects; ₹2,000 specialized crate handling.",
            is_demo=True,
            created_at=now - timedelta(days=50),
        ),
    ]
    db.add_all(outcomes)

    commitments = [
        Commitment(
            id=f"{org_id}-comm-a1",
            org_id=org_id,
            vendor_id=f"{org_id}-vendor-a",
            request_id=req_main.id,
            commitment_type="delivery",
            description="Guaranteed 12-day dispatch with zero tolerance defects",
            promised_value="12 days / 0% defect",
            due_date=(now - timedelta(days=30)).strftime("%Y-%m-%d"),
            status="violated",
            verified_value="19 days / 18% rework",
            evidence_note="[SYNTHETIC DEMO] Verified receiving inspection report #QC-409.",
            is_demo=True,
        ),
        Commitment(
            id=f"{org_id}-comm-b1",
            org_id=org_id,
            vendor_id=f"{org_id}-vendor-b",
            request_id=req_main.id,
            commitment_type="quality",
            description="CMM dimensional inspection report included with every lot",
            promised_value="100% CMM pass",
            due_date=(now - timedelta(days=45)).strftime("%Y-%m-%d"),
            status="fulfilled",
            verified_value="100% pass (13 days)",
            evidence_note="[SYNTHETIC DEMO] Verified incoming QA log #QA-882.",
            is_demo=True,
        ),
        Commitment(
            id=f"{org_id}-comm-c1",
            org_id=org_id,
            vendor_id=f"{org_id}-vendor-c",
            request_id=req_main.id,
            commitment_type="warranty",
            description="24-month replacement SLA on structural alloy fatigue",
            promised_value="24 months",
            due_date=(now + timedelta(days=14)).strftime("%Y-%m-%d"),
            status="pending",
            evidence_note="Active warranty coverage.",
            is_demo=True,
        ),
    ]
    db.add_all(commitments)

    # Refresh vendor metrics deterministically
    db.flush()
    for v in vendors:
        v_outs = [o for o in outcomes if o.vendor_id == v.id]
        m = compute_vendor_metrics(v_outs)
        v.reliability_score = float(m["reliability_score"])
        v.on_time_rate = float(m["on_time_rate"])
        v.quality_acceptance_rate = float(m["quality_acceptance_rate"])
        v.rehabilitation_status = str(m["rehabilitation_status"])

    db.add(
        AuditLog(
            org_id=org_id,
            actor="system",
            action="seed_demo_workspace",
            entity_type="organization",
            entity_id=org_id,
            details_json='{"stage": 1, "synthetic": true}',
        )
    )
    db.commit()
    return {"seeded": True, "request_id": req_main.id, "vendors": len(vendors)}


def apply_rehabilitation_stage(db: Session, org_id: str) -> dict:
    """
    Stage 3 Demo Trigger: Introduce 2 recent verified clean outcomes for Supplier A
    demonstrating process overhaul, then create a follow-up procurement request.
    """
    now = datetime.now(timezone.utc)
    vendor_a = db.query(Vendor).filter(Vendor.id == f"{org_id}-vendor-a").first()
    if not vendor_a:
        seed_demo_workspace(db, org_id)
        vendor_a = db.query(Vendor).filter(Vendor.id == f"{org_id}-vendor-a").first()

    new_outcomes = [
        ProcurementOutcome(
            id=f"{org_id}-out-a-rehab-{int(now.timestamp())}-1",
            org_id=org_id,
            vendor_id=vendor_a.id,
            quoted_price=45000.0,
            final_price=45000.0,
            promised_delivery_days=12,
            actual_delivery_days=11,
            quality_accepted=True,
            additional_expenses=0.0,
            rework_cost=0.0,
            delivery_delay_cost=0.0,
            negotiation_strategy_used="ISO-9001 audited pilot with milestone escrow",
            negotiation_succeeded=True,
            human_decision="verified",
            verified_by="new-manager-rohan",
            notes="[SYNTHETIC DEMO] Post-rehabilitation pilot order: 100% QC pass, delivered 1 day early.",
            is_demo=True,
            created_at=now - timedelta(days=10),
        ),
        ProcurementOutcome(
            id=f"{org_id}-out-a-rehab-{int(now.timestamp())}-2",
            org_id=org_id,
            vendor_id=vendor_a.id,
            quoted_price=45000.0,
            final_price=45000.0,
            promised_delivery_days=12,
            actual_delivery_days=12,
            quality_accepted=True,
            additional_expenses=0.0,
            rework_cost=0.0,
            delivery_delay_cost=0.0,
            negotiation_strategy_used="SLA-backed repeat order",
            negotiation_succeeded=True,
            human_decision="verified",
            verified_by="new-manager-rohan",
            notes="[SYNTHETIC DEMO] Second consecutive zero-defect, on-time delivery after CNC line upgrade.",
            is_demo=True,
            created_at=now - timedelta(days=2),
        ),
    ]
    db.add_all(new_outcomes)
    db.flush()

    all_a_outcomes = (
        db.query(ProcurementOutcome)
        .filter(ProcurementOutcome.org_id == org_id, ProcurementOutcome.vendor_id == vendor_a.id)
        .all()
    )
    m = compute_vendor_metrics(all_a_outcomes)
    vendor_a.reliability_score = float(m["reliability_score"])
    vendor_a.on_time_rate = float(m["on_time_rate"])
    vendor_a.quality_acceptance_rate = float(m["quality_acceptance_rate"])
    vendor_a.rehabilitation_status = str(m["rehabilitation_status"])

    # Create follow-up request with same quotations to observe recommendation shift
    rehab_req_id = f"{org_id}-req-demo-rehab"
    existing_req = db.query(ProcurementRequest).filter(ProcurementRequest.id == rehab_req_id).first()
    if not existing_req:
        req2 = ProcurementRequest(
            id=rehab_req_id,
            org_id=org_id,
            title="Q1 Precision Valve Housing Re-Order (Post-Rehabilitation) [Demo]",
            category="CNC Machined Assemblies",
            quantity=500,
            budget_limit=55000.0,
            delivery_deadline_days=14,
            status="awaiting_approval",
            created_by="new-manager-rohan",
            is_demo=True,
            created_at=now,
        )
        db.add(req2)
        db.add_all(
            [
                Quotation(
                    id=f"{org_id}-q-rehab-a",
                    org_id=org_id,
                    request_id=rehab_req_id,
                    vendor_id=f"{org_id}-vendor-a",
                    quoted_price=45000.0,
                    delivery_days=12,
                    warranty_months=12,
                    payment_terms="Net 30",
                    notes="[SYNTHETIC DEMO] Upgraded 12-month warranty & Net 30 post-rehabilitation.",
                    source_type="csv",
                    is_demo=True,
                ),
                Quotation(
                    id=f"{org_id}-q-rehab-b",
                    org_id=org_id,
                    request_id=rehab_req_id,
                    vendor_id=f"{org_id}-vendor-b",
                    quoted_price=48000.0,
                    delivery_days=12,
                    warranty_months=18,
                    payment_terms="Net 30",
                    notes="[SYNTHETIC DEMO] Standard quote.",
                    source_type="pdf",
                    is_demo=True,
                ),
                Quotation(
                    id=f"{org_id}-q-rehab-c",
                    org_id=org_id,
                    request_id=rehab_req_id,
                    vendor_id=f"{org_id}-vendor-c",
                    quoted_price=52000.0,
                    delivery_days=14,
                    warranty_months=24,
                    payment_terms="Net 45",
                    notes="[SYNTHETIC DEMO] Standard quote.",
                    source_type="manual",
                    is_demo=True,
                ),
            ]
        )

    db.commit()
    return {
        "rehabilitated_vendor_id": vendor_a.id,
        "new_status": vendor_a.rehabilitation_status,
        "new_reliability_score": vendor_a.reliability_score,
        "follow_up_request_id": rehab_req_id,
    }
