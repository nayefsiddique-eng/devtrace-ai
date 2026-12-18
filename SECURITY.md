# Security Policy — DEVTRACE AI

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Security Architecture & Known MVP Boundaries

DEVTRACE AI enforces defense-in-depth across its engineering memory and code review pipeline:

1. **Organisation Isolation & RBAC**: Database queries and Hindsight memory banks (`devtrace-{org_id}`) are scoped by HMAC-SHA256 signed session tokens (`POST /api/auth/session`) binding `user_id`, `org_id`, and `role` (`engineering_lead` vs. `viewer`). Cross-organisation `X-Org-Id` spoofing and `viewer` approval attempts return `403 Forbidden`. *(Note: This is an MVP session layer for hackathon prototyping, not an enterprise SSO/OIDC deployment.)*
2. **No Arbitrary Code Execution**: Imported diffs, uploaded files, and GitHub issue payloads are never executed; static/contextual analysis runs via non-executing pattern inspection in `backend/app/services/regression_engine.py`.
3. **Prompt Injection & Secret Redaction**: Untrusted diffs, comments, and retrieved memories are sanitized and stripped of secrets (`gsk_`, `hsk_`, `ghp_`, `github_pat_`, private keys) in `backend/app/security/sanitizer.py`.
4. **Human-in-the-Loop**: Pull request merge approvals and verified incident retentions require explicit `engineering_lead` authorization.
5. **Credential Hygiene**: Hindsight, Groq, and GitHub credentials remain strictly server-side and are never exposed to the frontend bundle.

## Reporting a Vulnerability

Please report security vulnerabilities responsibly by opening a private security advisory on GitHub. Do not disclose unpatched vulnerabilities publicly.
