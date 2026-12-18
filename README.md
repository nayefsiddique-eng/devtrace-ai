<p align="center">
  <img src="assets/branding/banner.svg" alt="DEVTRACE AI — Adaptive Engineering Memory & Regression Prevention Agent" width="100%" />
</p>

<p align="center">
  <a href="#product-overview">Overview</a> ·
  <a href="#working-product-showcase">Demo</a> ·
  <a href="#signature-capabilities">Intelligence</a> ·
  <a href="#system-architecture">Architecture</a> ·
  <a href="#experimental-results">Benchmarks</a> ·
  <a href="#quick-start">Installation</a> ·
  <a href="#api-and-developer-documentation">Documentation</a>
</p>

---

## Product Overview

Engineering teams repeatedly encounter vulnerabilities, regressions, and architectural mistakes because previous engineering experiences are fragmented across commits, issues, and developer conversations.

**DEVTRACE AI** turns verified engineering experiences into persistent contextual intelligence. Built on **Vectorize Hindsight**, it retains human-verified root causes, failed patches, architectural decisions (ADRs), and regression tests inside organisation-isolated memory banks—recalling them during code review to catch recurring mistakes without blindly flagging properly protected code.

> **Every bug fixed becomes a lesson remembered.**

---

## Working Product Showcase

| Engineering Command Centre | Intelligent Change Review (`PR #204`) |
| :---: | :---: |
| ![Engineering Command Centre](assets/screenshots/overview.png) | ![Intelligent Change Review](assets/screenshots/change-review.png) |

| Memory Explorer | Regression Intelligence |
| :---: | :---: |
| ![Memory Explorer](assets/screenshots/memory-explorer.png) | ![Regression Intelligence](assets/screenshots/regression-intelligence.png) |

| Benchmark Laboratory | Mobile Responsive Drawer (`390×844`) |
| :---: | :---: |
| ![Benchmark Laboratory](assets/screenshots/benchmark-lab.png) | ![Mobile Overview](assets/screenshots/overview-mobile.png) |

---

## Signature Capabilities

- **Historical Mistake Detection**: Recognises previously documented vulnerability and bug patterns even when variable names, file paths, or frameworks change.
- **Security Regression Prevention**: Pairs non-executing cross-framework static checks (FastAPI, Express, Django, Go) with historical incident recall and targeted regression test recommendations.
- **Failed-Fix Memory**: Explicitly warns engineers away from patches that previously failed under similar constraints (e.g., regex-only header validation).
- **Architectural Decision Recall**: Surfaces past ADRs, trade-offs, and constraints in the **Engineering Decision Studio**.
- **Context-Aware Code Review**: Distinguishes vulnerable patterns (`PR #204`) from properly protected lookalikes (`PR #205` using `AuthContext`) to keep false positives low.
- **Evidence-Grounded Recommendations**: Attaches recalled memory IDs, timestamps, provenance, and `areflect` synthesis to every review.
- **Cross-Session Engineering Intelligence**: New team members inherit institutional lessons immediately without having participated in earlier incidents.
- **Verified Outcome Learning**: Only human-`confirmed` or `resolved` outcomes enter Hindsight; unconfirmed GitHub issues and `false_positive` alerts are excluded.
- **Uncertainty Handling & Abstention**: Explicitly abstains (`insufficient_evidence`) when a repository or pattern has no verified history.

---

## How DEVTRACE Learns

<p align="center">
  <img src="assets/diagrams/how-devtrace-learns.svg" alt="How DEVTRACE Learns" width="100%" />
</p>

---

## Technical Differentiation

