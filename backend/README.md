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

## Authentication

JWT bearer auth. Log in to get a token, then send it as
`Authorization: Bearer <token>` on protected requests. In Swagger (`/docs`),
click **Authorize** and paste the token.

**Roles:** `employee`, `manager`, `hr` (object-level RBAC).

- `POST /api/auth/register` is public and **always creates an `employee`
  account** — it never grants `manager`/`hr`, regardless of input.
- `POST /api/auth/users` (HR only) provisions accounts with an explicit role.

### Access-control matrix
A user's account is linked to an employee record via `users.employee_id`. A
manager's "team" is every employee whose `manager_id` points at them.

| Role | View | Edit reviews / dev plans / competencies / training | Edit employee profile |
|------|------|------|------|
| **employee** | own profile + own records only | ✗ (read-only) | ✗ |
| **manager** | self + direct reports | ✓ for their team | ✗ |
| **hr** | everyone | ✓ for everyone | ✓ |

Enforcement lives in [`app/access.py`](app/access.py): list endpoints filter to
visible employees, and `get_viewable_employee` / `get_manageable_employee`
dependencies guard every nested resource. Cross-scope access returns **403**.

### Demo accounts (seeded by `seed.py`, password `password123`)
| Email | Role | Notes |
|-------|------|-------|
| `hr@acmecorp.com` | hr | sees the whole organisation |
| `alice.nguyen@acmecorp.com` | manager | manages the Engineering team |
| `bob.carter@acmecorp.com` | employee | reports to Alice |
| `carol.diaz@acmecorp.com` | employee | reports to Alice |
| `erin.park@acmecorp.com` | employee | reports to Alice |
| `sam.lee@acmecorp.com` | employee | reports to Alice |

Logging in as **Alice** shows a team of 4 direct reports; logging in as any
employee shows only that person. **Dan Okafor** (Sales) exists as an employee
record with no login, so only HR sees him in the org-wide view.

## Endpoints
| Method | Path | Auth |
|--------|------|------|
| GET | `/api/health` | public |
| POST | `/api/auth/register` | public (creates `employee`) |
| POST | `/api/auth/login` | public → returns JWT |
| GET | `/api/auth/me` | any logged-in user |
| POST | `/api/auth/users` | **hr** |
| GET | `/api/employees?q=&department_id=` | scoped to viewable employees |
| GET | `/api/employees/{id}` | viewer of that employee |
| POST | `/api/employees` | **hr** |
| PATCH | `/api/employees/{id}` | **hr** |
| DELETE | `/api/employees/{id}` | **hr** |
| GET (list + `/{rid}`) | `/api/employees/{id}/reviews` | viewer of that employee |
| POST/PATCH/DELETE | `/api/employees/{id}/reviews[/{rid}]` | manager-of-team / hr |
| GET (list + `/{tid}`) | `/api/employees/{id}/training` | viewer of that employee |
| POST/PATCH/DELETE | `/api/employees/{id}/training[/{tid}]` | manager-of-team / hr |
| GET (list + `/{cid}`) | `/api/employees/{id}/competencies` | viewer of that employee |
| POST/PATCH/DELETE | `/api/employees/{id}/competencies[/{cid}]` | manager-of-team / hr |
| GET (list + `/{pid}`) | `/api/employees/{id}/development-plans` | viewer of that employee |
| POST/PATCH/DELETE | `/api/employees/{id}/development-plans[/{pid}]` | manager-of-team / hr |
| GET (list + `/{gid}`) | `/api/employees/{id}/career-goals` | viewer of that employee |
| POST/PATCH/DELETE | `/api/employees/{id}/career-goals[/{gid}]` | manager-of-team / hr |
| GET (list + `/{cid}`) | `/api/competencies` | any logged-in user |
| POST/PATCH/DELETE | `/api/competencies[/{cid}]` | **hr** |
| GET | `/api/analytics/skill-gaps` | scoped (self / team / all) |

All per-employee resources (reviews, training, competencies/skills, development
plans, career goals) expose the same full CRUD shape: `GET` list, `GET /{id}`,
`POST`, `PATCH /{id}`, `DELETE /{id}` — reads gated by "can view the employee",
writes gated by "can manage the employee" (manager-of-team or HR).

Passwords are hashed with **bcrypt**; only the hash is stored (`users.password_hash`).
Set a strong `SECRET_KEY` in `.env` for anything beyond local dev.

## Data model
`users` (email, password_hash, role, employee_id), `departments`,
`employees` (self-referential manager link), `performance_reviews`,
`competencies`, `employee_competencies` (current vs. required level → skill gaps),
`training_records`, `development_plans`, `career_goals`.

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
