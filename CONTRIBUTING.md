# Contributing to NEGOTIA AI

Thank you for your interest in contributing to **NEGOTIA AI — Outcome-Aware Procurement & Negotiation Intelligence Agent**.

## Development Setup

1. Clone the repository and copy `.env.example` to `.env`.
2. Backend:
   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
3. Frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Code Quality & Testing

- Run backend tests: `pytest backend/tests -v`
- Run frontend build & typecheck: `cd frontend && npm run build`
- Never commit `.env`, API keys, or local `.db` files.
- Keep all financial calculations deterministic and covered by unit tests.
