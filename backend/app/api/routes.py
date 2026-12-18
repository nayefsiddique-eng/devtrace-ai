import json
from datetime import datetime, timezone
from uuid import uuid4
import httpx
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.agents.llm_provider import LLMProvider
from app.agents.orchestrator import EngineeringOrchestrator
from app.core.config import get_settings
from app.core.database import get_db
from app.memory.hindsight_service import HindsightService
from app.models.engineering import (
    ArchitecturalDecision,
    AuditLog,
    BenchmarkRun,
    ChangeReview,
    EngineeringIncident,
    Repository,
)
from app.schemas.engineering import (
    BenchmarkExecuteRequest,
    ChangeReviewAnalysis,
    ChangeReviewCreate,
    DecisionStudioOut,
    DecisionStudioRequest,
    GitHubImportRequest,
    HealthOut,
    IncidentCreate,
    RepositoryOut,
    ReviewApprovalAction,
    SessionOut,
    SessionRequest,
)
from app.security.auth import AuthContext, create_session_token, get_auth_context, require_lead_role
from app.security.sanitizer import redact_secrets, sanitize_untrusted_text, validate_code_upload
from app.services.benchmark_runner import load_scenarios, run_benchmark_suite
from app.services.regression_engine import compute_repo_stability
from app.services.seed_demo import seed_demo_workspace

router = APIRouter(prefix="/api")
orchestrator = EngineeringOrchestrator()
hindsight_svc = HindsightService()
llm_provider = LLMProvider()


@router.get("/health", response_model=HealthOut)
async def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    hs = await hindsight_svc.check_health()
    return HealthOut(
        status="ok" if db_status == "ok" else "degraded",
        database=db_status,
        hindsight_status="connected" if hs["connected"] else "fallback_db_mode",
        hindsight_base_url=settings.hindsight_base_url,
        llm_provider=settings.llm_provider,
        llm_configured=llm_provider.is_configured(),
        timestamp=datetime.now(timezone.utc),
    )


@router.post("/auth/session", response_model=SessionOut)
def create_auth_session(payload: SessionRequest):
    settings = get_settings()
    if not settings.allow_demo_auth:
        raise HTTPException(status_code=403, detail="Demo session issuance is disabled.")
    allowed_demo_orgs = {settings.default_org_id}
    if payload.org_id not in allowed_demo_orgs and not payload.org_id.startswith("org-demo-"):
        raise HTTPException(
            status_code=403,
            detail="Self-service sessions are restricted to synthetic demo workspaces.",
        )
    token = create_session_token(user_id=payload.user_id, org_id=payload.org_id, role=payload.role)
    return SessionOut(access_token=token, user_id=payload.user_id, org_id=payload.org_id, role=payload.role)


@router.get("/dashboard")
async def get_dashboard(auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)):
    org_id = auth.org_id
    seed_demo_workspace(db, org_id)

    repos = db.query(Repository).filter(Repository.org_id == org_id).all()
    reviews = db.query(ChangeReview).filter(ChangeReview.org_id == org_id).all()
    incidents = db.query(EngineeringIncident).filter(EngineeringIncident.org_id == org_id).all()
    audits = (
        db.query(AuditLog).filter(AuditLog.org_id == org_id).order_by(AuditLog.created_at.desc()).limit(10).all()
    )

    regressions_flagged = 0
    for rev in reviews:
        if rev.status == "pending_review":
            try:
                analysis = await orchestrator.analyze_change_review(db, org_id, rev.id)
                if analysis.verdict == "regression_flagged":
                    regressions_flagged += 1
            except Exception:
                pass

    hs = await hindsight_svc.check_health()
    return {
        "org_id": org_id,
        "kpis": {
            "connected_repositories": len(repos),
            "reviewed_changes": len(reviews),
            "historical_incidents": len(incidents),
            "potential_regressions_flagged": regressions_flagged,
            "verified_fixes": sum(1 for i in incidents if i.feedback_status == "resolved"),
            "pending_reviews": sum(1 for r in reviews if r.status == "pending_review"),
        },
        "hindsight": {
            "bank_id": hindsight_svc.get_bank_id(org_id),
            "connected": hs["connected"],
        },
        "repositories": [
            {
                "id": r.id,
                "name": r.name,
                "stability_score": r.stability_score,
                "regression_rate": r.regression_rate,
                "rehabilitation_status": r.rehabilitation_status,
                "is_demo": r.is_demo,
            }
            for r in repos
        ],
        "recent_activity": [
            {
                "id": a.id,
                "actor": a.actor,
                "action": a.action,
                "entity_type": a.entity_type,
                "entity_id": a.entity_id,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in audits
        ],
    }


@router.get("/repositories", response_model=list[RepositoryOut])
def list_repositories(auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)):
    org_id = auth.org_id
    seed_demo_workspace(db, org_id)
    repos = db.query(Repository).filter(Repository.org_id == org_id).all()
    out: list[RepositoryOut] = []
    for r in repos:
        inc_count = (
            db.query(EngineeringIncident)
            .filter(EngineeringIncident.org_id == org_id, EngineeringIncident.repo_id == r.id)
            .count()
        )
        out.append(
            RepositoryOut(
                id=r.id,
                org_id=r.org_id,
                name=r.name,
                full_name=r.full_name,
                language=r.language,
                source_type=r.source_type,
                stability_score=r.stability_score,
                regression_rate=r.regression_rate,
                rehabilitation_status=r.rehabilitation_status,
                notes=r.notes,
                is_demo=r.is_demo,
                total_incidents=inc_count,
            )
        )
    return out


