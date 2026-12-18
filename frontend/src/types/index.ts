export interface StaticFinding {
  pattern_key: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  classification: 'confirmed_pattern' | 'suspected_regression';
  summary: string;
  recommended_test: string;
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

export interface ChangeReviewAnalysis {
  review_id: string;
  repo_id: string;
  repo_name: string;
  title: string;
  component_path: string;
  status: string;
  verdict: 'regression_flagged' | 'properly_protected' | 'clean' | 'insufficient_evidence';
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  human_approval_required: boolean;
  executive_summary: string;
  static_findings: StaticFinding[];
  avoid_failed_fixes: string[];
  recommended_regression_tests: string[];
  preventive_actions: string[];
  memory_transparency: MemoryTransparencyPayload;
}

export interface RepositorySummary {
  id: string;
  org_id: string;
  name: string;
  full_name: string;
  language: string;
  source_type: string;
  stability_score: number;
  regression_rate: number;
  rehabilitation_status: string;
  notes: string;
  is_demo: boolean;
  total_incidents: number;
}

export interface DecisionStudioOut {
  repo_id: string;
  repo_name: string;
  title: string;
  recommended_approach: string;
  failed_approaches_to_avoid: string[];
  architectural_constraints: string[];
  suggested_regression_tests: string[];
  historical_adrs_recalled: Array<{
    id: string;
    title: string;
    decision: string;
    tradeoffs: string;
    outcome_status: string;
  }>;
  human_approval_required: boolean;
  memory_evidence: MemoryEvidenceItem[];
}
