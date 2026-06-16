# coding-workshop

ACME Inc. employee **performance & development** platform — workshop build.

## Architecture
```
React (unifit)  ──/api proxy──▶  FastAPI (backend)  ──SQLAlchemy──▶  PostgreSQL (docker)
```

| Layer | Tech | Location |
|-------|------|----------|
| Frontend | React 19 | [`unifit/`](unifit/) |
| Backend | Python / FastAPI | [`backend/`](backend/) |
| Database | PostgreSQL 16 | [`docker-compose.yml`](docker-compose.yml) |

## Quick start
```bash
# 1. database
docker compose up -d

# 2. backend
cd backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload --port 8000

# 3. frontend (new terminal)
cd unifit
npm install
npm start
```

Then open http://localhost:3000 — the app lists seeded employees from Postgres.

See [`backend/README.md`](backend/README.md) for full API details.
