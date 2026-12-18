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
    Generalised, framework-agnostic static + contextual analyzer.
    Never executes imported code. Recognises patterns even when variable names,
    file names, or frameworks (FastAPI, Express, Django, Go) change, while
    explicitly clearing properly protected code to prevent false positives.
    """
    findings: list[StaticFinding] = []
    if not code:
        return findings

    # 1. Cross-tenant / IDOR trust of client-supplied tenant/org/account identifiers
    # Matches Python/FastAPI Header, Flask/Django META/headers, Node/Express req.headers/req.query, Go r.Header.Get
    uses_client_tenant = bool(
        re.search(
            r"(?i)("
            r"(X-Org-Id|X-Tenant-Id|X-Workspace-Id|X-Account-Id)"
            r"|req\.(headers|query|body)\[?['\"]?(org_?id|tenant_?id|workspace_?id|account_?id)"
            r"|request\.(headers|META|args)\.get\(['\"]?(HTTP_X_ORG_ID|X-Org-Id|org_?id|tenant_?id)"
            r"|r\.Header\.Get\(['\"]?(X-Org-Id|X-Tenant-Id)"
            r"|(org_id|tenant_id|workspace_id)\s*:\s*str\s*=\s*Header"
            r")",
            code,
        )
    )
    has_auth_binding = bool(
        re.search(
            r"(get_auth_context|require_lead_role|verify_session_token|jwt\.verify|authenticateRequest"
            r"|auth\.org_id|auth\.tenant_id|ctx\.org_id|ctx\.tenant_id|req\.user\.tenantId|req\.user\.orgId"
            r"|current_user\.org_id|session\.org_id)",
            code,
        )
    )
    if uses_client_tenant and not has_auth_binding:
        findings.append(
            StaticFinding(
                pattern_key="idor_unauthenticated_org_header",
                severity="critical",
                classification="confirmed_pattern",
                summary=(
                    f"Component '{component_path or 'code'}' trusts a client-supplied tenant/organisation "
                    "identifier without binding to an authenticated session or JWT context."
                ),
                recommended_test="test_cross_org_header_spoofing_blocked_403",
            )
        )

    # 2. Raw SQL string interpolation across Python, Node/Knex, Go
    uses_dynamic_sql = bool(
        re.search(
            r"(?i)(execute\s*\(\s*f['\"]|\.raw\s*\(\s*`[^`]*\$\{|\.execute\s*\(\s*['\"][^'\"]*%[sd]|SELECT\s+.+\s+FROM\s+.+\+\s*)",
            code,
        )
    )
    if uses_dynamic_sql:
        findings.append(
            StaticFinding(
                pattern_key="raw_sql_interpolation",
                severity="high",
                classification="confirmed_pattern",
                summary="Dynamic string interpolation in SQL query; use parameterized bind variables.",
                recommended_test="test_parameterized_query_blocks_sqli",
            )
        )

    # 3. Unsafe dynamic execution or deserialization (eval, exec, shell=True, yaml.load, pickle.loads)
    uses_unsafe_exec = bool(
        re.search(
            r"(\b(eval|exec)\s*\(|subprocess\.(run|Popen)\([^)]*shell\s*=\s*True"
            r"|pickle\.loads\s*\(|yaml\.load\s*\([^)]*(?!SafeLoader)\))",
            code,
        )
    )
    # Exclude yaml.safe_load or explicit SafeLoader
    if re.search(r"yaml\.safe_load|Loader\s*=\s*yaml\.SafeLoader|shell\s*=\s*False", code) and not re.search(
        r"\b(eval|exec|pickle\.loads)\s*\(", code
    ):
        uses_unsafe_exec = False

    if uses_unsafe_exec:
        findings.append(
            StaticFinding(
                pattern_key="unsafe_code_execution",
                severity="critical",
                classification="confirmed_pattern",
                summary="Unsafe dynamic execution or untrusted deserialization detected.",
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
    authoritative = [i for i in incidents if i.feedback_status in {"confirmed", "resolved"}]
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
        sum((1.0 if i.feedback_status == "resolved" else 0.0) * w for i, w in zip(ordered, weights)) / total_w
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
