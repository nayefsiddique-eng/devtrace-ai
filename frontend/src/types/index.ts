export interface CostAssumption {
  label: string;
  amount_inr: number;
  category: 'confirmed_cost' | 'historical_observation' | 'future_estimate' | 'confirmed_discount';
  rationale: string;
}

export interface TCOBreakdown {
  vendor_id: string;
  vendor_name: string;
  quoted_price: number;
  shipping_cost: number;
  additional_charges: number;
  historical_rework_cost: number;
  historical_delay_cost: number;
  expected_replacement_cost: number;
  confirmed_discount: number;
  total_historical_hidden_cost: number;
  total_adjusted_cost: number;
  price_rank: number;
  tco_rank: number;
  reliability_score: number;
  rehabilitation_status: string;
  assumptions: CostAssumption[];
}

export interface MemoryEvidenceItem {
  memory_id: string;
  text: string;
  memory_type: string;
  timestamp: string | null;
  source: string;
  relevance_reason: string;
  contradicts_prior: boolean;
  tags: string[];
}

export interface MemoryTransparencyPayload {
  bank_id: string;
  hindsight_connected: boolean;
  mode: 'hindsight_live' | 'hindsight_fallback_db';
  retrieved_memories: MemoryEvidenceItem[];
  contradictions_detected: string[];
  reflection_summary: string;
  confidence_level: 'high' | 'medium' | 'low' | 'insufficient_evidence';
  abstention_recommended: boolean;
  abstention_reason: string | null;
}

export interface DecisionRecommendation {
  request_id: string;
  request_title: string;
  cheapest_quoted_vendor_id: string;
  cheapest_quoted_vendor_name: string;
  recommended_vendor_id: string | null;
  recommended_vendor_name: string | null;
  estimated_savings_vs_cheapest_inr: number;
  human_approval_required: boolean;
  approval_status: string;
  executive_summary: string;
  key_risks: string[];
  preventive_actions: string[];
  tco_comparisons: TCOBreakdown[];
  memory_transparency: MemoryTransparencyPayload;
}

export interface VendorSummary {
  id: string;
  org_id: string;
  name: string;
  category: string;
  reliability_score: number;
  on_time_rate: number;
  quality_acceptance_rate: number;
  rehabilitation_status: string;
  notes: string;
  is_demo: boolean;
  total_outcomes: number;
  avg_hidden_cost_inr: number;
}

export interface NegotiationStrategyOut {
  vendor_id: string;
  vendor_name: string;
  quoted_price: number;
  recommended_target_price: number;
  fallback_price: number;
  leverage_points: string[];
  talking_points: string[];
  anticipated_objections: string[];
  historical_strategies_replayed: Array<{
    outcome_id: string;
    strategy: string;
    succeeded: boolean;
    quoted_price: number;
    final_price: number;
    notes: string;
  }>;
  draft_email: string;
  human_approval_required: boolean;
  memory_evidence: MemoryEvidenceItem[];
}
