# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Security Architecture

NEGOTIA AI enforces defense-in-depth across the procurement pipeline:

1. **Organisation Isolation**: Every database query and Hindsight memory bank (`{prefix}-{org_id}`) is strictly scoped by `X-Org-Id` / organisation context to prevent cross-organisation leakage.
2. **Prompt Injection Defense**: Vendor quotations (PDF/CSV/text) and retrieved memory snippets are treated as untrusted data. All document inputs are sanitized, stripped of instruction-like payloads, and wrapped in explicit data delimiters before LLM reasoning.
3. **Deterministic Financial Engine**: All TCO calculations, variance checks, and supplier rankings are computed deterministically in Python—never delegated to an LLM.
4. **Human-in-the-Loop**: External negotiation emails and binding procurement awards require explicit human approval before execution.
5. **Credential Hygiene**: Hindsight and LLM API keys remain strictly server-side and are never exposed to the frontend bundle or API responses.

## Reporting a Vulnerability

Please report security vulnerabilities responsibly by opening a private security advisory on GitHub or contacting the repository maintainers directly. Do not disclose unpatched vulnerabilities publicly.
