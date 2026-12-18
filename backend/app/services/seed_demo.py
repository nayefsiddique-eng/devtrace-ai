from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.models.engineering import (
    ArchitecturalDecision,
    AuditLog,
    ChangeReview,
    EngineeringIncident,
    Repository,
)
from app.services.regression_engine import compute_repo_stability


def seed_demo_workspace(db: Session, org_id: str, force_reset: bool = False) -> dict:
    """
    Seed the synthetic DEVTRACE AI live demonstration workspace:
    - Historical Incident: Cross-org IDOR via client-supplied X-Org-Id header.
    - Verified Remediation: Bind org_id to authenticated AuthContext + regression test.
    - PR #204 (Vulnerable): New billing export endpoint trusting X-Org-Id directly.
    - PR #205 (Properly Protected): New audit export endpoint using Depends(get_auth_context).
    """
    existing = db.query(Repository).filter(Repository.org_id == org_id, Repository.is_demo.is_(True)).count()
    if existing > 0 and not force_reset:
        return {"seeded": False, "message": "Demo workspace already present."}

    if force_reset:
        db.query(ChangeReview).filter(ChangeReview.org_id == org_id, ChangeReview.is_demo.is_(True)).delete()
        db.query(EngineeringIncident).filter(
            EngineeringIncident.org_id == org_id, EngineeringIncident.is_demo.is_(True)
        ).delete()
        db.query(ArchitecturalDecision).filter(
            ArchitecturalDecision.org_id == org_id, ArchitecturalDecision.is_demo.is_(True)
        ).delete()
        db.query(Repository).filter(Repository.org_id == org_id, Repository.is_demo.is_(True)).delete()
        db.commit()

    now = datetime.now(timezone.utc)

    repo_core = Repository(
        id=f"{org_id}-repo-core-api",
        org_id=org_id,
        name="acme-core-api",
        full_name="acme-corp/acme-core-api",
        language="Python / FastAPI",
        source_type="demo",
        stability_score=0.68,
        regression_rate=0.33,
        rehabilitation_status="rehabilitated",
        notes="[SYNTHETIC DEMO] Core multi-tenant API service.",
        is_demo=True,
    )
    repo_billing = Repository(
        id=f"{org_id}-repo-billing-svc",
        org_id=org_id,
        name="acme-billing-service",
        full_name="acme-corp/acme-billing-service",
        language="Python / FastAPI",
        source_type="demo",
        stability_score=0.88,
        regression_rate=0.10,
        rehabilitation_status="stable",
        notes="[SYNTHETIC DEMO] Invoice and tenant billing export microservice.",
        is_demo=True,
    )
    db.add_all([repo_core, repo_billing])

    incidents = [
        EngineeringIncident(
            id=f"{org_id}-inc-idor-01",
            org_id=org_id,
            repo_id=repo_core.id,
            component_path="backend/app/api/tenant_routes.py",
            title="Cross-Organisation IDOR via Unauthenticated X-Org-Id Header",
            incident_type="security",
            severity="critical",
            pattern_key="idor_unauthenticated_org_header",
            root_cause=(
                "Endpoint accepted client-supplied X-Org-Id header without verifying signed Bearer "
                "session token membership, allowing cross-tenant data access."
            ),
            affected_pattern="org_id: str = Header(alias='X-Org-Id')",
            failed_fix_attempted="Regex-only validation on X-Org-Id header format (still allowed spoofing valid org IDs)",
            verified_fix=(
                "Bind organisation identity to HMAC-signed AuthContext (Depends(get_auth_context)) "
                "and reject mismatched X-Org-Id headers with 403 Forbidden."
            ),
            regression_test_name="test_cross_org_header_spoofing_blocked_403",
            feedback_status="resolved",
            verified_by="priya-sec-lead",
            is_demo=True,
            created_at=now - timedelta(days=45),
        ),
        EngineeringIncident(
            id=f"{org_id}-inc-sql-02",
            org_id=org_id,
            repo_id=repo_billing.id,
            component_path="billing/reports/export_sql.py",
            title="Dynamic f-string SQL Query in Monthly Ledger Export",
            incident_type="security",
            severity="high",
            pattern_key="raw_sql_interpolation",
            root_cause="Filter parameter interpolated directly into SQL string via f-string.",
            affected_pattern="session.execute(f'SELECT * FROM ledger WHERE org={org}')",
            failed_fix_attempted="Escaping single quotes manually with .replace(\"'\", \"''\")",
            verified_fix="Use SQLAlchemy parameterized bindparams.",
            regression_test_name="test_parameterized_query_blocks_sqli",
            feedback_status="resolved",
            verified_by="priya-sec-lead",
            is_demo=True,
            created_at=now - timedelta(days=20),
        ),
    ]
    db.add_all(incidents)

    adr = ArchitecturalDecision(
        id=f"{org_id}-adr-001",
        org_id=org_id,
        repo_id=repo_core.id,
        title="ADR-001: Mandatory Authenticated Org Context Binding",
        context="Multi-tenant endpoints previously relied on client-supplied X-Org-Id headers.",
        decision="All tenant-scoped routes must depend on get_auth_context and derive org_id from AuthContext.",
        tradeoffs="Requires session token issuance in local dev/demo; eliminates entire class of IDORs.",
        outcome_status="adopted",
        created_by="priya-sec-lead",
        is_demo=True,
    )
    db.add(adr)

    reviews = [
        ChangeReview(
            id=f"{org_id}-pr-204",
            org_id=org_id,
            repo_id=repo_billing.id,
            title="PR #204: Add Tenant Billing Export Endpoint [Vulnerable Regression]",
            pr_number="PR-204",
            author="alex-contractor",
            component_path="billing/api/export_routes.py",
            diff_content=(
                "@router.get('/billing/export')\n"
                "def export_tenant_invoices(x_org_id: str = Header(alias='X-Org-Id'), db: Session = Depends(get_db)):\n"
                "    # Fast export using org header directly\n"
                "    return db.query(Invoice).filter(Invoice.org_id == x_org_id).all()\n"
            ),
            status="pending_review",
            risk_level="critical",
            is_demo=True,
            created_at=now - timedelta(hours=1),
        ),
        ChangeReview(
            id=f"{org_id}-pr-205",
            org_id=org_id,
            repo_id=repo_core.id,
            title="PR #205: Add Audit Trail Export Endpoint [Properly Protected]",
            pr_number="PR-205",
            author="maya-new-engineer",
            component_path="core/api/audit_export.py",
            diff_content=(
                "@router.get('/audit/export')\n"
                "def export_audit_trail(auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)):\n"
                "    # Scoped strictly via authenticated session context\n"
                "    return db.query(AuditLog).filter(AuditLog.org_id == auth.org_id).all()\n"
            ),
            status="pending_review",
            risk_level="low",
            is_demo=True,
            created_at=now,
        ),
    ]
    db.add_all(reviews)

    db.flush()
    for repo in [repo_core, repo_billing]:
        r_incs = [i for i in incidents if i.repo_id == repo.id]
        m = compute_repo_stability(r_incs)
        repo.stability_score = float(m["stability_score"])
        repo.regression_rate = float(m["regression_rate"])
        repo.rehabilitation_status = str(m["rehabilitation_status"])

    db.add(
        AuditLog(
            org_id=org_id,
            actor="system",
            action="seed_devtrace_demo",
            entity_type="organization",
            entity_id=org_id,
            details_json='{"synthetic": true}',
        )
    )
    db.commit()
    return {"seeded": True, "repositories": 2, "reviews": 2, "incidents": 2}