@router.post("/repositories/import-github")
async def import_github_repository(
    payload: GitHubImportRequest,
    auth: AuthContext = Depends(require_lead_role),
    db: Session = Depends(get_db),
):
    """
    Authorized GitHub repository metadata/commit import.
    Never exposes credentials or executes imported code.
    """
    org_id = auth.org_id
    settings = get_settings()
    headers = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"

    imported_commits = 0
    imported_incidents = 0
    repo_name = payload.repo_full_name.split("/")[-1]
    language = "Python / TypeScript"
    commit_summaries: list[str] = []
    issue_items: list[dict] = []

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r_meta = await client.get(f"https://api.github.com/repos/{payload.repo_full_name}", headers=headers)
            if r_meta.status_code == 200:
                meta = r_meta.json()
                language = meta.get("language") or language
                r_commits = await client.get(
                    f"https://api.github.com/repos/{payload.repo_full_name}/commits?per_page={payload.max_items}",
                    headers=headers,
                )
                if r_commits.status_code == 200:
                    commits_json = r_commits.json()
                    imported_commits = len(commits_json)
                    commit_summaries = [
                        sanitize_untrusted_text(c.get("commit", {}).get("message", "").splitlines()[0], 180)[0]
                        for c in commits_json[:5]
                    ]
                r_issues = await client.get(
                    f"https://api.github.com/repos/{payload.repo_full_name}/issues?state=all&per_page={payload.max_items}",
                    headers=headers,
                )
                if r_issues.status_code == 200:
                    issue_items = r_issues.json()
            elif r_meta.status_code in {401, 403, 404}:
                raise HTTPException(status_code=r_meta.status_code, detail="GitHub repository unreachable or unauthorized.")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"GitHub API connection failed: {str(exc)[:120]}")

    repo = Repository(
        id=f"repo-{uuid4().hex[:8]}",
        org_id=org_id,
        name=repo_name,
        full_name=payload.repo_full_name,
        language=language,
        source_type="github",
        stability_score=0.85,
        regression_rate=0.0,
        rehabilitation_status="insufficient_history",
        notes=f"Imported {imported_commits} commit(s) and {len(issue_items)} issue/PR record(s) from GitHub.",
        is_demo=False,
    )
    db.add(repo)
    db.flush()

    # Unconfirmed GitHub issues are imported as 'requires_investigation' (never authoritative until verified)
    for item in issue_items[:payload.max_items]:
        title_clean, _ = sanitize_untrusted_text(item.get("title", "GitHub Issue"), 180)
        body_clean, _ = sanitize_untrusted_text(item.get("body") or "Imported from GitHub.", 1000)
        db.add(
            EngineeringIncident(
                id=f"gh-{uuid4().hex[:8]}",
                org_id=org_id,
                repo_id=repo.id,
                component_path="github/imported",
                title=title_clean,
                incident_type="bug",
                severity="medium",
                pattern_key="github_imported_unverified",
                root_cause=body_clean,
                feedback_status="requires_investigation",
                verified_by="github-import-unverified",
                is_demo=False,
            )
        )
        imported_incidents += 1

    db.commit()
    return {
        "repo_id": repo.id,
        "full_name": repo.full_name,
        "imported_commits": imported_commits,
        "imported_unverified_issues": imported_incidents,
        "recent_commits": commit_summaries,
    }


