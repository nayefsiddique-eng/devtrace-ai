# Contributing to DEVTRACE AI

Thank you for your interest in contributing to **DEVTRACE AI — Adaptive Engineering Memory & Regression Prevention Agent**.

## Development Setup

1. Clone the repository and copy `.env.example` to `.env`.
2. Backend:
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```
3. Frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Code Quality & Testing

- Run offline unit & regression tests: `cd backend && python -m pytest tests/test_devtrace.py -k "not test_live_hindsight_roundtrip" -v`
- Run frontend build & typecheck: `cd frontend && npm run build`
- Never commit `.env`, API keys, or local `.db` files.
- Keep deterministic static analysis rules covered by unit tests and verified-only retention guards intact.
