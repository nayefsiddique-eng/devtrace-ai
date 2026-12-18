# API Reference — DEVTRACE AI

All protected endpoints require a signed Bearer token from `POST /api/auth/session` and matching `X-Org-Id` header (defaults to `org-acme-engineering`). Interactive OpenAPI docs are available at `http://localhost:8000/docs`.

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Database, Hindsight, and LLM provider health status |
| `POST` | `/api/auth/session` | Issue signed session token for synthetic demo workspaces |
| `GET` | `/api/dashboard` | Engineering Command Centre KPIs and stability overview |
| `GET` | `/api/repositories` | List connected repositories with stability & regression rates |
| `POST` | `/api/repositories/import-github` | Import commits and unverified issues from GitHub |
| `GET` | `/api/reviews` | List pull requests and code changes |
| `POST` | `/api/reviews` | Submit a new code change or diff for review |
| `POST` | `/api/reviews/upload` | Safe code/diff file upload & secret/injection sanitization |
| `GET` | `/api/reviews/{id}/analyze` | Run static/contextual analysis + Hindsight recall & reflect |
| `POST` | `/api/reviews/{id}/approve` | Record `engineering_lead` merge decision with override warnings |
| `GET` | `/api/incidents` | List engineering incidents & verification feedback |
| `POST` | `/api/incidents` | Record verified incident/fix (`confirmed`/`resolved` retains in Hindsight) |
| `POST` | `/api/decisions/advise` | Engineering Decision Studio: recall ADRs & failed approaches |
| `GET` | `/api/memory/explore` | Search Hindsight bank & build provenance graph |
| `POST` | `/api/benchmarks/run` | Execute 4-way regression benchmark suite |
| `GET` | `/api/benchmarks/results` | Fetch latest recorded benchmark runs |
| `POST` | `/api/demo/seed` | Seed synthetic IDOR regression demonstration |
| `POST` | `/api/demo/reset` | Reset synthetic demonstration workspace |
| `GET` | `/api/settings` | Non-secret runtime config & security audit logs |
