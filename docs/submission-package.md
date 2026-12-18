# DEVTRACE AI — Hackathon Submission Package

## 1. Submission Description (Short & Long)

**Tagline:** *Every bug fixed becomes a lesson remembered.*

**Summary:**  
DEVTRACE AI is an adaptive engineering memory and regression prevention agent built on **Vectorize Hindsight** (`hindsight-client`). Software teams repeatedly reintroduce previously fixed bugs and security vulnerabilities because incident root causes, failed patches, and architectural constraints live in scattered tickets and disappear when engineers rotate. DEVTRACE AI retains human-verified engineering incidents, failed fixes, and architectural decisions (ADRs) in organisation-isolated Hindsight memory banks (`devtrace-{org_id}`), recalls relevant history during pull request review, warns away from previously unsuccessful fixes, clears properly protected lookalike code without false positives, and explicitly abstains when historical evidence is insufficient.

---

## 2. 90-Second Demonstration Video Script

- **0:00–0:15 · The Problem**: Show `PR #204` (`billing/api/export_routes.py`), which trusts a client-supplied `X-Org-Id` header. Explain that a stateless reviewer or new engineer may miss why this is dangerous—or repeat a failed regex-only fix.
- **0:15–0:40 · Live Hindsight Recall & Reflection**: Open **Change Review → PR #204**. Show DEVTRACE AI's **Hindsight Engineering Memory** panel (`hindsight_live`, bank `devtrace-org-acme-engineering`) recalling the historical cross-org IDOR incident, surfacing the failed regex fix warning, and recommending `test_cross_org_header_spoofing_blocked_403`.
- **0:40–0:55 · Lookalike Clearance (0 False Positives)**: Switch to **PR #205** (`core/api/audit_export.py`), which binds `org_id` via `Depends(get_auth_context)`. Show DEVTRACE clears it as `properly_protected` rather than blindly flagging `X-Org-Id` keywords.
- **0:55–1:15 · Verified Feedback & Cross-Session Knowledge**: Open **Repositories** (showing live GitHub import from `pallets/flask`, where unconfirmed issues stay `requires_investigation`) and **Incident History**, showing only `confirmed`/`resolved` outcomes retain into Hindsight.
- **1:15–1:30 · Measured Benchmarks**: Open **Benchmark Lab** and explain the distinction between the **8-scenario live Hindsight Cloud benchmark** (`100%` vs `62.5%` stateless, `1,160.3 ms` mean live latency) and the **32-scenario local benchmark** (`Verified DB Fallback`).

---

## 3. Three-Minute Judges' Pitch

1. **Hook (0:00–0:30)**: Teams don't lack static linters—they lack *institutional memory*. Every year, new hires reintroduce the same cross-tenant IDORs, SQL injections, or obsolete crypto fixes because the *why* behind past incidents is lost.
2. **Solution & Architecture (0:30–1:30)**: DEVTRACE AI pairs **Vectorize Hindsight** (`acreate_bank`, `aretain`, `arecall`, `areflect`) with a **deterministic cross-framework static/contextual analyzer** (`analyze_code_safely`) and **Groq (`openai/gpt-oss-120b`)** structured synthesis.
   - **Verified-only retention**: Only human-`confirmed` or `resolved` outcomes enter Hindsight. Unconfirmed GitHub issues (`requires_investigation`) and `false_positive` alerts are excluded.
   - **Never executes imported code**: All diffs and GitHub imports are treated as untrusted data, sanitized against prompt injection, and redacted for secrets.
3. **Live Evidence & Benchmarks (1:30–2:30)**: Walk through PR #204 vs PR #205 (`hindsight_live`, `9.85s` end-to-end with `areflect`) and the two separately labelled benchmarks (8-scenario live Hindsight Cloud vs. 32-scenario local evaluation).
4. **Honest Scope & Close (2:30–3:00)**: DEVTRACE AI is a functional hackathon prototype with clear governance boundaries—human approval is always required to merge, and the agent abstains when historical evidence is absent.

---

## 4. Architecture Explanation

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4, Recharts, TanStack Query (9 workspace views + responsive mobile drawer).
- **Backend**: FastAPI, SQLAlchemy (SQLite MVP, PostgreSQL-compatible), Pydantic v2, HMAC-SHA256 session tokens with `engineering_lead` / `viewer` RBAC.
- **Memory Layer**: `HindsightService` (`hindsight-client==1.3.3`) with `HINDSIGHT_STRICT_LIVE` support, org-scoped banks (`devtrace-{org_id}`), and transparent `Verified DB Fallback` when offline.
- **LLM Layer**: `LLMProvider` abstraction using Groq (`openai/gpt-oss-120b`) with Pydantic JSON validation.

---

## 5. Difficult Judge Questions & Accurate Answers

1. **Q: Why not just use a static linter (Semgrep/Bandit) or an ordinary RAG pipeline?**  
   **A:** Naive static rules produced 8 false positives on our 32-scenario suite because they flag protected lookalikes (`get_auth_context`, `yaml.safe_load`). Ordinary RAG retrieves stale or unverified chunks without distinguishing *superseded/failed* fixes or abstaining on cold start. DEVTRACE combines contextual static checks with Hindsight's verified-only memory, failed-fix warnings, and explicit abstention.
2. **Q: Does Hindsight retrain or fine-tune the LLM?**  
   **A:** No. The underlying Groq model (`openai/gpt-oss-120b`) weights are unchanged. Improvement comes strictly from retaining verified incidents and recalling/reflecting on them at inference time.
3. **Q: Are your 100% benchmark numbers generalised across all real-world codebases?**  
   **A:** No—they are measured on our curated 8-scenario live Hindsight suite (`1,160.3 ms` mean `arecall` latency) and 32-scenario local suite. On unseen codebases with novel vulnerability classes outside our static/memory patterns, accuracy will depend on accumulated verified incidents and LLM reasoning.
4. **Q: Is the authentication system production-ready?**  
   **A:** It is an MVP HMAC-SHA256 session & RBAC layer (`401`/`403` enforced on cross-org spoofing and `viewer` approvals) suitable for a hackathon prototype; production deployment would integrate enterprise SSO/OIDC and a managed secret store.
5. **Q: How do you prevent memory poisoning from malicious PRs or GitHub issues?**  
   **A:** Imported diffs and GitHub issues are sanitized (`sanitize_untrusted_text`), secrets are redacted, and unconfirmed issues are stored as `requires_investigation`—excluded from `aretain` until an `engineering_lead` marks them `confirmed` or `resolved`.
