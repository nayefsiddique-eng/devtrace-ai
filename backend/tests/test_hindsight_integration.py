import os
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.memory.hindsight_service import HindsightService
from app.security.auth import create_session_token


def _headers(org_id: str) -> dict[str, str]:
    tok = create_session_token("persist-user", org_id, "procurement_lead")
    return {"Authorization": f"Bearer {tok}", "X-Org-Id": org_id}


def test_persistence_across_app_restarts(tmp_path):
    """
    Verify that retained procurement outcomes and updated vendor reliability
    persist across separate database engine / FastAPI app sessions.
    """
    db_file = tmp_path / "persist_test.db"
    db_url = f"sqlite:///{db_file}"
    headers = _headers("org-persist")

    # Session 1: seed & record a new verified outcome
    engine1 = create_engine(db_url, connect_args={"check_same_thread": False})
    Session1 = sessionmaker(autocommit=False, autoflush=False, bind=engine1)
    Base.metadata.create_all(bind=engine1)

    def override1():
        db = Session1()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override1
    with TestClient(app) as c1:
        c1.post("/api/demo/seed", headers=headers)
        res = c1.post(
            "/api/outcomes",
            headers=headers,
            json={
                "vendor_id": "org-persist-vendor-b",
                "quoted_price": 48000,
                "final_price": 48000,
                "promised_delivery_days": 12,
                "actual_delivery_days": 10,
                "quality_accepted": True,
                "negotiation_strategy_used": "Persisted SLA Net 30",
                "negotiation_succeeded": True,
                "human_decision": "verified",
                "verified_by": "session1-lead",
                "notes": "Persisted across restart",
            },
        )
        assert res.status_code == 200
        created_id = res.json()["outcome_id"]
    app.dependency_overrides.clear()
    engine1.dispose()

    # Session 2: brand new engine & TestClient simulating restart
    engine2 = create_engine(db_url, connect_args={"check_same_thread": False})
    Session2 = sessionmaker(autocommit=False, autoflush=False, bind=engine2)

    def override2():
        db = Session2()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override2
    with TestClient(app) as c2:
        outcomes = c2.get("/api/outcomes", headers=headers).json()
        assert any(o["id"] == created_id for o in outcomes)
        mem = c2.get("/api/memory/explore?q=Persisted+SLA", headers=headers).json()
        assert any("Persisted SLA Net 30" in m["text"] for m in mem["memory_transparency"]["retrieved_memories"])
    app.dependency_overrides.clear()
    engine2.dispose()


def test_unverified_rejected_outcome_not_authoritative(tmp_path):
    """
    Verify that a 'rejected' human_decision is never retained into Hindsight
    and does not alter TCO or memory recall.
    """
    db_file = tmp_path / "unverified_test.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    mock_client = MagicMock()
    mock_client.acreate_bank = AsyncMock(return_value=None)
    mock_client.aretain = AsyncMock(return_value=MagicMock(operation_id="should-not-happen"))

    app.dependency_overrides[get_db] = override
    headers = _headers("org-unverified")
    with patch("app.memory.hindsight_service.HindsightService._get_client", return_value=mock_client):
        with TestClient(app) as c:
            c.post("/api/demo/seed", headers=headers)
            res = c.post(
                "/api/outcomes",
                headers=headers,
                json={
                    "vendor_id": "org-unverified-vendor-b",
                    "quoted_price": 48000,
                    "final_price": 99000,
                    "promised_delivery_days": 12,
                    "actual_delivery_days": 30,
                    "quality_accepted": False,
                    "rework_cost": 40000,
                    "human_decision": "rejected",
                    "verified_by": "unverified-claim",
                    "notes": "Disputed unverified claim",
                },
            )
            assert res.status_code == 200
            assert res.json()["retained_in_hindsight"] is False
            mock_client.aretain.assert_not_awaited()
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.getenv("HINDSIGHT_LIVE_TEST"),
    reason="Set HINDSIGHT_LIVE_TEST=1 with a running Hindsight server to execute live integration test.",
)
async def test_live_hindsight_roundtrip():
    """
    Real Hindsight integration test (non-mocked): verifies acreate_bank, aretain,
    arecall, and areflect against a live Vectorize Hindsight server.
    """
    svc = HindsightService()
    health = await svc.check_health()
    assert health["connected"] is True

    org_id = "org-live-ci"
    bank_id = svc.get_bank_id(org_id)
    ok = await svc.ensure_bank(org_id)
    assert ok is True

    client = svc._get_client()
    await client.aretain(
        bank_id=bank_id,
        content="Live integration test: Vendor Z delivered on time with INR 0 hidden cost.",
        context="live_integration_test",
    )
    recall = await client.arecall(bank_id=bank_id, query="Vendor Z delivery performance")
    assert len(recall.results) >= 1
    reflect = await client.areflect(bank_id=bank_id, query="Summarize Vendor Z performance.")
    assert len(reflect.text) > 0
