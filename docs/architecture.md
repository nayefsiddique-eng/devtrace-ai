# NEGOTIA AI — Technical Architecture

## Overview

NEGOTIA AI separates **deterministic financial computation** from **persistent contextual memory** and **LLM reasoning**:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        React + TypeScript + Vite                        │
│  Overview · Quotations · Vendors · Negotiation Studio · Memory Explorer │
│                 Benchmark Lab · Commitments · History                   │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    │ REST (X-Org-Id isolated)
┌───────────────────────────────────▼─────────────────────────────────────┐
│                          FastAPI Orchestrator                           │
│  ┌─────────────────────┐  ┌──────────────────┐  ┌────────────────────┐  │
│  │ Deterministic TCO   │  │ HindsightService │  │ LLM Provider       │  │
│  │ Engine (Python)     │  │ (retain/recall/  │  │ (Groq/OpenAI/      │  │
│  │                     │  │  reflect)        │  │  Ollama)           │  │
│  └──────────┬──────────┘  └────────┬─────────┘  └────────────────────┘  │
│             ▼                      ▼                                    │
│  ┌─────────────────────┐  ┌──────────────────┐                          │
│  │ SQLite / PostgreSQL │  │ Vectorize        │                          │
│  │ (Authoritative      │  │ Hindsight Server │                          │
│  │  Transactions)      │  │ (Org Banks)      │                          │
│  └─────────────────────┘  └──────────────────┘                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Security & Governance

- **Organisation Isolation**: Every database query and Hindsight memory bank (`{prefix}-{org_id}`) is scoped by `X-Org-Id`.
- **Prompt Injection Mitigation**: Uploaded CSV/PDF quotations and retrieved memories are sanitized by `app/security/sanitizer.py` before reaching any prompt.
- **Human-in-the-Loop**: External emails and procurement awards require explicit human approval (`POST /api/requests/{id}/approve`).
