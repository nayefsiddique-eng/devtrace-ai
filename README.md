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

## 2. Live Application Screenshots

| Engineering Command Centre | Change Review (PR #204 Regression Flagged) |
| :---: | :---: |
| ![DEVTRACE AI Overview](assets/screenshots/overview.png) | ![DEVTRACE AI Change Review](assets/screenshots/change-review.png) |

| Engineering Memory Explorer | Four-Way Benchmark Laboratory |
| :---: | :---: |
| ![DEVTRACE AI Memory Explorer](assets/screenshots/memory-explorer.png) | ![DEVTRACE AI Benchmark Lab](assets/screenshots/benchmark-lab.png) |

## 3. Signature Live Demo

1. **Historical Incident**: An API trusted a client-supplied `X-Org-Id` header without session binding, enabling cross-organisation IDOR.
2. **Verified Remediation**: Bound `org_id` to `AuthContext` (`Depends(get_auth_context)`) + regression test `test_cross_org_header_spoofing_blocked_403` (noting that regex-only header validation previously failed).
3. **PR #204 (Vulnerable Regression)**: New billing export endpoint trusts `X-Org-Id` directly → DEVTRACE flags `regression_flagged`, recalls the historical IDOR + failed regex fix, and recommends `test_cross_org_header_spoofing_blocked_403`.
4. **PR #205 (Properly Protected)**: New audit export endpoint uses `Depends(get_auth_context)` and `auth.org_id` → DEVTRACE clears it as `properly_protected` with **0 false positives**.

## 3. Fair Benchmark Results (32 Scenarios × 4 Configurations)

Measured across [benchmarks/scenarios/engineering_scenarios.json](benchmarks/scenarios/engineering_scenarios.json) (raw output in [benchmarks/results/latest_benchmark_report.json](benchmarks/results/latest_benchmark_report.json)):

| Configuration | Accuracy | False Positives | Obsolete-Fix & Cold-Start Abstention |
| :--- | :---: | :---: | :---: |
| **Static Rules Only** | 50.00% (16/32) | 8 | No |
| **Stateless Review** | 75.00% (24/32) | 0 | No |
| **Conventional RAG (Competitive)** | 75.00% (24/32) | 0 | No |
| **Hindsight Memory Model (Local)** | **100.00% (32/32)** | **0** | **Yes** |

> **Honest Qualification:** All context-aware baselines share the identical `analyze_code_safely` tool. The +25% delta comes strictly from obsolete-fix awareness and cold-start abstention in local `Verified DB Fallback` mode—not from live Hindsight Cloud calls (which currently return `402 Insufficient credits` on `aretain`).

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
