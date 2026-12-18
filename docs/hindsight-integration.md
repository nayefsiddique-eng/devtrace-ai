# Vectorize Hindsight Integration Report — NEGOTIA AI

## 1. Executive Summary

NEGOTIA AI integrates **Vectorize Hindsight** (`hindsight-client>=1.3.2`) as its persistent institutional memory layer in [`backend/app/memory/hindsight_service.py`](../backend/app/memory/hindsight_service.py), paired with a deterministic Python True Cost of Ownership (TCO) engine in [`backend/app/services/cost_engine.py`](../backend/app/services/cost_engine.py) and orchestrated by [`backend/app/agents/orchestrator.py`](../backend/app/agents/orchestrator.py).

> **Architectural boundary:** Hindsight provides persistent, org-isolated contextual memory (`acreate_bank`, `aretain`, `arecall`, `areflect`). It does **not** retrain or fine-tune the underlying language model; contextual improvement comes from retaining verified outcomes and recalling/reflecting on them at decision time.

---

## 2. API Interactions & Memory Lifecycle

| Operation | SDK Method | Trigger Point | Provenance & Scoping |
| :--- | :--- | :--- | :--- |
| **Bank Isolation** | `client.acreate_bank(...)` | First retain per org | `bank_id = f"{prefix}-{org_id}"` |
| **Retain** | `client.aretain(...)` | `POST /api/outcomes` (only when `human_decision` in `verified`, `approved`, `modified`) | `timestamp`, `document_id=outcome.id`, `tags=["vendor:...", "category:...", "decision:...", "quality:..."]`, `metadata` |
| **Recall** | `client.arecall(...)` | `GET /api/requests/{id}/evaluate`, `GET /api/vendors/{id}`, `POST /api/negotiations/strategy`, `GET /api/memory/explore` | `budget="mid"`, `include_entities=True`, `include_source_facts=True`, `tags=vendor_tags`, `tags_match="any"` |
| **Reflect** | `client.areflect(...)` | Same evaluation & exploration flows | Synthesizes contradictions, failed vs. successful tactics, and rehabilitation signals |
| **Health** | `client.aget_version()` | `GET /api/health`, `GET /api/dashboard` | Reports live connectivity vs. transparent SQLite fallback |

---

## 3. Audit Findings & Remediations Implemented

1. **Unverified Outcome Guard**: Added `VERIFIED_DECISIONS = ("verified", "approved", "modified")` enforcement in `retain_outcome`, `recall_and_reflect` fallback queries, contradiction detection, and `ProcurementOrchestrator` so `"rejected"` or unverified claims cannot pollute authoritative memory.
2. **Supplier-Scoped TEMPR Recall**: Updated `arecall` to pass `tags=[f"vendor:{vid}" ...]` with `tags_match="any"` when evaluating candidate suppliers.
3. **Strategy Adaptation in Negotiation Studio**: `build_negotiation_strategy` now extracts previously failed (`not negotiation_succeeded`) and winning tactics from verified history to inject explicit avoidance warnings and proven leverage into `leverage_points` and `talking_points`.

---

## 4. Test Coverage Breakdown (Mocked vs. Persistence vs. Live)

| Test | Type | What It Verifies | Status |
| :--- | :--- | :--- | :--- |
| `test_stage1_hidden_cost_recommendation` | End-to-End API (SQLite) | Hidden costs shift recommendation from Supplier A (`₹59k`) to Supplier B (`₹49k`) | **Passed** |
| `test_stage3_adaptive_vendor_rehabilitation` | End-to-End API (SQLite) | Recent clean deliveries contradict older failures and rehabilitate Supplier A | **Passed** |
| `test_empty_memory_abstention` | End-to-End API (SQLite) | Zero-history suppliers trigger explicit abstention (`recommended_vendor_id=None`) | **Passed** |
| `test_org_isolation` | End-to-End API (SQLite) | `org-beta` cannot access `org-alpha` requests or memory bank | **Passed** |
| `test_persistence_across_app_restarts` | File-backed SQLite across 2 engines | Outcomes & strategies persist across separate application sessions | **Passed** |
| `test_unverified_rejected_outcome_not_authoritative` | Mocked `Hindsight` client | `rejected` outcomes do not call `aretain` | **Passed** |
| `test_hindsight_retain_and_recall_called_with_org_bank` | Mocked `Hindsight` client | `aretain` receives `bank_id="negotia-org-hs-mock"` | **Passed** |
| `test_live_hindsight_roundtrip` | **Real Live Hindsight Server** | Live `acreate_bank` → `aretain` → `arecall` → `areflect` | **Skipped** (requires `HINDSIGHT_LIVE_TEST=1` + running Hindsight server) |

---

## 5. Known Limitations

- **Local Environment**: Docker and `HINDSIGHT_API_KEY` are not configured in this local environment, so live Hindsight server round-trips are verified via a gated integration test (`HINDSIGHT_LIVE_TEST=1`) while local execution runs in transparent `Verified DB Fallback` mode.
