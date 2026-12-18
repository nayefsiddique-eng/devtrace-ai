from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field


class StaticFinding(BaseModel):
    pattern_key: str
    severity: Literal["low", "medium", "high", "critical"]
    classification: Literal["confirmed_pattern", "suspected_regression"]
    summary: str
    recommended_test: str


class MemoryEvidenceItem(BaseModel):
    memory_id: str
    text: str
    memory_type: str = "engineering_incident"
    timestamp: str | None = None
    source: str = "hindsight"
    relevance_reason: str = ""
    contradicts_prior: bool = False
    tags: list[str] = Field(default_factory=list)


class MemoryTransparencyPayload(BaseModel):
    bank_id: str
    hindsight_connected: bool
    mode: Literal["hindsight_live", "hindsight_fallback_db"]
    retrieved_memories: list[MemoryEvidenceItem]
    contradictions_detected: list[str]
    reflection_summary: str
    confidence_level: Literal["high", "medium", "low", "insufficient_evidence"]
    abstention_recommended: bool = False
    abstention_reason: str | None = None


class ChangeReviewAnalysis(BaseModel):
    review_id: str
    repo_id: str
    repo_name: str
    title: str
    component_path: str
    status: str
    verdict: Literal["regression_flagged", "properly_protected", "clean", "insufficient_evidence"]
    risk_level: Literal["low", "medium", "high", "critical"]
    human_approval_required: bool = True
    executive_summary: str
    static_findings: list[StaticFinding]
    avoid_failed_fixes: list[str]
    recommended_regression_tests: list[str]
    preventive_actions: list[str]
    memory_transparency: MemoryTransparencyPayload


class RepositoryOut(BaseModel):
    id: str
    org_id: str
    name: str
    full_name: str
    language: str
    source_type: str
    stability_score: float
    regression_rate: float
    rehabilitation_status: str
    notes: str
    is_demo: bool
    total_incidents: int = 0

    model_config = {"from_attributes": True}


class ChangeReviewCreate(BaseModel):
    repo_id: str
    title: str = Field(min_length=3, max_length=200)
    pr_number: str = Field(default="PR-204", max_length=32)
    component_path: str = Field(min_length=2, max_length=240)
    diff_content: str = Field(min_length=5, max_length=20000)


class IncidentCreate(BaseModel):
    repo_id: str
    component_path: str = Field(min_length=2, max_length=240)
    title: str = Field(min_length=3, max_length=200)
    incident_type: Literal["security", "bug", "architecture", "performance"] = "security"
    severity: Literal["low", "medium", "high", "critical"] = "high"
    pattern_key: str = Field(default="generic", max_length=80)
    root_cause: str = Field(min_length=5, max_length=4000)
    affected_pattern: str = Field(default="", max_length=2000)
    failed_fix_attempted: str = Field(default="", max_length=2000)
    verified_fix: str = Field(default="", max_length=2000)
    regression_test_name: str = Field(default="", max_length=200)
    feedback_status: Literal[
        "confirmed", "false_positive", "resolved", "not_applicable", "requires_investigation"
    ] = "confirmed"
    verified_by: str = Field(default="security-lead", max_length=100)


class DecisionStudioRequest(BaseModel):
    repo_id: str
    title: str = Field(min_length=3, max_length=200)
    proposed_change: str = Field(min_length=5, max_length=4000)
    constraints: str = Field(default="Zero cross-tenant data leakage; preserve backward compatibility", max_length=1000)


class DecisionStudioOut(BaseModel):
    repo_id: str
    repo_name: str
    title: str
    recommended_approach: str
    failed_approaches_to_avoid: list[str]
    architectural_constraints: list[str]
    suggested_regression_tests: list[str]
    historical_adrs_recalled: list[dict[str, Any]]
    human_approval_required: bool = True
    memory_evidence: list[MemoryEvidenceItem]


class ReviewApprovalAction(BaseModel):
    decision: Literal["approved", "changes_requested", "rejected"]
    actor: str = Field(default="engineering-lead", max_length=100)
    note: str = Field(default="", max_length=1000)


class GitHubImportRequest(BaseModel):
    repo_full_name: str = Field(min_length=3, max_length=200)
    max_items: int = Field(default=5, ge=1, le=20)


class BenchmarkExecuteRequest(BaseModel):
    modes: list[
        Literal["static_rules_only", "stateless_llm", "conventional_rag", "hindsight_memory"]
    ] = Field(
        default=["static_rules_only", "stateless_llm", "conventional_rag", "hindsight_memory"]
    )


class SessionRequest(BaseModel):
    user_id: str = Field(default="maya-new-engineer", min_length=2, max_length=80)
    org_id: str = Field(default="org-acme-engineering", min_length=3, max_length=64)
    role: Literal["engineering_lead", "viewer"] = "engineering_lead"


class SessionOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    org_id: str
    role: str


class HealthOut(BaseModel):
    status: str
    database: str
    hindsight_status: str
    hindsight_base_url: str
    llm_provider: str
    llm_configured: bool
    timestamp: datetime
