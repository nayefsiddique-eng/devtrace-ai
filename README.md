<p align="center">
  <img src="assets/branding/banner.svg" alt="NEGOTIA AI Banner" width="100%" />
</p>

<p align="center">
  <img src="assets/branding/logo-wordmark.svg" alt="NEGOTIA AI Wordmark" height="44" />
</p>

<p align="center">
  <strong>Negotiate with experience. Procure with intelligence.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Hindsight-Memory_Engine-159A78?style=flat-square" alt="Hindsight Memory" />
  <img src="https://img.shields.io/badge/FastAPI-Python_3.12+-101418?style=flat-square" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-TypeScript_Vite-181E24?style=flat-square" alt="React TypeScript" />
  <img src="https://img.shields.io/badge/License-MIT-68737D?style=flat-square" alt="MIT License" />
</p>

---

## 1. Product Positioning

**NEGOTIA AI** is an outcome-aware procurement and negotiation intelligence agent built for the **AI Agents That Learn Using Hindsight** hackathon. Rather than acting as a stateless chatbot or price-only dashboard, it retains verified purchasing outcomes inside **Vectorize Hindsight** and pairs contextual memory with a **deterministic Python Total Cost of Ownership (TCO) engine**.

> **Core philosophy:** *The cheapest quotation is not always the cheapest decision.*

---

## 2. Working Product Preview

| Executive Command Centre | Intelligent Quotation & TCO Comparison |
| :---: | :---: |
| ![Executive Command Centre](assets/screenshots/overview.png) | ![Intelligent Quotation Comparison](assets/screenshots/quotations.png) |

---

## 3. Problem Statement

Enterprise procurement teams repeatedly lose margin because:
- Historical supplier rework, quality rejections, and late-delivery penalties are forgotten across purchasing cycles and employee turnover.
- Bid comparisons optimize for **quoted upfront price** instead of **actual landed cost**.
- Static vendor ratings permanently penalize suppliers even after verified manufacturing improvements.

## 4. Proposed Solution

NEGOTIA AI closes the procurement feedback loop by combining:
1. **Persistent Institutional Memory**: Org-isolated Vectorize Hindsight memory banks (`negotia-{org_id}`) retain verified outcomes, commitments, and negotiation strategies.
2. **Deterministic Financial Math**: All TCO calculations, recency-weighted hidden costs, and supplier rankings are computed deterministically in Python—never by an LLM.
3. **Human-in-the-Loop Governance**: Contract awards and negotiation emails always require explicit human approval.

## 5. Key Differentiators

- **Hidden Cost Detection**: Flags when the lowest upfront bid carries historical rework and delay exposure that makes it more expensive overall.
- **Adaptive Vendor Rehabilitation**: Recognizes when recent consecutive clean deliveries contradict older failures and updates recommendations accordingly.
- **Confidence & Explicit Abstention**: Abstains from automated award recommendations when an organisation's memory bank has zero verified history for candidate suppliers.
- **Counterfactual Decision Simulator**: Lets teams test what-if pricing and defect-replacement guarantees without mutating verified records.
- **Memory Transparency Panel**: Exposes every recalled memory, timestamp, provenance, contradiction signal, and reflection synthesis.

---

## 6. Interactive Application Screenshots

| Memory Intelligence Explorer | Three-Way Benchmark Laboratory |
| :---: | :---: |
| ![Memory Intelligence Explorer](assets/screenshots/memory-explorer.png) | ![Benchmark Laboratory](assets/screenshots/benchmark-lab.png) |

---

## 7. System Architecture

<p align="center">
  <img src="assets/diagrams/system-architecture.svg" alt="NEGOTIA AI System Architecture" width="100%" />
</p>

## 8. AI Agent Orchestration

<p align="center">
  <img src="assets/diagrams/agent-orchestration.svg" alt="AI Agent Orchestration" width="100%" />
</p>

## 9. Hindsight Integration & Continuous Experience Lifecycle

NEGOTIA AI integrates `hindsight-client>=1.3.2` in [backend/app/memory/hindsight_service.py](backend/app/memory/hindsight_service.py) using `acreate_bank`, `aretain`, `arecall`, and `areflect`.

<p align="center">
  <img src="assets/diagrams/hindsight-lifecycle.svg" alt="Hindsight Continuous Experience-Learning Lifecycle" width="100%" />
</p>

## 10. Procurement Decision Workflow

<p align="center">
  <img src="assets/diagrams/procurement-workflow.svg" alt="Procurement Decision Workflow" width="100%" />
</p>

## 11. Adaptive Supplier Intelligence (3-Stage Demo)

<p align="center">
  <img src="assets/diagrams/adaptive-vendor-intelligence.svg" alt="Adaptive Vendor Intelligence" width="100%" />
