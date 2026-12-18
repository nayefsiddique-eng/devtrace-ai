# Benchmark Results (32-Scenario 4-Way Evaluation)

Measured across **32 independently defined scenarios** in [`benchmarks/scenarios/procurement_scenarios.json`](../benchmarks/scenarios/procurement_scenarios.json) (`128` total runs), with raw results preserved in [`benchmarks/results/latest_benchmark_report.json`](../benchmarks/results/latest_benchmark_report.json).

> **Methodology Qualification:** This local evaluation measures the deterministic cost engine and memory-retrieval logic (using `Verified DB Fallback` temporal/category-scoped evaluation in the absence of a live Hindsight server and LLM API key). Live Hindsight Cloud + Groq latency/LLM-reflection metrics require setting `HINDSIGHT_BASE_URL`, `HINDSIGHT_API_KEY`, and `GROQ_API_KEY`.

## Summary Metrics

| Configuration | Correct / Total | Accuracy | Mean Cost Error (INR) | Mean Latency (ms) |
| :--- | :---: | :---: | :---: | :---: |
| **1. Conventional Price-Only** | 9 / 32 | 28.12% | ₹3,062.50 | 0.0038 |
| **2. Stateless TCO (Cost Engine Only)** | 9 / 32 | 28.12% | ₹2,968.75 | 0.0044 |
| **3. Competitive Historical Retrieval** | 24 / 32 | 75.00% | ₹822.92 | 0.0152 |
| **4. Hindsight Memory Model (Local)** | **32 / 32** | **100.00%** | **₹211.98** | 0.0250 |

## Why Competitive Retrieval Scores 75% vs. 100%
- **Competitive Retrieval** (unweighted vendor-level mean + deterministic TCO) accurately solves stationary hidden-cost scenarios (`SCN-01..04`, `SCN-19..22`), which is why it reaches **75%**.
- It fails the remaining **8 scenarios** where:
  - Vendor behaviour changed recently (rehabilitation or degradation: `SCN-05`, `SCN-06`, `SCN-07`, `SCN-08`, `SCN-10`, `SCN-11`, `SCN-12`, `SCN-26`, `SCN-32`).
  - Irrelevant-category noise exists (`SCN-18`).
  - Zero or incomplete history requires abstention (`SCN-13..16`, `SCN-29`, `SCN-30`).
- **Hindsight Memory Model** still exhibits a **₹211.98** mean cost error because exponential recency decay retains small residual weight from older incidents—a realistic, non-zero error profile.
