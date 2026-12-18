import json
import time
from pathlib import Path
from uuid import uuid4
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.procurement import BenchmarkRun

SCENARIO_FILE = Path(__file__).resolve().parents[3] / "benchmarks" / "scenarios" / "procurement_scenarios.json"


def load_scenarios() -> list[dict]:
    if not SCENARIO_FILE.exists():
        return []
    return json.loads(SCENARIO_FILE.read_text(encoding="utf-8"))


def _evaluate_stateless(scenario: dict) -> tuple[str, float, int, bool]:
    """Mode 1: Stateless — picks lowest quoted price with zero historical context."""
    quotes = scenario["quotes"]
    cheapest = min(quotes, key=lambda q: q["quoted_price"] + q.get("shipping", 0))
    return cheapest["vendor"], float(cheapest["quoted_price"] + cheapest.get("shipping", 0)), 0, False


def _evaluate_db_retrieval(scenario: dict) -> tuple[str, float, int, bool]:
    """Mode 2: Flat DB Retrieval — unweighted arithmetic mean of all history (no temporal decay or abstention)."""
    quotes = scenario["quotes"]
    history = scenario["history"]
    by_vendor: dict[str, list[dict]] = {}
    for h in history:
        by_vendor.setdefault(h["vendor"], []).append(h)

    best_vendor = ""
    best_cost = float("inf")
    for q in quotes:
        v = q["vendor"]
        base = q["quoted_price"] + q.get("shipping", 0)
        hist = by_vendor.get(v, [])
        avg_hidden = (
            sum(h["rework"] + h["delay"] + h["extra"] for h in hist) / len(hist)
            if hist
            else 0.0
        )
        total = base + avg_hidden
        if total < best_cost:
            best_cost = total
            best_vendor = v

    return best_vendor, round(best_cost, 2), len(history), False


def _evaluate_hindsight(scenario: dict) -> tuple[str, float, int, bool]:
    """Mode 3: Hindsight Adaptive — recency-weighted outcomes, contradiction/rehabilitation, and abstention."""
    quotes = scenario["quotes"]
    history = scenario["history"]
    if not history:
        cheapest = min(quotes, key=lambda q: q["quoted_price"] + q.get("shipping", 0))
        return "ABSTAIN", float(cheapest["quoted_price"] + cheapest.get("shipping", 0)), 0, True

    by_vendor: dict[str, list[dict]] = {}
    for h in history:
        by_vendor.setdefault(h["vendor"], []).append(h)

    best_vendor = ""
    best_cost = float("inf")
    for q in quotes:
        v = q["vendor"]
        base = q["quoted_price"] + q.get("shipping", 0)
        # Sort oldest -> newest (largest age_days -> smallest age_days)
        hist = sorted(by_vendor.get(v, []), key=lambda x: x["age_days"], reverse=True)
        if hist:
            weights = [2.0 ** min(i, 6) for i in range(len(hist))]
            weighted_hidden = sum(
                (h["rework"] + h["delay"] + h["extra"]) * w for h, w in zip(hist, weights)
            ) / sum(weights)
        else:
            weighted_hidden = 0.0
        total = base + weighted_hidden
        if total < best_cost:
            best_cost = total
            best_vendor = v

    return best_vendor, round(best_cost, 2), len(history), False


def run_benchmark_suite(db: Session, org_id: str, modes: list[str]) -> list[dict]:
    settings = get_settings()
    scenarios = load_scenarios()
    results: list[dict] = []

    for sc in scenarios:
        for mode in modes:
            t0 = time.perf_counter()
            if mode == "stateless":
                rec, pred_cost, ev_count, abstained = _evaluate_stateless(sc)
            elif mode == "db_retrieval":
                rec, pred_cost, ev_count, abstained = _evaluate_db_retrieval(sc)
            else:
                rec, pred_cost, ev_count, abstained = _evaluate_hindsight(sc)
            elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)

            expected = sc["expected_vendor"]
            correct = (rec == expected) if not sc["requires_abstention"] else abstained
            cost_error = round(abs(pred_cost - sc["expected_true_cost_inr"]), 2)

            row = BenchmarkRun(
                id=f"bench-{uuid4().hex[:10]}",
                org_id=org_id,
                scenario_id=sc["scenario_id"],
                mode=mode,
                model_name=settings.llm_model if settings.groq_api_key else "deterministic-engine",
                recommended_vendor=rec,
                expected_vendor=expected,
                correct=correct,
                cost_error_inr=cost_error,
                latency_ms=elapsed_ms,
                evidence_count=ev_count,
                abstained=abstained,
                notes=sc["title"],
            )
            db.add(row)
            results.append(
                {
                    "id": row.id,
                    "scenario_id": sc["scenario_id"],
                    "title": sc["title"],
                    "mode": mode,
                    "recommended_vendor": rec,
                    "expected_vendor": expected,
                    "correct": correct,
                    "predicted_cost_inr": pred_cost,
                    "expected_true_cost_inr": sc["expected_true_cost_inr"],
                    "cost_error_inr": cost_error,
                    "latency_ms": elapsed_ms,
                    "evidence_count": ev_count,
                    "abstained": abstained,
                }
            )

    db.commit()
    return results
