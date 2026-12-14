# Task Management REST API (`code-review-fastapi-lab`)

A controlled, modular Task Management REST API built with FastAPI, SQLAlchemy 2.x, Alembic, and PostgreSQL 16. This repository serves as the small, controlled baseline dataset for evaluating AI-powered code-review systems.

---

## Technology Stack

- **Language:** Python 3.12
- **API Framework:** FastAPI
- **ORM & Migrations:** SQLAlchemy 2.x, Alembic
- **Database:** PostgreSQL 16 (via Docker Compose)
- **Validation & Config:** Pydantic v2, pydantic-settings
- **Authentication:** JWT (`PyJWT`), Argon2 (`argon2-cffi`)
- **Testing & Linting:** `pytest`, `httpx`, `Ruff`
- **Dependency Management:** `uv`

---

## Project Structure

```text
code-review-fastapi-lab/
├── alembic/
│   ├── versions/
│   │   └── 0001_initial.py
│   ├── env.py
│   └── script.py.mako
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   └── security.py
│   ├── models/
│   │   ├── task.py
│   │   └── user.py
│   ├── routers/
│   │   ├── auth.py
│   │   └── tasks.py
│   ├── schemas/
│   │   ├── task.py
│   │   └── user.py
│   ├── services/
│   │   ├── auth_service.py
│   │   └── task_service.py
│   ├── database.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_authorization.py
│   └── test_tasks.py
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── alembic.ini
├── docker-compose.yml
├── main.py
├── pyproject.toml
├── README.md
└── requirements.md
```

---

## Prerequisites

- **Docker** and **Docker Compose** (for running PostgreSQL 16 and the API containerised)
- **Python 3.12+** and **uv** (optional, for running tests/linting directly on the host)

---

## Environment Configuration

Copy `.env.example` to `.env` before starting the application:

```bash
cp .env.example .env
```

Update `SECRET_KEY` and database credentials in `.env` as needed. Never commit `.env` to version control.

---

## Running with Docker Compose (Recommended)

Build and start PostgreSQL 16 and the FastAPI application:

```bash
docker compose up --build -d
```

On startup, the `api` container waits for PostgreSQL's health check to pass, runs `alembic upgrade head` automatically, and starts Uvicorn on port `8000`.

Check service status and logs:

```bash
docker compose ps
docker compose logs -f api
```

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

To stop the services (preserving the `postgres_data` volume):

```bash
docker compose down
```

---

## Local Development Setup (without Docker)

Install dependencies using `uv`:

```bash
uv sync --all-groups
```

Run database migrations (ensure `DATABASE_URL` in `.env` points to your local database):

```bash
uv run alembic upgrade head
```

Start the development server:

```bash
uv run uvicorn app.main:app --reload
```

---

## Database Migrations

Create a new migration after modifying SQLAlchemy models:

```bash
docker compose exec api alembic revision --autogenerate -m "describe change"
```

Apply pending migrations:

```bash
docker compose exec api alembic upgrade head
```

---

## Running Tests & Linting

Tests use an isolated in-memory SQLite database by default (`TEST_DATABASE_URL` can be set to test against PostgreSQL) and do not depend on external services.

**Inside Docker:**

```bash
docker compose exec api pytest -v
docker compose exec api ruff check .
```

**On the host (with `uv`):**

```bash
uv run pytest -v
uv run ruff check .
```

---

## Available API Endpoints

| Method | Path | Auth Required | Description |
| --- | --- | --- | --- |
| `GET` | `/health` | No | Service health check |
| `POST` | `/auth/register` | No | Register a new user |
| `POST` | `/auth/login` | No | Authenticate and receive a JWT |
| `GET` | `/auth/me` | Yes | Get current user profile |
| `POST` | `/tasks` | Yes | Create a new task |
| `GET` | `/tasks` | Yes | List own tasks (`?status=`, `?priority=`) |
| `GET` | `/tasks/{task_id}` | Yes | Get a single owned task |
| `PATCH` | `/tasks/{task_id}` | Yes | Update an owned task |
| `PATCH` | `/tasks/{task_id}/status` | Yes | Update an owned task's status |
| `DELETE` | `/tasks/{task_id}` | Yes | Delete an owned task |

### Authentication & Example Requests

1. **Register a user:**

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","username":"alice","password":"StrongPassword123!"}'
```

2. **Log in to obtain a JWT:**

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"StrongPassword123!"}'
```

3. **Create a task using the bearer token:**

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Review PR","priority":"HIGH","status":"TODO"}'
```
