# DEVTRACE AI — 90-Second Live Demonstration Script

1. **0:00–0:20 · Connect & Import Repository**
   - Open **Repositories** and import `pallets/flask` (or inspect `acme-core-api` & `acme-billing-service`).
   - Show that unconfirmed GitHub issues are quarantined as `requires_investigation` and never pollute authoritative memory.

2. **0:20–0:50 · Historical Incident Recall vs. Lookalike Clearance**
   - Open **Change Review** and select **PR #204** (`billing/api/export_routes.py` trusting `X-Org-Id` without `AuthContext`).
   - Point out that DEVTRACE AI flags `regression_flagged`, recalls the historical cross-org IDOR incident, warns away from the previously failed regex-only fix, and recommends `test_cross_org_header_spoofing_blocked_403`.
   - Switch to **PR #205** (`core/api/audit_export.py` using `Depends(get_auth_context)` and `auth.org_id`). Show DEVTRACE clears it as `properly_protected` with **0 false positives**.

3. **0:50–1:15 · Verified Feedback & Cross-Session Learning**
   - Open **Incident History**, record a verified remediation (`resolved`), and show the updated repository stability score and retained memory ID.
   - Switch the Engineer persona in the header (`Maya — New Hire`) to demonstrate cross-session institutional memory.

4. **1:15–1:30 · Fair 4-Way Benchmark**
   - Open **Benchmark Lab** showing 32 cross-framework scenarios across Static Rules (`50%`, 8 FPs), Stateless Review (`75%`), Competitive RAG (`75%`), and Hindsight Memory Model (`100%` local evaluation, with explicit cold-start abstention and obsolete-fix awareness).
