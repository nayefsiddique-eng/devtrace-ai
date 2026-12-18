# Competitive Differentiation Analysis

## Why NEGOTIA AI vs. an Existing Procurement Dashboard + LLM?

A conventional procurement dashboard connected to an LLM (or RAG over PDFs) **cannot** reliably solve three structural problems:
1. **Arithmetic & Financial Hallucination**: Asking an LLM to sum rework, delay, and warranty exposure across 10 invoices produces non-deterministic numbers. NEGOTIA AI isolates all financial math in a **deterministic Python TCO engine**.
2. **Static / Stale Assessments**: Conventional dashboards average all historical scores equally or rely on manual vendor tiers, permanently penalizing rehabilitated suppliers. NEGOTIA AI combines **Hindsight `arecall`/`areflect`** with **recency-weighted TCO** so consecutive clean deliveries actively rehabilitate a vendor.
3. **Unverified Feedback Loops**: Standard RAG ingests unverified chats and PDFs into a flat vector store, letting noisy claims override ground truth. NEGOTIA AI enforces a **verified-only retention gate** (`verified`, `approved`, `modified`) and abstains explicitly when an org bank has zero history.

---

## Competitor Differentiation Matrix

| Capability | Coupa / Zip (S2P & Intake) | Pactum AI (Tail-Spend Bot) | Generic RAG + LLM Dashboard | **NEGOTIA AI (Hindsight-Powered)** |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Focus** | PO/invoice workflow & approvals | Autonomous single-deal micro-negotiation | Document Q&A over static PDFs | **Outcome-aware TCO & adaptive supplier memory** |
| **Institutional Memory** | Transactional ERP tables | Short-horizon deal thread variables | Flat vector chunks (no temporal decay) | **Org-isolated Hindsight banks (`aretain`/`arecall`/`areflect`)** |
| **Hidden Cost TCO Math** | Manual/BI reports | Pre-loaded static bounds | LLM-estimated (error-prone) | **Deterministic Python TCO + recency weighting** |
| **Vendor Rehabilitation** | Manual tier updates | Not modeled | Conflicting chunks retrieved equally | **Contradiction detection + automatic rehabilitation** |
| **Commitment Reconciliation** | Manual contract tracking | Deal-level term capture | None | **Auto-reconciles open commitments from verified outcomes** |
| **Cold-Start Abstention** | N/A | Requires pre-set rules | Often hallucinates or guesses | **Explicit abstention (`insufficient_evidence`)** |
| **Human Approval Guardrails** | Role-based routing | Autonomous within bounds | None | **Surfaces TCO-override & SLA-violation warnings at approval** |
