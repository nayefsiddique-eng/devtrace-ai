# Vectorize Hindsight Integration

NEGOTIA AI uses `hindsight-client>=1.3.2` as its persistent memory layer in `backend/app/memory/hindsight_service.py`.

## Memory Lifecycle

1. **Bank Isolation (`acreate_bank`)**: Each organisation receives an isolated bank (`negotia-{org_id}`) with a procurement-specific mission.
2. **Retain (`aretain`)**: Verified purchasing outcomes (`POST /api/outcomes`) retain structured summaries, ISO timestamps, vendor tags (`vendor:{id}`), category tags, and provenance metadata (`outcome_id`, `verified_by`).
3. **Recall (`arecall`)**: When evaluating a procurement request (`GET /api/requests/{id}/evaluate`), NEGOTIA AI queries the org's bank using Hindsight's TEMPR retrieval (`include_entities=True`, `include_source_facts=True`).
4. **Reflect (`areflect`)**: Synthesizes recalled facts to detect contradictions—such as older quality rejections contradicted by recent clean deliveries—enabling **Adaptive Vendor Rehabilitation**.
5. **Graceful Fallback**: If a Hindsight server is unreachable locally, `HindsightService` transparently switches to `hindsight_fallback_db` mode using verified SQLite records and reports `hindsight_connected=false` in the Memory Transparency Panel.