@router.get("/reviews")
def list_reviews(auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)):
    org_id = auth.org_id
    seed_demo_workspace(db, org_id)
    rows = (
        db.query(ChangeReview)
        .filter(ChangeReview.org_id == org_id)
        .order_by(ChangeReview.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "repo_id": r.repo_id,
            "title": r.title,
            "pr_number": r.pr_number,
            "author": r.author,
            "component_path": r.component_path,
            "diff_content": r.diff_content,
            "status": r.status,
            "risk_level": r.risk_level,
            "is_demo": r.is_demo,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]


@router.post("/reviews")
def create_review(
    payload: ChangeReviewCreate,
    auth: AuthContext = Depends(require_lead_role),
    db: Session = Depends(get_db),
):
    org_id = auth.org_id
    clean_diff, flags = sanitize_untrusted_text(payload.diff_content, 20000)
    rev = ChangeReview(
        id=f"rev-{uuid4().hex[:8]}",
        org_id=org_id,
        repo_id=payload.repo_id,
        title=sanitize_untrusted_text(payload.title, 200)[0],
        pr_number=payload.pr_number,
        author=auth.user_id,
        component_path=payload.component_path,
        diff_content=clean_diff,
        status="pending_review",
        is_demo=False,
    )
    db.add(rev)
    db.commit()
    return {"id": rev.id, "security_flags": flags}


@router.post("/reviews/upload")
async def upload_code_diff(
    repo_id: str = Form(...),
    title: str = Form(default="Uploaded Patch Review"),
    file: UploadFile = File(...),
    auth: AuthContext = Depends(require_lead_role),
    db: Session = Depends(get_db),
):
    org_id = auth.org_id
    settings = get_settings()
    raw = await file.read()
    validate_code_upload(file.filename, len(raw), settings.max_upload_bytes)
    text_content = raw.decode("utf-8", errors="replace")
    clean_diff, flags = sanitize_untrusted_text(text_content, 20000)

    rev = ChangeReview(
        id=f"rev-{uuid4().hex[:8]}",
        org_id=org_id,
        repo_id=repo_id,
        title=sanitize_untrusted_text(title, 200)[0],
        pr_number="UPLOAD",
        author=auth.user_id,
        component_path=file.filename or "uploaded_file",
        diff_content=clean_diff,
        status="pending_review",
        is_demo=False,
    )
    db.add(rev)
    db.commit()
    return {"id": rev.id, "security_flags": flags}


@router.get("/reviews/{review_id}/analyze", response_model=ChangeReviewAnalysis)
async def analyze_review(
    review_id: str,
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
):
    try:
        return await orchestrator.analyze_change_review(db, auth.org_id, review_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/reviews/{review_id}/approve")
async def approve_review(
    review_id: str,
    payload: ReviewApprovalAction,
    auth: AuthContext = Depends(require_lead_role),
    db: Session = Depends(get_db),
):
    org_id = auth.org_id
    rev = db.query(ChangeReview).filter(ChangeReview.id == review_id, ChangeReview.org_id == org_id).first()
    if not rev:
        raise HTTPException(status_code=404, detail="Change review not found.")

    preventive_warnings: list[str] = []
    if payload.decision == "approved":
        analysis = await orchestrator.analyze_change_review(db, org_id, review_id)
        if analysis.verdict == "regression_flagged":
            preventive_warnings.append(
                f"Override warning: {len(analysis.static_findings)} regression pattern(s) flagged; "
                f"recommended tests: {', '.join(analysis.recommended_regression_tests)}."
            )
        elif analysis.verdict == "insufficient_evidence":
            preventive_warnings.append("Approved despite insufficient historical engineering memory (abstention advised).")

    rev.status = payload.decision
    rev.approved_by = auth.user_id
    db.add(
        AuditLog(
            org_id=org_id,
            actor=auth.user_id,
            action=f"review_{payload.decision}",
            entity_type="change_review",
            entity_id=rev.id,
            details_json=json.dumps({"note": payload.note, "preventive_warnings": preventive_warnings}),
        )
    )
    db.commit()
    return {"review_id": rev.id, "status": rev.status, "preventive_warnings": preventive_warnings}


@router.get("/incidents")
def list_incidents(auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)):
    org_id = auth.org_id
    seed_demo_workspace(db, org_id)
    rows = (
        db.query(EngineeringIncident)
        .filter(EngineeringIncident.org_id == org_id)
        .order_by(EngineeringIncident.created_at.desc())
        .all()
    )
    repos = {r.id: r.name for r in db.query(Repository).filter(Repository.org_id == org_id).all()}
    return [
        {
            "id": i.id,
            "repo_id": i.repo_id,
            "repo_name": repos.get(i.repo_id, i.repo_id),
            "component_path": i.component_path,
            "title": i.title,
            "incident_type": i.incident_type,
            "severity": i.severity,
            "pattern_key": i.pattern_key,
            "root_cause": i.root_cause,
            "failed_fix_attempted": i.failed_fix_attempted,
            "verified_fix": i.verified_fix,
            "regression_test_name": i.regression_test_name,
            "feedback_status": i.feedback_status,
            "verified_by": i.verified_by,
            "hindsight_memory_id": i.hindsight_memory_id,
            "is_demo": i.is_demo,
            "created_at": i.created_at.isoformat() if i.created_at else None,
        }
        for i in rows
    ]


@router.post("/incidents")
async def record_incident_outcome(
    payload: IncidentCreate,
    auth: AuthContext = Depends(require_lead_role),
    db: Session = Depends(get_db),
):
    org_id = auth.org_id
    repo = db.query(Repository).filter(Repository.id == payload.repo_id, Repository.org_id == org_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    inc = EngineeringIncident(
        id=f"inc-{uuid4().hex[:8]}",
        org_id=org_id,
        repo_id=payload.repo_id,
        component_path=payload.component_path,
        title=sanitize_untrusted_text(payload.title, 200)[0],
        incident_type=payload.incident_type,
        severity=payload.severity,
        pattern_key=payload.pattern_key,
        root_cause=sanitize_untrusted_text(payload.root_cause, 4000)[0],
        affected_pattern=sanitize_untrusted_text(payload.affected_pattern, 2000)[0],
        failed_fix_attempted=sanitize_untrusted_text(payload.failed_fix_attempted, 2000)[0],
        verified_fix=sanitize_untrusted_text(payload.verified_fix, 2000)[0],
        regression_test_name=payload.regression_test_name,
        feedback_status=payload.feedback_status,
        verified_by=payload.verified_by,
        is_demo=False,
    )
    db.add(inc)
    db.flush()

    all_incs = (
        db.query(EngineeringIncident)
        .filter(EngineeringIncident.org_id == org_id, EngineeringIncident.repo_id == repo.id)
        .all()
    )
    m = compute_repo_stability(all_incs)
    repo.stability_score = float(m["stability_score"])
    repo.regression_rate = float(m["regression_rate"])
    repo.rehabilitation_status = str(m["rehabilitation_status"])

    retained, mem_id = await hindsight_svc.retain_incident(org_id=org_id, repo=repo, incident=inc)
    inc.hindsight_memory_id = mem_id or (f"local-{inc.id}" if payload.feedback_status in {"confirmed", "resolved"} else None)

    db.add(
        AuditLog(
            org_id=org_id,
            actor=auth.user_id,
            action="record_engineering_incident",
            entity_type="engineering_incident",
            entity_id=inc.id,
            details_json=json.dumps({"feedback_status": payload.feedback_status, "retained_in_hindsight": retained}),
        )
    )
    db.commit()
    return {
        "incident_id": inc.id,
        "retained_in_hindsight": retained,
        "hindsight_memory_id": inc.hindsight_memory_id,
        "updated_stability_score": repo.stability_score,
        "updated_rehabilitation_status": repo.rehabilitation_status,
    }


@router.post("/decisions/advise", response_model=DecisionStudioOut)
async def decision_studio(
    payload: DecisionStudioRequest,
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
):
    try:
        return await orchestrator.advise_decision_studio(
            db=db,
            org_id=auth.org_id,
            repo_id=payload.repo_id,
            title=payload.title,
            proposed_change=payload.proposed_change,
            constraints=payload.constraints,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/memory/explore")
async def explore_memory(
    q: str = "IDOR authentication regression test failed fix",
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
):
    org_id = auth.org_id
    seed_demo_workspace(db, org_id)
    repos = db.query(Repository).filter(Repository.org_id == org_id).all()
    mem = await hindsight_svc.recall_and_reflect(
        db=db,
        org_id=org_id,
        query=q,
        repo_ids=[r.id for r in repos],
    )
    nodes = [{"id": f"org:{org_id}", "label": org_id, "type": "organization"}]
    edges = []
    for r in repos:
        nodes.append({"id": r.id, "label": r.name, "type": "repository", "status": r.rehabilitation_status})
        edges.append({"source": f"org:{org_id}", "target": r.id, "label": "owns"})
    incidents = db.query(EngineeringIncident).filter(EngineeringIncident.org_id == org_id).all()
    for inc in incidents:
        nodes.append({"id": inc.id, "label": inc.title[:48], "type": "incident", "status": inc.feedback_status})
        edges.append({"source": inc.repo_id, "target": inc.id, "label": inc.pattern_key})

    return {"memory_transparency": mem, "graph": {"nodes": nodes, "edges": edges}}


@router.post("/benchmarks/run")
def execute_benchmarks(
    payload: BenchmarkExecuteRequest,
    auth: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
):
    results = run_benchmark_suite(db, auth.org_id, payload.modes)
    return {"count": len(results), "results": results}


@router.get("/benchmarks/results")
def get_benchmark_results(auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)):
    org_id = auth.org_id
    rows = (
        db.query(BenchmarkRun)
        .filter(BenchmarkRun.org_id == org_id)
        .order_by(BenchmarkRun.created_at.desc())
        .limit(64)
        .all()
    )
    if not rows:
        run_benchmark_suite(db, org_id, ["static_rules_only", "stateless_llm", "conventional_rag", "hindsight_memory"])
        rows = (
            db.query(BenchmarkRun)
            .filter(BenchmarkRun.org_id == org_id)
            .order_by(BenchmarkRun.created_at.desc())
            .limit(64)
            .all()
        )
    return {
        "scenarios": load_scenarios(),
        "runs": [
            {
                "id": r.id,
                "scenario_id": r.scenario_id,
                "mode": r.mode,
                "model_name": r.model_name,
                "predicted_label": r.predicted_label,
                "expected_label": r.expected_label,
                "correct": r.correct,
                "false_positive": r.false_positive,
                "latency_ms": r.latency_ms,
                "evidence_count": r.evidence_count,
                "abstained": r.abstained,
                "notes": r.notes,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


@router.post("/demo/seed")
def demo_seed(auth: AuthContext = Depends(require_lead_role), db: Session = Depends(get_db)):
    return seed_demo_workspace(db, auth.org_id, force_reset=False)


@router.post("/demo/reset")
def demo_reset(auth: AuthContext = Depends(require_lead_role), db: Session = Depends(get_db)):
    return seed_demo_workspace(db, auth.org_id, force_reset=True)


@router.get("/settings")
def get_runtime_settings(auth: AuthContext = Depends(get_auth_context), db: Session = Depends(get_db)):
    settings = get_settings()
    audits = (
        db.query(AuditLog)
        .filter(AuditLog.org_id == auth.org_id)
        .order_by(AuditLog.created_at.desc())
        .limit(20)
        .all()
    )
    return {
        "org_id": auth.org_id,
        "role": auth.role,
        "hindsight_base_url": settings.hindsight_base_url,
        "hindsight_bank_id": hindsight_svc.get_bank_id(auth.org_id),
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
        "llm_configured": llm_provider.is_configured(),
        "github_configured": bool(settings.github_token),
        "audit_logs": [
            {
                "id": a.id,
                "actor": a.actor,
                "action": a.action,
                "entity_type": a.entity_type,
                "entity_id": a.entity_id,
                "details_json": redact_secrets(a.details_json),
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in audits
        ],
    }
