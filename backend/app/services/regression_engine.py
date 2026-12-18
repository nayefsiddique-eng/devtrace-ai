import re
from datetime import datetime
from typing import Sequence
from app.models.engineering import EngineeringIncident
from app.schemas.engineering import StaticFinding


def _naive_dt(dt: datetime | None) -> datetime:
    if dt is None:
        return datetime.min
    return dt.replace(tzinfo=None) if dt.tzinfo is not None else dt


def analyze_code_safely(code: str, component_path: str = "") -> list[StaticFinding]:
    """
    Deterministic static + contextual analyzer.
    Never executes imported code. Distinguishes vulnerable patterns from properly
    protected implementations (e.g., authenticated org binding).
    """
    findings: list[StaticFinding] = []
    if not code:
        return findings

    # 1. Cross-org IDOR check: client-supplied org header/param WITHOUT auth context binding
    uses_client_org = bool(
        re.search(r"(?i)(X-Org-Id|x_org_id|request\.headers\.get\(['\"]X-Org-Id|org_id\s*:\s*str\s*=\s*Header)", code)
    )
    has_auth_binding = bool(
        re.search(
            r"(get_auth_context|require_lead_role|verify_session_token|auth\.org_id|ctx\.org_id|current_user\.org_id)",
            code,
        )
    )
    if uses_client_org and not has_auth_binding:
        findings.append(
            StaticFinding(
                pattern_key="idor_unauthenticated_org_header",
                severity="critical",
                classification="confirmed_pattern",
                summary=(
                    f"Component '{component_path or 'code'}' trusts client-supplied X-Org-Id / org_id "
                    "without binding to an authenticated session context (get_auth_context / auth.org_id)."
                ),
                recommended_test="test_cross_org_header_spoofing_blocked_403",
            )
        )

    # 2. Raw SQL string interpolation
    if re.search(r"(?i)(execute\s*\(\s*f['\"]|\.execute\s*\(\s*['\"][^'\"]*%|SELECT\s+.+\s+FROM\s+.+\+\s*)", code):
        findings.append(
            StaticFinding(
                pattern_key="raw_sql_interpolation",
                severity="high",
                classification="confirmed_pattern",
                summary="Potential SQL injection via dynamic string interpolation in database query.",
                recommended_test="test_parameterized_query_blocks_sqli",
            )
        )

    # 3. Unsafe dynamic execution
    if re.search(r"\b(eval|exec)\s*\(|subprocess\.(run|Popen)\([^)]*shell\s*=\s*True", code):
        findings.append(
            StaticFinding(
                pattern_key="unsafe_code_execution",
                severity="critical",
                classification="confirmed_pattern",
                summary="Unsafe dynamic code execution (eval/exec or shell=True) detected.",
                recommended_test="test_reject_arbitrary_code_execution",
            )
        )

    # 4. Hardcoded secrets
    if re.search(r"(gsk_[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,}|hsk_[A-Za-z0-9_]{16,}|BEGIN PRIVATE KEY)", code):
        findings.append(
            StaticFinding(
                pattern_key="hardcoded_secret",
                severity="critical",
                classification="confirmed_pattern",
                summary="Hardcoded API key or private key literal detected in diff.",
                recommended_test="test_secret_scanner_blocks_committed_tokens",
            )
        )

    return findings


def compute_repo_stability(incidents: Sequence[EngineeringIncident]) -> dict[str, float | str]:
    """
    Deterministically compute repository stability score, regression rate, and
    contextual rehabilitation status from verified engineering incidents.
    """
    authoritative = [
        i for i in incidents if i.feedback_status in {"confirmed", "resolved"}
    ]
    if not authoritative:
        return {
            "stability_score": 0.85,
            "regression_rate": 0.0,
            "rehabilitation_status": "insufficient_history",
        }

    ordered = sorted(authoritative, key=lambda i: _naive_dt(i.created_at))
    n = len(ordered)
    weights = [2.0 ** min(idx, 6) for idx in range(n)]
    total_w = sum(weights)

    resolved_ratio = (
        sum((1.0 if i.feedback_status == "resolved" else 0.0) * w for i, w in zip(ordered, weights))
        / total_w
    )
    regression_rate = round(1.0 - resolved_ratio, 3)
    stability = round(max(0.15, min(0.99, 0.35 + 0.64 * resolved_ratio)), 3)

    rehab = "stable"
    if n >= 2:
        had_confirmed_bug = any(i.feedback_status == "confirmed" for i in ordered[:-1])
        recent_resolved = ordered[-1].feedback_status == "resolved"
        if had_confirmed_bug and recent_resolved:
            rehab = "rehabilitated"
        elif stability < 0.60:
            rehab = "flagged"
    elif stability < 0.60:
        rehab = "flagged"

    return {
        "stability_score": stability,
        "regression_rate": regression_rate,
        "rehabilitation_status": rehab,
    }
