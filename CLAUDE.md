# TaskFlow API — Claude Code Project Memory

## Project Overview
TaskFlow is a REST API for task management, built with FastAPI + PostgreSQL.
This project is intentionally structured to demonstrate Claude Code capabilities.

## Tech Stack
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL via SQLAlchemy + asyncpg
- **Auth**: JWT tokens (python-jose), bcrypt for password hashing
- **Testing**: pytest + pytest-asyncio + httpx
- **Linting**: ruff + black (auto-format on save via hooks)
- **Containerization**: Docker + docker-compose

## Code Conventions
- All functions MUST have type hints
- Pydantic v2 for request/response schemas
- Repository pattern for all DB access (never query DB directly in routes)
- HTTP exceptions use custom `AppError` class from `src/utils/errors.py`
- Async everywhere — never use blocking I/O

## Common Commands
```bash
# Start development server
uvicorn src.main:app --reload --port 8000

# Run all tests
pytest tests/ -v --asyncio-mode=auto

# Run tests with coverage
pytest tests/ --cov=src --cov-report=html

# Lint & format
ruff check . && black .

# Start full stack (DB + API)
docker-compose up -d

# Database migrations
alembic upgrade head

# Generate new migration
alembic revision --autogenerate -m "description"
```

## Project Architecture
```
src/
  main.py          ← FastAPI app factory, router registration
  auth/            ← JWT tokens, password hashing, OAuth2 scheme
  tasks/           ← Task CRUD: routes, schemas, repository, models
  users/           ← User management: routes, schemas, repository, models  
  utils/           ← Shared: errors, pagination, dependencies
tests/
  conftest.py      ← pytest fixtures, test DB setup
  test_auth.py     ← Auth endpoint tests
  test_tasks.py    ← Task CRUD tests
  test_users.py    ← User endpoint tests
```

## Security Rules
- NEVER commit secrets. All secrets via environment variables.
- Passwords hashed with bcrypt (cost factor 12)
- JWT access tokens expire in 15 minutes, refresh tokens in 7 days
- All routes require authentication except /auth/login and /auth/register

## Key Architecture Notes
- DB sessions injected via FastAPI dependency injection (get_db in utils/deps.py)
- All repositories take `db: AsyncSession` as first argument
- Errors raised as `AppError(status_code, message)` — never bare HTTPException
- Pagination uses cursor-based pagination for tasks list (not offset)
