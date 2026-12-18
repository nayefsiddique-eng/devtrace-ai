# Vectorize Hindsight Integration — DEVTRACE AI

## 1. Executive Summary

DEVTRACE AI integrates **Vectorize Hindsight** (`hindsight-client>=1.3.3`) as its persistent institutional memory layer in [`backend/app/memory/hindsight_service.py`](../backend/app/memory/hindsight_service.py), paired with a deterministic Python regression analyzer in [`backend/app/services/regression_engine.py`](../backend/app/services/regression_engine.py) and orchestrated by [`backend/app/agents/orchestrator.py`](../backend/app/agents/orchestrator.py).

> **Architectural boundary:** Hindsight provides persistent, org-isolated contextual memory (`acreate_bank`, `aretain`, `arecall`, `areflect`). It does **not** retrain or fine-tune the underlying language model; contextual improvement comes from retaining verified engineering outcomes and recalling/reflecting on them during code review.

---

## 2. API Interactions & Memory Lifecycle

| Operation | SDK Method | Trigger Point | Provenance & Scoping |
| :--- | :--- | :--- | :--- |
| **Bank Isolation** | `client.acreate_bank(...)` | First retain per org | `bank_id = f"devtrace-{org_id}"` |
| **Retain** | `client.aretain(...)` | `POST /api/incidents` (only when `feedback_status` in `confirmed`, `resolved`) | `timestamp`, `document_id=incident.id`, `tags=["repo:...", "pattern:...", "type:...", "status:..."]`, `metadata` |
| **Recall** | `client.arecall(...)` | `GET /api/reviews/{id}/analyze`, `POST /api/decisions/advise`, `GET /api/memory/explore` | `budget="mid"`, `include_entities=True`, `include_source_facts=True`, `tags_match="any"` |
| **Reflect** | `client.areflect(...)` | Same review & decision flows | Synthesizes recurring vulnerabilities, failed fixes to avoid, and component rehabilitation |
| **Health** | `client.aget_version()` | `GET /api/health`, `GET /api/dashboard` | Reports live connectivity vs. `Verified DB Fallback` |

---

## 3. Live Mode vs. Local Fallback

- **Strict Live Mode (`HINDSIGHT_STRICT_LIVE=true`)**: Disables SQLite fallback so any Hindsight connectivity or retention failure raises immediately. Verified live against `https://api.hindsight.vectorize.io` (`test_live_hindsight_roundtrip`, `PR #204` / `PR #205` E2E demo, and 8-scenario live benchmark).
- **Local Fallback Mode (`HINDSIGHT_STRICT_LIVE=false`)**: If no Hindsight server is reachable, `HindsightService` transparently queries verified SQLite records (`feedback_status in ("confirmed", "resolved")`) and labels the UI badge as **Verified DB Fallback**.

---

## 4. Governance & Verification

- **Verified-Only Retention Guard**: Unconfirmed GitHub issues (`requires_investigation`), `false_positive` alerts, and `not_applicable` items are never retained into Hindsight.
- **Automated Tests** ([`backend/tests/test_devtrace.py`](../backend/tests/test_devtrace.py)):
  - `test_signature_demo_idor_regression_and_protected_lookalike` (Offline/Fallback) — **Passed**
  - `test_empty_memory_abstention` (Offline/Fallback) — **Passed**
  - `test_security_auth_idor_rbac_and_prompt_injection` (Offline/Fallback) — **Passed**
  - `test_verified_only_hindsight_retention` (Mocked `Hindsight` client) — **Passed**
  - `test_benchmark_reproducibility` (Offline/Fallback) — **Passed**
  - `test_cross_framework_generalised_regression_and_protected_lookalikes` (Offline/Fallback) — **Passed**
  - `test_live_hindsight_roundtrip` (**Live Hindsight Cloud**, `HINDSIGHT_LIVE_TEST=1`) — **Passed**
