from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field


class CostAssumption(BaseModel):
    label: str
    amount_inr: float
    category: Literal["confirmed_cost", "historical_observation", "future_estimate", "confirmed_discount"]
    rationale: str


class TCOBreakdown(BaseModel):
    vendor_id: str
    vendor_name: str
    quoted_price: float
    shipping_cost: float
    additional_charges: float
    historical_rework_cost: float
    historical_delay_cost: float
    expected_replacement_cost: float
    confirmed_discount: float
    total_historical_hidden_cost: float
    total_adjusted_cost: float
    price_rank: int
    tco_rank: int
    reliability_score: float
    rehabilitation_status: str
    assumptions: list[CostAssumption]


class MemoryEvidenceItem(BaseModel):
    memory_id: str
    text: str
    memory_type: str = "experience"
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


class DecisionRecommendation(BaseModel):
    request_id: str
    request_title: str
    cheapest_quoted_vendor_id: str
    cheapest_quoted_vendor_name: str
    recommended_vendor_id: str | None
    recommended_vendor_name: str | None
    estimated_savings_vs_cheapest_inr: float
    human_approval_required: bool = True
    approval_status: str
    executive_summary: str
    key_risks: list[str]
    preventive_actions: list[str]
    tco_comparisons: list[TCOBreakdown]
    memory_transparency: MemoryTransparencyPayload


class VendorOut(BaseModel):
    id: str
    org_id: str
    name: str
    category: str
    reliability_score: float
    on_time_rate: float
    quality_acceptance_rate: float
    rehabilitation_status: str
    notes: str
    is_demo: bool
    total_outcomes: int = 0
    avg_hidden_cost_inr: float = 0.0

    model_config = {"from_attributes": True}


class RequestCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    category: str = Field(min_length=2, max_length=100)
    quantity: int = Field(default=1, ge=1, le=1000000)
    budget_limit: float = Field(gt=0)
    delivery_deadline_days: int = Field(default=14, ge=1, le=365)


class QuotationCreate(BaseModel):
    request_id: str
    vendor_id: str
    quoted_price: float = Field(gt=0)
    shipping_cost: float = Field(default=0.0, ge=0)
    additional_charges: float = Field(default=0.0, ge=0)
    confirmed_discount: float = Field(default=0.0, ge=0)
    delivery_days: int = Field(default=14, ge=1, le=365)
    warranty_months: int = Field(default=12, ge=0, le=120)
    payment_terms: str = Field(default="Net 30", max_length=120)
    replacement_policy: str = Field(default="Standard 7-day defect replacement", max_length=200)
    notes: str = Field(default="", max_length=2000)


class OutcomeCreate(BaseModel):
    request_id: str | None = None
    vendor_id: str
    quoted_price: float = Field(ge=0)
    final_price: float = Field(gt=0)
    promised_delivery_days: int = Field(default=14, ge=1)
    actual_delivery_days: int = Field(ge=1)
    quality_accepted: bool = True
    additional_expenses: float = Field(default=0.0, ge=0)
    rework_cost: float = Field(default=0.0, ge=0)
    delivery_delay_cost: float = Field(default=0.0, ge=0)
    negotiation_strategy_used: str = Field(default="", max_length=200)
    negotiation_succeeded: bool = True
    human_decision: Literal["approved", "rejected", "modified", "verified"] = "verified"
    verified_by: str = Field(default="procurement-lead", max_length=100)
    notes: str = Field(default="", max_length=2000)


class CounterfactualInput(BaseModel):
    request_id: str
    vendor_id: str
    simulated_quoted_price: float | None = Field(default=None, gt=0)
    simulated_delivery_days: int | None = Field(default=None, ge=1)
    simulated_hidden_cost_override: float | None = Field(default=None, ge=0)
    simulated_replacement_guarantee: bool = False


class NegotiationRequest(BaseModel):
    request_id: str
    vendor_id: str
    objective: str = Field(default="Reduce total landed cost and enforce SLA penalties", max_length=300)


class NegotiationStrategyOut(BaseModel):
    vendor_id: str
    vendor_name: str
    quoted_price: float
    recommended_target_price: float
    fallback_price: float
    leverage_points: list[str]
    talking_points: list[str]
    anticipated_objections: list[str]
    historical_strategies_replayed: list[dict[str, Any]]
    draft_email: str
    human_approval_required: bool = True
    memory_evidence: list[MemoryEvidenceItem]


class ApprovalAction(BaseModel):
    vendor_id: str
    decision: Literal["approved", "rejected", "modified"]
    actor: str = Field(default="procurement-lead", max_length=100)
    note: str = Field(default="", max_length=1000)


class BenchmarkExecuteRequest(BaseModel):
    modes: list[Literal["price_only", "stateless_tco", "competitive_retrieval", "hindsight_memory"]] = Field(
        default=["price_only", "stateless_tco", "competitive_retrieval", "hindsight_memory"]
    )
    use_live_llm: bool = False


class SessionRequest(BaseModel):
    user_id: str = Field(default="rohan-new-lead", min_length=2, max_length=80)
    org_id: str = Field(default="org-acme-manufacturing", min_length=3, max_length=64)
    role: Literal["procurement_lead", "viewer"] = "procurement_lead"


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
