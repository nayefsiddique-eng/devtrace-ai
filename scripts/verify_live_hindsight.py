"""
Reproducible script to verify live Vectorize Hindsight connectivity (acreate_bank,
aretain, arecall, areflect) and record sanitized API traces.
Usage:
  HINDSIGHT_BASE_URL=http://localhost:8888 HINDSIGHT_API_KEY=... python scripts/verify_live_hindsight.py
"""
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.memory.hindsight_service import HindsightService


async def main() -> int:
    svc = HindsightService()
    health = await svc.check_health()
    if not health["connected"]:
        print(json.dumps({"status": "unavailable", "health": health}, indent=2))
        return 1

    org_id = os.getenv("VERIFY_ORG_ID", "org-live-verify")
    bank_id = svc.get_bank_id(org_id)
    await svc.ensure_bank(org_id)
    client = svc._get_client()

    retain_res = await client.aretain(
        bank_id=bank_id,
        content="Verified Engineering Incident: acme-core-api fixed cross-org IDOR by binding org_id to AuthContext.",
        context="live_verification_script",
        tags=[f"repo:{org_id}-repo-core-api", "status:resolved"],
    )
    recall_res = await client.arecall(bank_id=bank_id, query="IDOR AuthContext fix", budget="mid")
    reflect_res = await client.areflect(bank_id=bank_id, query="Summarize IDOR remediation.", budget="low")

    trace = {
        "status": "connected",
        "bank_id": bank_id,
        "retain_operation_id": str(getattr(retain_res, "operation_id", "ok")),
        "recall_count": len(recall_res.results),
        "reflect_preview": reflect_res.text[:250],
    }
    print(json.dumps(trace, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
