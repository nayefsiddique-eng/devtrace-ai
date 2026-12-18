# Benchmark Results — DEVTRACE AI (32 Scenarios × 4 Configurations)

Measured across **32 independently defined cross-framework engineering scenarios** in [`benchmarks/scenarios/engineering_scenarios.json`](../benchmarks/scenarios/engineering_scenarios.json) (`128` evaluations), with raw output in [`benchmarks/results/latest_benchmark_report.json`](../benchmarks/results/latest_benchmark_report.json).

> **Honest Attribution & Qualification:**
> - All 3 memory-aware or context-aware baselines (`stateless_llm`, `conventional_rag`, `hindsight_memory`) use the **exact same** `analyze_code_safely` static/contextual analyzer.
> - `conventional_rag` is **not** artificially weakened: it scores **75.0%** (tying `stateless_llm`) and produces **0 false positives** on protected code.
> - The **+25.0%** delta for `hindsight_memory` (**100.0%** vs. **75.0%**) comes strictly from **memory-driven capabilities**: obsolete/superseded fix awareness (`ENG-23`, `ENG-24`) and explicit cold-start abstention (`ENG-17..22`).
> - These local benchmark runs evaluate the deterministic analyzer + Hindsight-modeled memory logic (`Verified DB Fallback` mode) without a live Hindsight server. They do **not** claim live Hindsight Cloud latency or LLM reflection accuracy.

## Summary Metrics

| Configuration | Correct / Total | Accuracy | False Positives | Mean Latency (ms) |
| :--- | :---: | :---: | :---: | :---: |
| **1. Static Rules Only (Naive)** | 16 / 32 | 50.00% | 8 | 0.0285 |
| **2. Stateless Review (No Memory)** | 24 / 32 | 75.00% | 0 | 0.2083 |
| **3. Conventional RAG (Competitive)** | 24 / 32 | 75.00% | 0 | 0.0378 |
| **4. Hindsight Memory Model (Local)** | **32 / 32** | **100.00%** | **0** | 0.0458 |
