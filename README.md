<p align="center">
  <img src="assets/branding/banner.svg" alt="DEVTRACE AI Banner" width="100%" />
</p>

<p align="center">
  <img src="assets/branding/logo-wordmark.svg" alt="DEVTRACE AI Wordmark" height="44" />
</p>

<p align="center">
  <strong>Every bug fixed becomes a lesson remembered.</strong>
</p>

---

## 1. Product Positioning

**DEVTRACE AI** is an adaptive engineering memory and regression prevention agent built on **Vectorize Hindsight** (pivoted from NEGOTIA AI while preserving the original repository separately). It remembers previous software failures, security vulnerabilities, failed fixes, architectural decisions (ADRs), and verified remediations—helping engineering teams prevent regressions without blindly flagging properly protected code.

## 2. Signature Live Demo

1. **Historical Incident**: An API trusted a client-supplied `X-Org-Id` header without session binding, enabling cross-organisation IDOR.
2. **Verified Remediation**: Bound `org_id` to `AuthContext` (`Depends(get_auth_context)`) + regression test `test_cross_org_header_spoofing_blocked_403` (noting that regex-only header validation previously failed).
3. **PR #204 (Vulnerable Regression)**: New billing export endpoint trusts `X-Org-Id` directly → DEVTRACE flags `regression_flagged`, recalls the historical IDOR + failed regex fix, and recommends `test_cross_org_header_spoofing_blocked_403`.
4. **PR #205 (Properly Protected)**: New audit export endpoint uses `Depends(get_auth_context)` and `auth.org_id` → DEVTRACE clears it as `properly_protected` with **0 false positives**.

## 3. Benchmark Results (16 Scenarios × 4 Configurations)

Measured across [benchmarks/scenarios/engineering_scenarios.json](benchmarks/scenarios/engineering_scenarios.json) (raw output in [benchmarks/results/latest_benchmark_report.json](benchmarks/results/latest_benchmark_report.json)):

| Configuration | Accuracy | False Positives | Cold-Start Abstention |
| :--- | :---: | :---: | :---: |
| **Static Rules Only** | 50.0% (8/16) | 5 | No |
| **Stateless Review** | 81.25% (13/16) | 0 | No |
| **Conventional RAG** | 50.0% (8/16) | 5 | No |
| **Hindsight Memory Model (Local)** | **100.0% (16/16)** | **0** | **Yes** |

> **Honest Qualification:** Local benchmark runs evaluate the deterministic analyzer and Hindsight-modeled memory logic (`Verified DB Fallback` mode). Live Hindsight Cloud `aretain` currently returns `402 Payment Required` (insufficient credits) on the configured key, and local `hindsight-api-slim` was not started due to the 1.95 GB RAM host constraint.

## 4. Quick Start

```bash
# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate  # or source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

## 5. Security & Governance

- Authenticated HMAC-SHA256 session tokens (`POST /api/auth/session`) restricted to synthetic demo workspaces (`org-acme-engineering`, `org-demo-*`).
- Cross-org `X-Org-Id` spoofing and `viewer` approval attempts return `403 Forbidden`.
- Imported code/diffs are never executed; secrets (`gsk_`, `ghp_`, `hsk_`, private keys) and prompt-injection payloads are sanitized in [backend/app/security/sanitizer.py](backend/app/security/sanitizer.py).
