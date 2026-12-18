# Changelog

All notable changes to **NEGOTIA AI** are documented in this file.

## [0.1.0] - 2026-12-18

### Added
- FastAPI backend with SQLite/PostgreSQL SQLAlchemy models and `X-Org-Id` organisation isolation.
- Deterministic True Cost Intelligence Engine with recency-weighted hidden cost calculation and explicit cost assumptions.
- Vectorize Hindsight integration (`hindsight-client>=1.3.2`) supporting `acreate_bank`, `aretain`, `arecall`, and `areflect` with transparent SQLite fallback.
- Prompt-injection sanitization, file type/size validation (`.csv`/`.pdf`), secret redaction, and sliding-window rate limiting.
- React 19 + TypeScript + Vite + Tailwind CSS + Recharts frontend with 9 workspace modules and Interactive Judge Mode.
- Three-way reproducible benchmark suite (`benchmarks/scenarios/procurement_scenarios.json`) and automated `pytest` test suite.
