# ACME Performance & Development Platform

A full-stack employee **performance & development** management app built for the
coding workshop. Managers and HR can track performance reviews, development
plans, competencies, training, and career goals; employees get self-service
access to their own records. Authentication and role-based access control are
built in.

## Architecture
```
React + Material UI (unifit)  ──/api proxy──▶  FastAPI (backend)  ──SQLAlchemy──▶  PostgreSQL (Docker)
```

| Layer | Tech | Location |
|-------|------|----------|
| Frontend | React 19, Material UI, React Router, React Responsive | [`unifit/`](unifit/) |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2, JWT auth (bcrypt) | [`backend/`](backend/) |
| Database | PostgreSQL 16 (via Docker Compose) | [`docker-compose.yml`](docker-compose.yml) |

## Prerequisites
- **Python** 3.11 or newer
- **Node.js** 18+ and npm
- **Docker Desktop** (for PostgreSQL)

---

## Setup

Run these once after cloning. Three pieces start up in order: **database → backend → frontend**.

### 1. PostgreSQL (Docker)
From the **repository root** (where `docker-compose.yml` lives):

```bash
docker compose up -d
```

This starts PostgreSQL 16 on host port **5433** (mapped from the container's
5432 to avoid clashing with any local Postgres already on 5432). Credentials are
read from the root [`.env`](.env) file:

| Setting | Default |
|---------|---------|
| user | `acme` |
| password | `acme_password` |
| database | `acme_perf` |
| host port | `5433` |

Check it's healthy: `docker compose ps` (status should be `healthy`).

### 2. Backend (FastAPI)
From the [`backend/`](backend/) folder:

```bash
cd backend

# create + activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows (PowerShell/CMD)
# source .venv/bin/activate     # macOS / Linux

# install dependencies
pip install -r requirements.txt

# copy the example env (defaults already match docker-compose)
cp .env.example .env            # Windows: copy .env.example .env
```

### 3. Seed data
With the database running and the venv active, load sample ACME data and the
demo login accounts (see below):

```bash
python seed.py
```

`seed.py` is safe to re-run — demo data is only created on an empty database,
and the login accounts are created idempotently.

### 4. Frontend (React)
From the [`unifit/`](unifit/) folder:

```bash
cd unifit
npm install
```

The frontend proxies `/api/*` calls to the backend at `http://localhost:8000`
(configured via `"proxy"` in [`unifit/package.json`](unifit/package.json)).

---

## Running locally

You need the **database**, **backend**, and **frontend** running together. Open
two terminals (the database stays up in the background via Docker):

**Terminal 1 — backend** (from `backend/`, venv active):
```bash
uvicorn app.main:app --reload --port 8000
```
- API: http://localhost:8000
- Interactive API docs (Swagger): http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

**Terminal 2 — frontend** (from `unifit/`):
```bash
npm start
```
- App: http://localhost:3000

Open http://localhost:3000 and sign in with one of the demo accounts below.

### Stopping
```bash
# stop the API / frontend: Ctrl+C in each terminal
docker compose stop      # stop Postgres (keeps data)
docker compose down -v    # stop Postgres AND delete its data volume
```

---

## Seed data

`python seed.py` populates (on a fresh database):
- **3 departments** — Engineering, Sales, People & Culture
- **6 employees** — 1 manager (Alice) with 4 engineering reports, plus 1 sales rep
- **performance reviews, competencies, training records, development plans, and career goals**
- **6 login accounts** (see below)

To reset everything: `docker compose down -v && docker compose up -d`, then
re-run `python seed.py`.

## Demo login accounts

All demo accounts use the password **`password123`**.

| Email | Role | Sees |
|-------|------|------|
| `hr@acmecorp.com` | **hr** | the whole organization (+ Reports page) |
| `alice.nguyen@acmecorp.com` | **manager** | herself + her team of 4 |
| `bob.carter@acmecorp.com` | employee | only themselves |
| `carol.diaz@acmecorp.com` | employee | only themselves |
| `erin.park@acmecorp.com` | employee | only themselves |
| `sam.lee@acmecorp.com` | employee | only themselves |

Self-registration through the UI always creates an **employee** account.
Role-based access is enforced by the backend (JWT + RBAC), not just the UI.

---

## Features
- **Auth & RBAC** — JWT login/register; roles `employee` / `manager` / `hr` with
  object-level scoping (employees see themselves, managers their team, HR everyone)
- **Role-based dashboards** — distinct Employee, Manager, and HR views
- **Full CRUD** — reviews, development plans, competencies, training, career goals
- **Search & filter** — by department, role, rating, training status, skill gap
- **Reports** — high performers, skill gaps, promotion candidates, training
  completion, attrition risk, skill distribution
- **Responsive UI** — Material UI with a desktop sidebar and a mobile drawer

## Project structure
```
coding-workshop/
├── docker-compose.yml      # PostgreSQL service
├── .env                    # DB credentials (read by docker compose)
├── backend/                # FastAPI app  (see backend/README.md)
│   ├── app/                # routers, models, schemas, auth, access control
│   ├── seed.py             # sample data + demo accounts
│   └── requirements.txt
└── unifit/                 # React + Material UI frontend
    └── src/                # pages, components, hooks, api client
```

## Tests
```bash
# frontend
cd unifit && npm test       # CI=true npx react-scripts test  (non-watch)
```

## Troubleshooting
- **Port 5432 already in use** — expected; our container uses host port **5433**.
  If 5433 is also taken, change `POSTGRES_PORT` in the root `.env` and the matching
  value in `backend/.env`.
- **Backend can't connect to the DB** — make sure `docker compose ps` shows the
  `acme_perf_db` container as `healthy`, and that `backend/.env` points at port 5433.
- **Docker daemon not running** — start Docker Desktop, then `docker compose up -d`.

See [`backend/README.md`](backend/README.md) for the full API reference, the
access-control matrix, and endpoint-level details.
