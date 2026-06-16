# ACME Performance & Development — Backend

Python **FastAPI** API backed by **PostgreSQL**, serving the `unifit` React frontend.

## Stack
- FastAPI + Uvicorn
- SQLAlchemy 2.x ORM (psycopg 3 driver)
- PostgreSQL 16 (via Docker Compose)

## Prerequisites
- Python 3.11+
- Docker Desktop (for PostgreSQL)

## 1. Start PostgreSQL
From the **repository root** (where `docker-compose.yml` lives):

```bash
docker compose up -d
```

This starts Postgres on host port **5433** (mapped to avoid clashing with any
Postgres already on 5432). Credentials come from the root `.env` file.

## 2. Set up the Python environment
From the `backend/` folder:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (PowerShell/CMD)
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
cp .env.example .env            # adjust if needed
```

## 3. Seed sample data (optional)
```bash
python seed.py
```

## 4. Run the API
```bash
uvicorn app.main:app --reload --port 8000
```

- Health check: http://localhost:8000/api/health
- Interactive docs (Swagger): http://localhost:8000/docs

## Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Liveness + DB connectivity |
| GET | `/api/employees?q=&department_id=` | List / search employees |
| POST | `/api/employees` | Create an employee |
| GET | `/api/employees/{id}` | Get one employee |
| PATCH | `/api/employees/{id}` | Update an employee |
| DELETE | `/api/employees/{id}` | Delete an employee |
| GET | `/api/employees/{id}/reviews` | List an employee's reviews |
| POST | `/api/employees/{id}/reviews` | Add a performance review |
| GET | `/api/analytics/skill-gaps` | Employees below required competency level |

## Data model
`departments`, `employees` (self-referential manager link), `performance_reviews`,
`competencies`, `employee_competencies` (current vs. required level → skill gaps),
`training_records`.

> Tables are auto-created on startup via `Base.metadata.create_all`. For
> production-grade schema changes, introduce Alembic migrations.

## Connecting from React (`unifit`)
The frontend's `package.json` sets `"proxy": "http://localhost:8000"`, so the
React dev server forwards `/api/*` calls to this backend. Run both:

```bash
# terminal 1 — backend
cd backend && uvicorn app.main:app --reload --port 8000

# terminal 2 — frontend
cd unifit && npm start
```
