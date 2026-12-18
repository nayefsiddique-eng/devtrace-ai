# Benchmark Results — DEVTRACE AI

## 1. Focused 8-Scenario Live Hindsight Cloud Benchmark (`HINDSIGHT_STRICT_LIVE=true`)

Executed live against **Vectorize Hindsight Cloud** (`https://api.hindsight.vectorize.io`, bank `devtrace-org-live-bench8`) with zero fallback, measuring real end-to-end `arecall` API latency. Raw results are preserved in [`benchmarks/results/live_hindsight_benchmark.json`](../benchmarks/results/live_hindsight_benchmark.json).

| Configuration | Accuracy | False Positives | Mean End-to-End Latency |
| :--- | :---: | :---: | :---: |
| **Stateless Baseline** (`analyze_code_safely` only) | 62.50% (5/8) | 0 | 0.06 ms |
| **Live Hindsight Cloud** (`arecall` + `analyze_code_safely`) | **100.00% (8/8)** | **0** | **1,160.3 ms** |

**Where Live Hindsight Outperformed Stateless:**
- `ENG-17-COLD-START-CACHE`: Correctly abstained (`ABSTAIN`) when zero relevant memories matched.
- `ENG-23-OBSOLETE-FIX-MD5`: Recalled superseded MD5 decision and flagged `regression_flagged`.
- `ENG-24-OBSOLETE-REGEX-FIX`: Recalled failed regex-only X-Org-Id fix and flagged `regression_flagged`.

---

## 2. Extended 32-Scenario Local Benchmark (Separately Labelled)

Measured locally across **32 cross-framework scenarios** (`128` evaluations) in [`benchmarks/scenarios/engineering_scenarios.json`](../benchmarks/scenarios/engineering_scenarios.json) using local deterministic + `Verified DB Fallback` memory modeling (raw JSON in [`benchmarks/results/latest_benchmark_report.json`](../benchmarks/results/latest_benchmark_report.json)):

| Configuration | Accuracy | False Positives | Mean Local Latency (ms) |
| :--- | :---: | :---: | :---: |
| **1. Static Rules Only (Naive)** | 50.00% (16/32) | 8 | 0.0285 |
| **2. Stateless Review (No Memory)** | 75.00% (24/32) | 0 | 0.2083 |
| **3. Conventional RAG (Competitive)** | 75.00% (24/32) | 0 | 0.0378 |
| **4. Hindsight Memory Model (Local)** | **100.00% (32/32)** | **0** | 0.0458 |
