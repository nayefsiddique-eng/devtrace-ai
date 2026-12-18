# Changelog

All notable changes to **DEVTRACE AI** are documented in this file.

## [1.0.0-hackathon] - 2026-12-18

### Added
- FastAPI backend with SQLite/PostgreSQL SQLAlchemy models (`Repository`, `ChangeReview`, `EngineeringIncident`, `ArchitecturalDecision`, `BenchmarkRun`, `AuditLog`).
- Cross-framework static/contextual regression analyzer (`analyze_code_safely`) supporting FastAPI, Express, Django, and Go patterns while clearing properly protected lookalikes.
- Vectorize Hindsight integration (`hindsight-client>=1.3.3`) with `HINDSIGHT_STRICT_LIVE` mode, org-isolated banks (`devtrace-{org_id}`), verified-only retention (`confirmed`/`resolved`), and explicit cold-start abstention.
- Authorized GitHub repository, commit, and issue import (`POST /api/repositories/import-github`).
- React 19 + TypeScript + Vite + Tailwind CSS v4 + Recharts frontend with 9 workspace views and responsive mobile drawer.
- Focused 8-scenario live Hindsight Cloud benchmark (`live_hindsight_benchmark.json`) and 32-scenario local evaluation suite (`engineering_scenarios.json`).