| Capability | Traditional Static Analysis | Stateless AI Code Review | Conventional Historical Retrieval | **DEVTRACE AI (Hindsight Memory)** |
| :--- | :--- | :--- | :--- | :--- |
| **Lookalike Clearance** | Flags keyword matches without auth context | Context-aware on diff, zero history | Context-aware on diff, flat chunk lookup | **Clears protected lookalikes while recalling verified incident context** |
| **Failed-Fix Memory** | None | None | Treats failed & valid fixes equally | **Warns away from previously failed patches** |
| **Superseded / Obsolete Fixes** | Requires manual rule updates | Unaware of internal deprecations | Retrieves outdated ADRs alongside new ones | **Flags superseded patterns from verified history** |
| **Memory Governance** | Static rule files | None | Indexes unverified issues equally | **Verified-only retention (`confirmed`/`resolved`)** |
| **Cold-Start Behaviour** | Runs rules regardless of history | Generates confident-sounding guesses | Proceeds without abstaining | **Explicitly abstains (`insufficient_evidence`)** |

See [docs/competitive-analysis.md](docs/competitive-analysis.md).

---

## System Architecture

<p align="center">
  <img src="assets/diagrams/system-architecture.svg" alt="DEVTRACE AI System Architecture" width="100%" />
</p>

---

## Hindsight Integration

DEVTRACE AI integrates `hindsight-client>=1.3.3` in [backend/app/memory/hindsight_service.py](backend/app/memory/hindsight_service.py):

- **Retain (`aretain`)**: Stores verified engineering incidents, root causes, failed fixes, and regression tests into `devtrace-{org_id}` with structured tags (`repo:...`, `pattern:...`, `status:...`) and provenance metadata.
- **Recall (`arecall`)**: Retrieves relevant historical incidents by repository, pattern, and semantic similarity during Change Review and Engineering Studio consultations.
- **Reflect (`areflect`)**: Synthesizes recalled facts to identify recurring vulnerabilities, failed fixes to avoid, and component rehabilitation signals.
- **Live Mode vs. Local Fallback**: When `HINDSIGHT_STRICT_LIVE=true`, Hindsight failures raise immediately without fallback. When `HINDSIGHT_STRICT_LIVE=false` and no Hindsight server is reachable, the service transparently switches to `Verified DB Fallback` (labelled in the UI).

See [docs/hindsight-integration.md](docs/hindsight-integration.md).

---

## Experimental Results

### 1. Focused 8-Scenario Live Hindsight Cloud Benchmark (`HINDSIGHT_STRICT_LIVE=true`)

<p align="center">
  <img src="assets/diagrams/live-benchmark-chart.svg" alt="Focused 8-Scenario Live Hindsight Cloud Benchmark" width="100%" />
</p>

Evaluated live against **Vectorize Hindsight Cloud** (`https://api.hindsight.vectorize.io`, bank `devtrace-org-live-bench8`) on a curated 8-scenario dataset ([live_hindsight_benchmark.json](benchmarks/results/live_hindsight_benchmark.json)):

| Configuration | Accuracy | False Positives | Mean End-to-End Latency |
| :--- | :---: | :---: | :---: |
| **Stateless Baseline** (`analyze_code_safely` only) | 62.50% (5/8) | 0 | 0.06 ms |
| **Live Hindsight Cloud** (`arecall` + `analyze_code_safely`) | **100.00% (8/8)** | **0** | **1,160.3 ms** |

- **Absolute improvement**: **+37.5 percentage points** (`100%` vs `62.5%`) driven by cold-start abstention (`ENG-17`) and recall of superseded/failed fixes (`ENG-23`, `ENG-24`).

### 2. Extended 32-Scenario Local Benchmark (Separately Labelled)

Evaluated locally in `Verified DB Fallback` mode across 32 cross-framework scenarios ([engineering_scenarios.json](benchmarks/scenarios/engineering_scenarios.json), raw JSON in [latest_benchmark_report.json](benchmarks/results/latest_benchmark_report.json)) — **not** a live Hindsight Cloud benchmark:

