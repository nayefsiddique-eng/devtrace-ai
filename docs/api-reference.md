# API Reference — NEGOTIA AI

All endpoints are scoped by the `X-Org-Id` request header (defaults to `org-acme-manufacturing`). Interactive OpenAPI docs are available at `http://localhost:8000/docs` when running the backend.

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Database, Hindsight, and LLM provider health status |
| `GET` | `/api/dashboard` | Executive KPIs, active savings, and recent activity |
| `GET` | `/api/requests` | List procurement requests for the organisation |
| `POST` | `/api/requests` | Create a new procurement request |
| `GET` | `/api/requests/{id}/evaluate` | Run deterministic TCO + Hindsight recall & reflect |
| `POST` | `/api/requests/{id}/counterfactual` | Simulate what-if pricing or SLA guarantees |
| `POST` | `/api/requests/{id}/approve` | Record human-in-the-loop approval/rejection |
| `POST` | `/api/quotations/upload` | Safe `.csv` / `.pdf` quotation ingestion & sanitization |
| `GET` | `/api/vendors` | List suppliers with recency-weighted reliability metrics |
| `GET` | `/api/vendors/{id}` | Supplier profile, outcomes, commitments, and memories |
| `GET` | `/api/commitments` | List supplier commitments & violation status |
| `GET` | `/api/outcomes` | List verified procurement outcomes |
| `POST` | `/api/outcomes` | Verify outcome & retain into Hindsight (`aretain`) |
| `POST` | `/api/negotiations/strategy` | Generate target/fallback pricing & approval-gated email |
| `GET` | `/api/memory/explore` | Search Hindsight bank & build provenance graph |
| `POST` | `/api/benchmarks/run` | Execute 3-way benchmark suite |
| `GET` | `/api/benchmarks/results` | Fetch latest recorded benchmark runs |
| `POST` | `/api/demo/seed` | Seed synthetic 3-stage demonstration dataset |
| `POST` | `/api/demo/rehabilitate` | Trigger Stage 3 adaptive vendor rehabilitation |
| `POST` | `/api/demo/reset` | Reset synthetic demonstration dataset |
| `GET` | `/api/settings` | Non-secret runtime config & security audit logs |
