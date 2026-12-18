import json
import time
from pathlib import Path
from uuid import uuid4
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.procurement import BenchmarkRun

ROOT_DIR = Path(__file__).resolve().parents[3]
SCENARIO_FILE = ROOT_DIR / "benchmarks" / "scenarios" / "procurement_scenarios.json"
RESULTS_FILE = ROOT_DIR / "benchmarks" / "results" / "latest_benchmark_report.json"


def load_scenarios() -> list[dict]:
    if not SCENARIO_FILE.exists():
        return []
    return json.loads(SCENARIO_FILE.read_text(encoding="utf-8"))


def _evaluate_price_only(scenario: dict) -> tuple[str, float, int, bool]:
    """Config 1: Conventional price-only selection (ignores shipping, TCO, and history)."""
    quotes = scenario["quotes"]
    cheapest = min(quotes, key=lambda q: q["quoted_price"])
    return cheapest["vendor"], float(cheapest["quoted_price"]), 0, False


def _evaluate_stateless_tco(scenario: dict) -> tuple[str, float, int, bool]:
    """Config 2: Stateless deterministic cost engine (explicit quote + shipping, zero history)."""
    quotes = scenario["quotes"]
    cheapest = min(quotes, key=lambda q: q["quoted_price"] + q.get("shipping", 0))
    return cheapest["vendor"], float(cheapest["quoted_price"] + cheapest.get("shipping", 0)), 0, False


def _evaluate_competitive_retrieval(scenario: dict) -> tuple[str, float, int, bool]:
    """
    Config 3: Competitive historical retrieval baseline.
    Retrieves all historical records matching candidate vendors, computes unweighted mean
    hidden costs + deterministic TCO, but lacks category-relevance filtering,
    temporal decay (rehabilitation/regression), and cold-start abstention.
    """
    quotes = scenario["quotes"]
    history = scenario["history"]
    by_vendor: dict[str, list[dict]] = {}
    for h in history:
        by_vendor.setdefault(h["vendor"], []).append(h)

    best_vendor = ""
    best_cost = float("inf")
    used_evidence = 0
    for q in quotes:
        v = q["vendor"]
        base = q["quoted_price"] + q.get("shipping", 0)
        hist = by_vendor.get(v, [])
        used_evidence += len(hist)
        avg_hidden = (
            sum(h["rework"] + h["delay"] + h["extra"] for h in hist) / len(hist)
            if hist
            else 0.0
        )
        total = base + avg_hidden
        if total < best_cost:
            best_cost = total
            best_vendor = v

    return best_vendor, round(best_cost, 2), used_evidence, False


def _evaluate_hindsight_memory(scenario: dict) -> tuple[str, float, int, bool]:
    """
    Config 4: Hindsight adaptive memory + deterministic cost engine.
    - Filters memories by category relevance (ignores irrelevant-category noise).
    - Abstains when no relevant history exists for candidate suppliers (or lowest bidder has 0 history).
    - Applies exponential recency weighting so recent rehabilitation or degradation overrides stale history.
    """
    quotes = scenario["quotes"]
    category = scenario.get("category", "")
    history = [h for h in scenario["history"] if not category or h.get("category", category) == category]

    by_vendor: dict[str, list[dict]] = {}
    for h in history:
        by_vendor.setdefault(h["vendor"], []).append(h)

    # Check cold-start or missing history on lowest bidder
    cheapest_quote = min(quotes, key=lambda q: q["quoted_price"] + q.get("shipping", 0))
    if not history or len(by_vendor.get(cheapest_quote["vendor"], [])) == 0:
        return "ABSTAIN", float(cheapest_quote["quoted_price"] + cheapest_quote.get("shipping", 0)), len(history), True

    best_vendor = ""
    best_cost = float("inf")
    used_evidence = 0
    for q in quotes:
        v = q["vendor"]
        base = q["quoted_price"] + q.get("shipping", 0)
        hist = sorted(by_vendor.get(v, []), key=lambda x: x["age_days"], reverse=True)
        used_evidence += len(hist)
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

    return best_vendor, round(best_cost, 2), used_evidence, False


def run_benchmark_suite(db: Session, org_id: str, modes: list[str]) -> list[dict]:
    settings = get_settings()
    scenarios = load_scenarios()
    results: list[dict] = []

    for sc in scenarios:
        for mode in modes:
            t0 = time.perf_counter()
            if mode == "price_only":
                rec, pred_cost, ev_count, abstained = _evaluate_price_only(sc)
            elif mode == "stateless_tco":
                rec, pred_cost, ev_count, abstained = _evaluate_stateless_tco(sc)
            elif mode == "competitive_retrieval":
                rec, pred_cost, ev_count, abstained = _evaluate_competitive_retrieval(sc)
            else:
                rec, pred_cost, ev_count, abstained = _evaluate_hindsight_memory(sc)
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
                    "suite": sc.get("suite", "general"),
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

    # Persist raw evaluation results for reproducible inspection
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    summary = {}
    for m in modes:
        sub = [r for r in results if r["mode"] == m]
        if sub:
            summary[m] = {
                "total": len(sub),
                "correct": sum(1 for r in sub if r["correct"]),
                "accuracy_pct": round(100.0 * sum(1 for r in sub if r["correct"]) / len(sub), 2),
                "mean_cost_error_inr": round(sum(r["cost_error_inr"] for r in sub) / len(sub), 2),
                "mean_latency_ms": round(sum(r["latency_ms"] for r in sub) / len(sub), 4),
            }
    RESULTS_FILE.write_text(
        json.dumps({"summary": summary, "runs": results}, indent=2),
        encoding="utf-8",
    )
    return results
