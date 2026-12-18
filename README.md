<p align="center">
  <img src="assets/branding/banner.svg" alt="NEGOTIA AI Banner" width="100%" />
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

## The Problem

Businesses repeatedly lose margin on procurement because:
- Historical supplier failures, rework costs, and late-delivery penalties are forgotten across purchasing cycles and manager turnover.
- Bid evaluations optimize for **quoted price** instead of **Total Cost of Ownership (TCO)**.
- Static vendor scores permanently penalize suppliers even after verified process improvements.

## The Solution

**NEGOTIA AI** is an outcome-aware procurement and negotiation intelligence agent built on **Vectorize Hindsight**. It pairs **persistent, org-isolated agent memory** (`aretain`, `arecall`, `areflect`) with a **deterministic Python TCO engine** so every quotation is evaluated against verified historical outcomes—while keeping financial math 100% reproducible and human approvals mandatory.

> **Core philosophy:** *The cheapest quotation is not always the cheapest decision.*

---

## Hindsight Experience Lifecycle

```mermaid
flowchart LR
  A[Incoming Quotations<br/>CSV / PDF / Manual] --> B[Recall & Reflect<br/>Hindsight Org Bank]
  B --> C[Deterministic TCO Engine<br/>Rework + Delay + Terms]
  C --> D{Confidence &<br/>Contradictions}
  D -->|Sufficient| E[Evidence-Backed Award<br/>& Negotiation Strategy]
  D -->|Empty / Insufficient| F[Explicit Abstention<br/>Manual Review]
  E --> G[Human Approval]
  G --> H[Verify Actual Outcome]
  H -->|aretain| B
```

---

## Application Screenshots

| Executive Command Centre | Intelligent Quotation & TCO Comparison |
| :---: | :---: |
| ![NEGOTIA AI Overview](assets/screenshots/overview.png) | ![NEGOTIA AI Quotations](assets/screenshots/quotations.png) |

---

## Signature Capabilities

1. **Hidden Cost Detection (Stage 1 Demo)**: Supplier A quotes `₹45,000` vs Supplier B at `₹48,000`. Hindsight recalls `₹14,000` in verified rework/delay costs for Supplier A (`₹59,000` TCO) vs `₹1,000` for Supplier B (`₹49,000` TCO), preventing a `₹10,000` loss.
2. **Institutional Procurement Memory**: Switch manager personas (`Rohan — New Hire` vs `Ananya — Previous Lead`) and retain all verified negotiation leverage and supplier history.
3. **Adaptive Vendor Rehabilitation (Stage 3 Demo)**: Recent consecutive zero-defect, on-time deliveries contradict older failures, automatically updating recency-weighted TCO and surfacing the contradiction in the **Memory Transparency Panel**.
4. **Counterfactual Decision Simulator**: Test what-if pricing and defect-replacement guarantees without mutating verified records.
5. **Three-Way Intelligence Benchmark Lab**: Reproducible evaluation comparing **Stateless**, **Flat DB Retrieval**, and **Hindsight Adaptive** across 4 scenarios (including Cold-Start Abstention and Unseen Logistics Surcharges).

---

## Measured Benchmark Results

| Mode | Decision Accuracy | Cold-Start Abstention | Rehabilitation Adaptation |
| :--- | :---: | :---: | :---: |
| **Stateless (Price-Only)** | 25% (1/4) | No | No |
| **DB Retrieval (Flat Mean)** | 50% (2/4) | No | No |
| **Hindsight Adaptive** | **100% (4/4)** | **Yes** | **Yes** |

See [docs/benchmark-results.md](docs/benchmark-results.md) and `benchmarks/scenarios/procurement_scenarios.json` to inspect or re-run the suite.

---

## Quick Start

### 1. Backend (FastAPI + SQLite + Hindsight Client)

```bash
cp .env.example .env
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (React + TypeScript + Vite)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` and click **Launch Judge Workspace**.

### 3. Docker Compose (Includes Hindsight Server)

```bash
cp .env.example .env
docker compose up --build
```

---

## Security & Governance

- **Org-Isolated Memory Banks**: `negotia-{org_id}` enforced via `X-Org-Id`.
- **Prompt Injection Mitigation**: Uploaded CSV/PDF files and retrieved memories are sanitized in `backend/app/security/sanitizer.py`.
- **Human-in-the-Loop**: External negotiation emails and contract awards require explicit human approval.
- **No LLM Arithmetic**: All TCO calculations are deterministic Python functions covered by unit tests.

See [SECURITY.md](SECURITY.md), [docs/architecture.md](docs/architecture.md), and [docs/hindsight-integration.md](docs/hindsight-integration.md).

---

## Known Limitations & Roadmap

- **Current MVP**: Uses SQLite by default for zero-config local execution (PostgreSQL supported via `DATABASE_URL`). If no live Hindsight server is reachable at `HINDSIGHT_BASE_URL`, `HindsightService` transparently falls back to verified SQLite records and displays `Verified DB Fallback` in the UI.
- **Roadmap**: Multi-tier approval workflows, ERP/SAP PO webhook connectors, and live Hindsight Cloud benchmark telemetry.