</p>

---

## 12. Real Benchmark Results (32 Scenarios × 4 Configurations)

Measured across **32 independent scenarios** in [benchmarks/scenarios/procurement_scenarios.json](benchmarks/scenarios/procurement_scenarios.json) (`128` evaluations; raw JSON preserved in [benchmarks/results/latest_benchmark_report.json](benchmarks/results/latest_benchmark_report.json)).

> **Qualification:** Local benchmark runs evaluate the deterministic TCO engine and Hindsight-modeled memory logic (`Verified DB Fallback` mode) without a live Hindsight server or LLM API key. Live Hindsight Cloud + LLM latency/accuracy requires configuring `.env` and running `scripts/verify_live_hindsight.py`.

| Configuration | Accuracy | Mean Cost Error | Cold-Start Abstention | Rehabilitation & Noise Filtering |
| :--- | :---: | :---: | :---: | :---: |
| **1. Conventional Price-Only** | 28.12% (9/32) | ₹3,062.50 | No | No |
| **2. Stateless TCO (Cost Engine Only)** | 28.12% (9/32) | ₹2,968.75 | No | No |
| **3. Competitive Historical Retrieval** | 75.00% (24/32) | ₹822.92 | No | No |
| **4. Hindsight Memory Model (Local)** | **100.00% (32/32)** | **₹211.98** | **Yes** | **Yes** |

Reproduce anytime via `POST /api/benchmarks/run` or the **Benchmark Lab** UI. See [docs/benchmark-results.md](docs/benchmark-results.md).

---

## 13. Technical Stack

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4, TanStack Query, Recharts, Framer Motion, Lucide Icons
- **Backend**: Python, FastAPI, Pydantic v2, SQLAlchemy, `pypdf`, `groq`
- **Memory**: Vectorize Hindsight (`hindsight-client>=1.3.2`)
- **Database**: SQLite (MVP) with PostgreSQL compatibility via `DATABASE_URL`
- **Infrastructure**: Docker, Docker Compose, GitHub Actions CI ([.github/workflows/ci.yml](.github/workflows/ci.yml))

---

## 14. Installation & Quick Start

### Backend

```bash
cp .env.example .env
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` and click **Launch Judge Workspace**.

### Run Automated Tests

```bash
cd backend
python -m pytest tests -v
```

---

## 15. Environment Configuration

Copy [.env.example](.env.example) to `.env` and configure:
- `HINDSIGHT_BASE_URL` (default `http://localhost:8888`) and `HINDSIGHT_API_KEY`
- `LLM_PROVIDER` (`groq`, `openai`, or `ollama`), `LLM_MODEL`, and provider API key
- `DATABASE_URL` (defaults to `sqlite:///./negotia_ai.db`; supports PostgreSQL)

## 16. Docker Deployment

```bash
cp .env.example .env
docker compose up --build
```

Starts `hindsight` (`:8888`), `backend` (`:8000`), and `frontend` (`:5173`) using [docker-compose.yml](docker-compose.yml).

## 17. API Documentation

Full endpoint reference in [docs/api-reference.md](docs/api-reference.md) and interactive Swagger UI at `http://localhost:8000/docs`.

## 18. Security Considerations

- **Authenticated Organisation Isolation & RBAC**: HMAC-SHA256 signed session tokens (`POST /api/auth/session`) bind `user_id`, `org_id`, and `role` (`procurement_lead` vs `viewer`). Cross-org `X-Org-Id` spoofing and unauthorized approvals are rejected with `403 Forbidden`.
- **Prompt Injection Mitigation**: Uploaded `.csv`/`.pdf` quotations and retrieved memories are sanitized in [backend/app/security/sanitizer.py](backend/app/security/sanitizer.py).
- **Credential Hygiene**: API keys remain server-side and are redacted from audit logs. See [SECURITY.md](SECURITY.md).

## 19. Known Limitations

- If no live Hindsight server is reachable at `HINDSIGHT_BASE_URL`, `HindsightService` transparently falls back to verified SQLite records and labels the UI as **Verified DB Fallback**.
- Synthetic demonstration data is clearly labelled `[SYNTHETIC DEMO]` and is resettable from **Overview**.

## 20. Roadmap

- Multi-stage PO approval chains and ERP/SAP webhook connectors.
- Live Hindsight Cloud telemetry and token/latency streaming in Benchmark Lab.
- Automated PDF line-item OCR for multi-page supplier schedules.

## 21. Contributors & Acknowledgements

- Built by the **NEGOTIA AI** team for the **AI Agents That Learn Using Hindsight** hackathon.
- Powered by [Vectorize Hindsight](https://hindsight.ai). See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).