| Configuration | Accuracy | False Positives | Mean Local Latency |
| :--- | :---: | :---: | :---: |
| **Static Rules Only** | 50.00% (16/32) | 8 | 0.0285 ms |
| **Stateless Review** | 75.00% (24/32) | 0 | 0.2083 ms |
| **Conventional RAG** | 75.00% (24/32) | 0 | 0.0378 ms |
| **Hindsight Memory Model (Local)** | **100.00% (32/32)** | **0** | 0.0458 ms |

See [docs/benchmark-results.md](docs/benchmark-results.md).

---

## Technology Stack

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4, TanStack Query, Recharts, Framer Motion, Lucide Icons
- **Backend**: Python, FastAPI, Pydantic v2, SQLAlchemy, `httpx`
- **Memory & LLM**: Vectorize Hindsight (`hindsight-client`), Groq (`openai/gpt-oss-120b`) / OpenAI / Ollama
- **Database & Infra**: SQLite (MVP) / PostgreSQL-compatible, Docker Compose, GitHub Actions CI

---

## Quick Start

### 1. Clone & Configure Environment

```bash
git clone https://github.com/nayefsiddique-eng/devtrace-ai.git
cd devtrace-ai
cp .env.example .env
```

Edit `.env` with your own credentials (never commit `.env`):
- For **Demo / Local Fallback Mode**: Leave `HINDSIGHT_STRICT_LIVE=false`.
- For **Genuine Hindsight Cloud Mode**: Set `HINDSIGHT_BASE_URL=https://api.hindsight.vectorize.io`, `HINDSIGHT_API_KEY=<your-key>`, `HINDSIGHT_STRICT_LIVE=true`, and `GROQ_API_KEY=<your-key>`.

### 2. Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` and click **Launch Engineering Workspace**.

### 4. Docker Execution

```bash
cp .env.example .env
docker compose up --build
```

### 5. Run Tests

```bash
cd backend
# Offline unit & regression suite
python -m pytest tests/test_devtrace.py -k "not test_live_hindsight_roundtrip" -v

# Live Hindsight Cloud integration test (requires funded Hindsight key)
HINDSIGHT_LIVE_TEST=1 python -m pytest tests/test_devtrace.py::test_live_hindsight_roundtrip -v
```

---

## API and Developer Documentation

- [System Architecture](docs/architecture.md)
- [Hindsight Integration](docs/hindsight-integration.md)
- [API Reference](docs/api-reference.md)
- [Benchmark Methodology & Results](docs/benchmark-results.md)
- [90-Second Demonstration Guide](docs/demo-guide.md)
- [Hackathon Submission Package](docs/submission-package.md)
- [Security Documentation](SECURITY.md)
- [Contribution Guidelines](CONTRIBUTING.md)

---

## Security and Privacy

- **Authenticated Workspace Isolation**: Signed HMAC-SHA256 session tokens (`POST /api/auth/session`) bind `org_id` and `role` (`engineering_lead` vs. `viewer`). Cross-org `X-Org-Id` spoofing and `viewer` approval attempts return `403 Forbidden`.
- **No Arbitrary Code Execution**: Imported diffs and GitHub issues are analyzed as static text; secrets (`gsk_`, `hsk_`, `ghp_`, `github_pat_`, private keys) and prompt-injection payloads are sanitized in [backend/app/security/sanitizer.py](backend/app/security/sanitizer.py).
- **Known Limitations**: This is a hackathon prototype—session auth is an MVP layer (not enterprise SSO/OIDC), and static pattern detection covers a curated set of cross-framework rules rather than universal vulnerability discovery.

---

## Roadmap

- Automated GitHub Pull Request webhook & inline diff comments
- CI/CD status check integrations (GitHub Actions / GitLab CI)
- Expanded AST-based rules across Rust, Java, and TypeScript monorepos
- Cross-repository shared organisational knowledge graphs
- Larger, independently curated multi-repo evaluation datasets

---

## Project Attribution

- Built for the **AI Agents That Learn Using Hindsight** hackathon.
- Powered by [Vectorize Hindsight](https://hindsight.ai).
- Licensed under the [MIT License](LICENSE).
