import logging
from datetime import datetime, timezone
from typing import Any
from hindsight_client import Hindsight
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.procurement import ProcurementOutcome, Vendor
from app.schemas.procurement import MemoryEvidenceItem, MemoryTransparencyPayload
from app.security.sanitizer import sanitize_untrusted_text

logger = logging.getLogger(__name__)


VERIFIED_DECISIONS = ("verified", "approved", "modified")


class HindsightService:
    """
    Central Vectorize Hindsight integration layer.
    Enforces org-isolated memory banks, provenance metadata, temporal timestamps,
    and prompt-injection sanitization on retrieved memories.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: Hindsight | None = None

    def get_bank_id(self, org_id: str) -> str:
        return f"{self.settings.hindsight_bank_prefix}-{org_id}"

    def _get_client(self) -> Hindsight:
        if self._client is None:
            self._client = Hindsight(
                base_url=self.settings.hindsight_base_url,
                api_key=self.settings.hindsight_api_key or None,
                timeout=self.settings.hindsight_timeout_seconds,
            )
        return self._client

    async def check_health(self) -> dict[str, Any]:
        try:
            client = self._get_client()
            version = await client.aget_version()
            return {
                "connected": True,
                "base_url": self.settings.hindsight_base_url,
                "version": str(getattr(version, "version", "connected")),
            }
        except Exception as exc:
            return {
                "connected": False,
                "base_url": self.settings.hindsight_base_url,
                "error": str(exc)[:200],
            }

    async def ensure_bank(self, org_id: str) -> bool:
        bank_id = self.get_bank_id(org_id)
        try:
            client = self._get_client()
            await client.acreate_bank(
                bank_id=bank_id,
                name=f"NEGOTIA AI Procurement Memory ({org_id})",
                mission=(
                    "Retain verified procurement outcomes, supplier commitments, hidden costs, "
                    "negotiation strategies, and supplier rehabilitation evidence."
                ),
            )
            return True
        except Exception as exc:
            logger.debug("Hindsight ensure_bank skipped/unavailable for %s: %s", bank_id, exc)
            return False

    async def retain_outcome(
        self,
        org_id: str,
        vendor: Vendor,
        outcome: ProcurementOutcome,
        category: str,
    ) -> tuple[bool, str | None]:
        """
        Retain a verified procurement outcome into the org's Hindsight memory bank.
        Unverified or rejected claims are never retained as authoritative experience.
        """
        if outcome.human_decision not in VERIFIED_DECISIONS:
            logger.info("Skipping Hindsight retention for non-verified outcome %s (%s)", outcome.id, outcome.human_decision)
            return False, None

        bank_id = self.get_bank_id(org_id)
        total_hidden = outcome.rework_cost + outcome.delivery_delay_cost + outcome.additional_expenses
        on_time = outcome.actual_delivery_days <= outcome.promised_delivery_days
        content = (
            f"Verified Procurement Outcome [{outcome.id}] for Vendor {vendor.name} (ID: {vendor.id}) "
            f"in category '{category}'. "
            f"Quoted price: INR {outcome.quoted_price:,.2f}. Final price: INR {outcome.final_price:,.2f}. "
            f"Promised delivery: {outcome.promised_delivery_days} days; Actual delivery: {outcome.actual_delivery_days} days "
            f"({'ON_TIME' if on_time else 'LATE'}). "
            f"Quality accepted: {outcome.quality_accepted}. "
            f"Hidden costs: rework INR {outcome.rework_cost:,.2f}, delay penalty INR {outcome.delivery_delay_cost:,.2f}, "
            f"additional expenses INR {outcome.additional_expenses:,.2f} (Total hidden: INR {total_hidden:,.2f}). "
            f"Negotiation strategy used: '{outcome.negotiation_strategy_used or 'Standard'}' "
            f"(Succeeded: {outcome.negotiation_succeeded}). "
            f"Verified by: {outcome.verified_by}. Notes: {outcome.notes}"
        )
        tags = [
            f"vendor:{vendor.id}",
            f"category:{category.lower().replace(' ', '_')}",
            f"decision:{outcome.human_decision}",
            "quality:pass" if outcome.quality_accepted else "quality:fail",
        ]
        metadata = {
            "org_id": org_id,
            "vendor_id": vendor.id,
            "vendor_name": vendor.name,
            "outcome_id": outcome.id,
            "category": category,
            "verified_by": outcome.verified_by,
            "total_hidden_inr": str(total_hidden),
        }
        ts = outcome.created_at or datetime.now(timezone.utc)

        try:
            await self.ensure_bank(org_id)
            client = self._get_client()
            resp = await client.aretain(
                bank_id=bank_id,
                content=content,
                timestamp=ts,
                context=f"verified_procurement_outcome:{vendor.id}",
                document_id=outcome.id,
                metadata=metadata,
                tags=tags,
            )
            mem_id = str(getattr(resp, "operation_id", None) or outcome.id)
            return True, mem_id
        except Exception as exc:
            if self.settings.hindsight_strict_live:
                raise RuntimeError(f"HINDSIGHT_STRICT_LIVE=true: retain failed: {exc}") from exc
            logger.warning("Hindsight retain failed (falling back to SQLite record): %s", exc)
            return False, None

    async def recall_and_reflect(
        self,
        db: Session,
        org_id: str,
        query: str,
        vendor_ids: list[str],
        category: str,
    ) -> MemoryTransparencyPayload:
        """
        Recall relevant historical experiences and reflect on contradictions / rehabilitation
        using Hindsight's `arecall` and `areflect`. Falls back transparently to verified
        SQLite records if the Hindsight server is unreachable.
        """
        bank_id = self.get_bank_id(org_id)
        retrieved: list[MemoryEvidenceItem] = []
        contradictions: list[str] = []
        reflection_summary = ""
        hindsight_connected = False

        try:
            client = self._get_client()
            vendor_tags = [f"vendor:{vid}" for vid in vendor_ids] if vendor_ids else None
            recall_resp = await client.arecall(
                bank_id=bank_id,
                query=query,
                budget="mid",
                max_tokens=2048,
                include_entities=True,
                include_source_facts=True,
                tags=vendor_tags,
                tags_match="any",
            )
            hindsight_connected = True
            for res in recall_resp.results:
                clean_text, _ = sanitize_untrusted_text(res.text, max_length=1200)
                retrieved.append(
                    MemoryEvidenceItem(
                        memory_id=res.id,
                        text=clean_text,
                        memory_type=res.type or "experience",
                        timestamp=res.occurred_start or res.mentioned_at,
                        source="hindsight",
                        relevance_reason=res.context or "TEMPR semantic + temporal + entity match",
                        tags=res.tags or [],
                    )
                )

            reflect_resp = await client.areflect(
                bank_id=bank_id,
                query=(
                    f"{query}\n\nAnalyze verified procurement outcomes, hidden costs, failed vs successful "
                    "negotiation strategies, and whether any vendor's recent verified outcomes contradict "
                    "older failures (rehabilitation). Cite specific evidence."
                ),
                budget="low",
                context=f"org={org_id};category={category}",
                include_facts=True,
            )
            clean_reflect, _ = sanitize_untrusted_text(reflect_resp.text, max_length=2500)
            reflection_summary = clean_reflect
        except Exception as exc:
            if self.settings.hindsight_strict_live:
                raise RuntimeError(f"HINDSIGHT_STRICT_LIVE=true: recall/reflect failed: {exc}") from exc
            logger.info("Hindsight live recall/reflect unavailable (%s); using verified DB fallback.", exc)

        # If Hindsight is not running, build transparent fallback from verified SQLite outcomes only
        if not hindsight_connected:
            outcomes = (
                db.query(ProcurementOutcome)
                .filter(
                    ProcurementOutcome.org_id == org_id,
                    ProcurementOutcome.human_decision.in_(VERIFIED_DECISIONS),
                    ProcurementOutcome.vendor_id.in_(vendor_ids) if vendor_ids else True,
                )
                .order_by(ProcurementOutcome.created_at.asc())
                .all()
            )
            vendors = {
                v.id: v
                for v in db.query(Vendor).filter(Vendor.org_id == org_id).all()
            }
            for o in outcomes:
                v_name = vendors[o.vendor_id].name if o.vendor_id in vendors else o.vendor_id
                hidden = o.rework_cost + o.delivery_delay_cost + o.additional_expenses
                on_time = o.actual_delivery_days <= o.promised_delivery_days
                retrieved.append(
                    MemoryEvidenceItem(
                        memory_id=o.hindsight_memory_id or o.id,
                        text=(
                            f"{v_name}: Quoted ₹{o.quoted_price:,.0f}, Final ₹{o.final_price:,.0f}, "
                            f"Delivery {o.actual_delivery_days}/{o.promised_delivery_days}d "
                            f"({'on-time' if on_time else 'late'}), Quality {'accepted' if o.quality_accepted else 'rejected'}, "
                            f"Hidden cost ₹{hidden:,.0f}. Strategy: {o.negotiation_strategy_used or 'N/A'}."
                        ),
                        memory_type="verified_outcome",
                        timestamp=o.created_at.isoformat() if o.created_at else None,
                        source="sqlite_verified_fallback",
                        relevance_reason=f"Verified outcome for {v_name}",
                        tags=[f"vendor:{o.vendor_id}", f"decision:{o.human_decision}"],
                    )
                )

        # Detect contradictions / rehabilitation across chronological verified outcomes
        for vid in vendor_ids:
            v_outcomes = (
                db.query(ProcurementOutcome)
                .filter(
                    ProcurementOutcome.org_id == org_id,
                    ProcurementOutcome.vendor_id == vid,
                    ProcurementOutcome.human_decision.in_(VERIFIED_DECISIONS),
                )
                .order_by(ProcurementOutcome.created_at.asc())
                .all()
            )
            if len(v_outcomes) >= 3:
                early_bad = any((not o.quality_accepted) or o.actual_delivery_days > o.promised_delivery_days for o in v_outcomes[:-2])
                recent_good = all(o.quality_accepted and o.actual_delivery_days <= o.promised_delivery_days for o in v_outcomes[-2:])
                if early_bad and recent_good:
                    v_obj = db.query(Vendor).filter(Vendor.id == vid).first()
                    v_name = v_obj.name if v_obj else vid
                    msg = (
                        f"Contradictory recent evidence for {v_name}: earlier quality/delivery failures "
                        f"are contradicted by {len(v_outcomes[-2:])} consecutive clean, on-time verified deliveries."
                    )
                    contradictions.append(msg)
                    for item in retrieved:
                        if f"vendor:{vid}" in item.tags or v_name in item.text:
                            item.contradicts_prior = True

        # Confidence & abstention assessment
        if len(retrieved) == 0:
            confidence = "insufficient_evidence"
            abstention = True
            abstention_reason = (
                "No verified historical procurement outcomes exist for these suppliers in this "
                "organisation's memory bank. Manual due diligence is recommended before award."
            )
            if not reflection_summary:
                reflection_summary = abstention_reason
        elif contradictions:
            confidence = "medium"
            abstention = False
            abstention_reason = None
            if not reflection_summary:
                reflection_summary = " ".join(contradictions)
        else:
            confidence = "high" if len(retrieved) >= 3 else "medium"
            abstention = False
            abstention_reason = None
            if not reflection_summary:
                reflection_summary = (
                    f"Synthesized {len(retrieved)} verified historical procurement records across "
                    f"{len(vendor_ids)} candidate supplier(s)."
                )

        return MemoryTransparencyPayload(
            bank_id=bank_id,
            hindsight_connected=hindsight_connected,
            mode="hindsight_live" if hindsight_connected else "hindsight_fallback_db",
            retrieved_memories=retrieved,
            contradictions_detected=contradictions,
            reflection_summary=reflection_summary,
            confidence_level=confidence,
            abstention_recommended=abstention,
            abstention_reason=abstention_reason,
        )
