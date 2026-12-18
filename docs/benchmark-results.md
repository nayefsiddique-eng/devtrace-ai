# Benchmark Results

Measured across the 4 reproducible scenarios in `benchmarks/scenarios/procurement_scenarios.json`:

| Scenario | Stateless (Price-Only) | DB Retrieval (Flat Mean) | Hindsight Adaptive |
| :--- | :--- | :--- | :--- |
| `SCN-01-HIDDEN-COST` | Supplier A (Incorrect) | Supplier B (Correct) | **Supplier B (Correct)** |
| `SCN-02-REHABILITATION` | Supplier A (Coincidental) | Supplier B (Incorrect — anchored on old failures) | **Supplier A (Correct — recency-weighted)** |
| `SCN-03-COLD-START-ABSTAIN` | NewVendor X (Incorrect — no abstention) | NewVendor X (Incorrect — no abstention) | **ABSTAIN (Correct)** |
| `SCN-04-FREIGHT-SURCHARGE` | Vendor L (Incorrect) | Vendor M (Correct) | **Vendor M (Correct)** |

*Run fresh benchmarks anytime via `POST /api/benchmarks/run` or the **Benchmark Lab** UI.*
