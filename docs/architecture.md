# DEVTRACE AI — Technical Architecture

## Overview

DEVTRACE AI separates **non-executing static/contextual code analysis** from **persistent Vectorize Hindsight memory** and **bounded LLM synthesis**:

```
┌────────────────────────────────────────────────────────────────────────────┐
│                        React 19 + TypeScript + Vite                        │
│  Overview · Repositories · Change Review · Engineering Studio · Regression │
│        Incident History · Memory Explorer · Benchmark Lab · Settings       │
└────────────────────────────────────┬───────────────────────────────────────┘
                                     │ REST (Bearer Token + X-Org-Id)
┌────────────────────────────────────▼───────────────────────────────────────┐
│                          FastAPI Orchestrator                              │
│  ┌──────────────────────┐  ┌──────────────────┐  ┌───────────────────────┐ │
│  │ Cross-Framework      │  │ HindsightService │  │ LLMProvider           │ │
│  │ Regression Engine    │  │ (retain/recall/  │  │ (Groq/OpenAI/Ollama)  │ │
│  │ (Non-Executing)      │  │  reflect)        │  │                       │ │
│  └──────────┬───────────┘  └────────┬─────────┘  └───────────────────────┘ │
│             ▼                       ▼                                      │
│  ┌──────────────────────┐  ┌──────────────────┐                            │
│  │ SQLite / PostgreSQL  │  │ Vectorize        │                            │
│  │ (Authoritative State │  │ Hindsight Cloud  │                            │
│  │  & Audit Logs)       │  │ (Org Banks)      │                            │
│  └──────────────────────┘  └──────────────────┘                            │
└────────────────────────────────────────────────────────────────────────────┘
```

## Security & Governance

- **Organisation Isolation & RBAC**: Signed HMAC-SHA256 session tokens bind `org_id` and `role` (`engineering_lead` vs. `viewer`).
- **Prompt Injection & Secret Redaction**: Imported code diffs, GitHub issues, and recalled memories are sanitized in `backend/app/security/sanitizer.py`.
- **Human-in-the-Loop**: Merge approvals (`POST /api/reviews/{id}/approve`) and authoritative memory retentions (`POST /api/incidents`) require explicit `engineering_lead` action.
