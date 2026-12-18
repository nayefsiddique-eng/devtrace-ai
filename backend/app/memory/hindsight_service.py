import logging
from datetime import datetime, timezone
from typing import Any
from hindsight_client import Hindsight
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.engineering import EngineeringIncident, Repository
from app.schemas.engineering import MemoryEvidenceItem, MemoryTransparencyPayload
from app.security.sanitizer import sanitize_untrusted_text

logger = logging.getLogger(__name__)

# Only verified human-confirmed/resolved incidents become authoritative memory
AUTHORITATIVE_FEEDBACK = ("confirmed", "resolved")


class HindsightService:
    """
    Vectorize Hindsight integration for DEVTRACE AI.
    Enforces org-isolated memory banks, verified-only retention, provenance metadata,
    temporal awareness, and prompt-injection sanitization.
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
                name=f"DEVTRACE AI Engineering Memory ({org_id})",
                mission=(
                    "Retain verified software incidents, root causes, failed fixes, architectural "
                    "decisions, regression tests, and component rehabilitation outcomes."
                ),
            )
            return True
        except Exception as exc:
            logger.debug("Hindsight ensure_bank skipped/unavailable for %s: %s", bank_id, exc)
            return False

    async def retain_incident(
        self,
        org_id: str,
        repo: Repository,
        incident: EngineeringIncident,
    ) -> tuple[bool, str | None]:
        """
        Retain a verified engineering incident or remediation into the org's Hindsight bank.
        Unconfirmed / false-positive / requires_investigation items are NOT retained as authoritative.
        """
        if incident.feedback_status not in AUTHORITATIVE_FEEDBACK:
            logger.info(
                "Skipping Hindsight retention for non-authoritative incident %s (%s)",
                incident.id,
                incident.feedback_status,
            )
            return False, None

        bank_id = self.get_bank_id(org_id)
        content = (
            f"Verified Engineering Incident [{incident.id}] in Repo {repo.name} ({incident.component_path}). "
            f"Type: {incident.incident_type}, Severity: {incident.severity}, Pattern: {incident.pattern_key}. "
            f"Title: {incident.title}. Root cause: {incident.root_cause}. "
            f"Failed fix attempted: {incident.failed_fix_attempted or 'None'}. "
            f"Verified remediation: {incident.verified_fix or 'Pending'}. "
            f"Regression test: {incident.regression_test_name or 'None'}. "
            f"Status: {incident.feedback_status} (verified by {incident.verified_by})."
        )
        tags = [
            f"repo:{repo.id}",
            f"pattern:{incident.pattern_key}",
            f"type:{incident.incident_type}",
            f"status:{incident.feedback_status}",
        ]
        metadata = {
            "org_id": org_id,
            "repo_id": repo.id,
            "incident_id": incident.id,
            "component_path": incident.component_path,
            "pattern_key": incident.pattern_key,
            "verified_by": incident.verified_by,
        }
        ts = incident.created_at or datetime.now(timezone.utc)

        try:
            await self.ensure_bank(org_id)
            client = self._get_client()
            resp = await client.aretain(
                bank_id=bank_id,
                content=content,
                timestamp=ts,
                context=f"verified_engineering_incident:{repo.id}",
                document_id=incident.id,
                metadata=metadata,
                tags=tags,
            )
            mem_id = str(getattr(resp, "operation_id", None) or incident.id)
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
        repo_ids: list[str],
        pattern_keys: list[str] | None = None,
    ) -> MemoryTransparencyPayload:
        bank_id = self.get_bank_id(org_id)
        retrieved: list[MemoryEvidenceItem] = []
        contradictions: list[str] = []
        reflection_summary = ""
        hindsight_connected = False

        try:
            client = self._get_client()
            tags = [f"repo:{rid}" for rid in repo_ids] + [f"pattern:{pk}" for pk in (pattern_keys or [])]
            recall_resp = await client.arecall(
                bank_id=bank_id,
                query=query,
                budget="mid",
                max_tokens=2048,
                include_entities=True,
                include_source_facts=True,
                tags=tags or None,
                tags_match="any",
            )
            hindsight_connected = True
            for res in recall_resp.results:
                clean_text, _ = sanitize_untrusted_text(res.text, max_length=1200)
                retrieved.append(
                    MemoryEvidenceItem(
                        memory_id=res.id,
                        text=clean_text,
                        memory_type=res.type or "engineering_incident",
                        timestamp=res.occurred_start or res.mentioned_at,
                        source="hindsight",
                        relevance_reason=res.context or "TEMPR semantic + pattern + entity match",
                        tags=res.tags or [],
                    )
                )

            reflect_resp = await client.areflect(
                bank_id=bank_id,
                query=(
                    f"{query}\n\nIdentify similar historical vulnerabilities, failed fixes to avoid, "
                    "recommended regression tests, and whether recent verified fixes resolved earlier risks."
                ),
                budget="low",
                context=f"org={org_id}",
                include_facts=True,
            )
            clean_reflect, _ = sanitize_untrusted_text(reflect_resp.text, max_length=2500)
            reflection_summary = clean_reflect
        except Exception as exc:
            if self.settings.hindsight_strict_live:
                raise RuntimeError(f"HINDSIGHT_STRICT_LIVE=true: recall/reflect failed: {exc}") from exc
            logger.info("Hindsight live recall/reflect unavailable (%s); using verified DB fallback.", exc)

        if not hindsight_connected:
            q = db.query(EngineeringIncident).filter(
                EngineeringIncident.org_id == org_id,
                EngineeringIncident.feedback_status.in_(AUTHORITATIVE_FEEDBACK),
            )
            if repo_ids or pattern_keys:
                from sqlalchemy import or_
                filters = []
                if repo_ids:
                    filters.append(EngineeringIncident.repo_id.in_(repo_ids))
                if pattern_keys:
                    filters.append(EngineeringIncident.pattern_key.in_(pattern_keys))
                q = q.filter(or_(*filters))

            incidents = q.order_by(EngineeringIncident.created_at.asc()).all()
            repos = {r.id: r.name for r in db.query(Repository).filter(Repository.org_id == org_id).all()}
            for inc in incidents:
                r_name = repos.get(inc.repo_id, inc.repo_id)
                retrieved.append(
                    MemoryEvidenceItem(
                        memory_id=inc.hindsight_memory_id or inc.id,
                        text=(
                            f"[{r_name} · {inc.component_path}] {inc.title} ({inc.severity} {inc.incident_type}). "
                            f"Root cause: {inc.root_cause}. "
                            f"Failed fix: {inc.failed_fix_attempted or 'None'}. "
                            f"Verified fix: {inc.verified_fix}. Test: {inc.regression_test_name}."
                        ),
                        memory_type=inc.incident_type,
                        timestamp=inc.created_at.isoformat() if inc.created_at else None,
                        source="sqlite_verified_fallback",
                        relevance_reason=f"Pattern '{inc.pattern_key}' in {r_name}",
                        tags=[f"repo:{inc.repo_id}", f"pattern:{inc.pattern_key}", f"status:{inc.feedback_status}"],
                    )
                )

        # Detect component rehabilitation (earlier confirmed bug followed by resolved remediation)
        for rid in repo_ids:
            r_incs = (
                db.query(EngineeringIncident)
                .filter(
                    EngineeringIncident.org_id == org_id,
                    EngineeringIncident.repo_id == rid,
                    EngineeringIncident.feedback_status.in_(AUTHORITATIVE_FEEDBACK),
                )
                .order_by(EngineeringIncident.created_at.asc())
                .all()
            )
            if len(r_incs) >= 2 and any(i.feedback_status == "confirmed" for i in r_incs[:-1]) and r_incs[-1].feedback_status == "resolved":
                r_obj = db.query(Repository).filter(Repository.id == rid).first()
                r_name = r_obj.name if r_obj else rid
                msg = (
                    f"Component rehabilitation in {r_name}: earlier confirmed failure is followed by "
                    f"verified remediation '{r_incs[-1].title}' with test '{r_incs[-1].regression_test_name}'."
                )
                contradictions.append(msg)
                for item in retrieved:
                    if f"repo:{rid}" in item.tags or r_name in item.text:
                        item.contradicts_prior = True

        if len(retrieved) == 0:
            confidence = "insufficient_evidence"
            abstention = True
            abstention_reason = (
                "No verified engineering incidents or architectural decisions exist for this repository/pattern "
                "in the organisation's memory bank. Manual peer review is recommended."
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
            confidence = "high" if len(retrieved) >= 2 else "medium"
            abstention = False
            abstention_reason = None
            if not reflection_summary:
                reflection_summary = (
                    f"Recalled {len(retrieved)} verified engineering incident(s) to ground regression review."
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
