# Finance Dashboard API

REST backend for a finance dashboard: users and roles, financial records (CRUD + filters), aggregated dashboard data, and role-based access control.

## Stack

- **Python 3.11+** (tested on 3.14)
- **FastAPI** + **Uvicorn**
- **SQLAlchemy 2** with **SQLite** (`finance.db` in the project directory)

## Assumptions

1. **Single-tenant demo**: All transactions are global (not scoped per organization). Any analyst can list all records; admins manage all records.
2. **Authentication**: JWT bearer tokens issued by `POST /auth/login`. Configure `SECRET_KEY` via environment variable or `.env` for anything beyond local use.
3. **Role behavior** (enforced in route dependencies):
   - **viewer**: `GET /dashboard/summary` only (no transaction list or mutations).
   - **analyst**: read transactions (`GET /transactions`, `GET /transactions/{id}`) and dashboard summary; cannot create, update, or delete records or manage users.
   - **admin**: full access to users and transactions.
4. **Inactive users**: Cannot obtain a token; if deactivated after token issue, subsequent requests return **403**.
5. **Amounts**: Stored as `Decimal` with two decimal places; validation rejects zero or negative amounts.

## Setup

```powershell
cd finance_backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python -m scripts.seed
.\.venv\Scripts\uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/docs** for interactive OpenAPI (use **Authorize** with `Bearer <token>`).

### Demo accounts (after seed)

| Email               | Password        | Role    |
|---------------------|-----------------|---------|
| admin@example.com   | adminpass123    | admin   |
| analyst@example.com | analystpass123  | analyst |
| viewer@example.com  | viewerpass123   | viewer  |

## API overview

| Method | Path | Roles | Description |
|--------|------|-------|-------------|
| POST | `/auth/login` | Public | JSON `{ "email", "password" }` → `{ "access_token", "token_type" }` |
| GET | `/health` | Public | Liveness |
| POST | `/users` | admin | Create user |
| GET | `/users` | admin | List users |
| GET | `/users/{id}` | admin | Get user |
| PATCH | `/users/{id}` | admin | Update user (role, active, password, etc.) |
| GET | `/transactions` | admin, analyst | List with optional `date_from`, `date_to`, `category`, `type`, `skip`, `limit` |
| POST | `/transactions` | admin | Create record |
| GET | `/transactions/{id}` | admin, analyst | Get one |
| PATCH | `/transactions/{id}` | admin | Update |
| DELETE | `/transactions/{id}` | admin | Delete |
| GET | `/dashboard/summary` | all | Totals, category breakdown, recent activity, weekly/monthly trends; optional `date_from`, `date_to`, `recent_limit` |

## Errors

- **401**: Missing/invalid token or bad login.
- **403**: Wrong role or inactive account.
- **404**: Missing user or transaction where applicable.
- **409**: Duplicate email on user create/update.
- **422**: Validation errors (Pydantic); body includes `detail` and `message`.

## Project layout

- `app/main.py` — FastAPI app, validation error handler, routers
- `app/models/` — SQLAlchemy models
- `app/schemas/` — Pydantic request/response models
- `app/routers/` — HTTP endpoints
- `app/services/` — Business logic and queries
- `app/auth/dependencies.py` — JWT extraction and `require_roles` guards
- `scripts/seed.py` — Demo data
