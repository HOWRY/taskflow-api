# TaskFlow API

> A task management REST API — demo project for **Claude Code** presentations.

This project is intentionally designed to showcase Claude Code capabilities:
- A realistic codebase structure Claude Code can navigate
- A known bug (`test_create_task_no_due_date`) that Claude Code can diagnose and fix
- `CLAUDE.md` project memory for consistent AI assistance
- `.claude/settings.json` with permission constraints and hooks
- Custom `/review` slash command

---

## Quick Start

```bash
# 1. Start the database
docker-compose up postgres -d

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the API
uvicorn src.main:app --reload

# 4. Run tests
pytest tests/ -v --asyncio-mode=auto

# 5. Open Claude Code
claude
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | /users/register | Register new user |
| GET | /users/me | Get current user profile |
| POST | /auth/login | Login (returns JWT tokens) |
| POST | /auth/refresh | Refresh access token |
| GET | /tasks/ | List tasks (paginated) |
| POST | /tasks/ | Create task |
| GET | /tasks/{id} | Get single task |
| PATCH | /tasks/{id} | Update task |
| DELETE | /tasks/{id} | Delete task |

## Claude Code Demo Scenarios

### Scenario 1: Debug the due_date bug
```
> The test test_create_task_no_due_date is failing with a 422 error.
> Diagnose and fix the issue, then verify all tests pass.
```

### Scenario 2: Add a new feature
```
> Add a /tasks/stats endpoint that returns counts grouped by status
> (todo, in_progress, done) for the current user. Include tests.
```

### Scenario 3: Security audit
```
> Review the auth module for security issues. Check token validation,
> password handling, and any potential authentication bypass vectors.
```

### Scenario 4: Generate API docs
```
> Generate a comprehensive API.md documenting all endpoints with
> example requests and responses for each route.
```

## Project Structure

```
taskflow-api/
├── CLAUDE.md                    ← Claude Code project memory
├── .claude/
│   ├── settings.json            ← Permissions + hooks
│   └── commands/
│       └── review.md            ← Custom /review command
├── src/
│   ├── main.py                  ← FastAPI app factory
│   ├── auth/
│   │   ├── passwords.py         ← bcrypt hashing
│   │   ├── tokens.py            ← JWT encode/decode
│   │   └── routes.py            ← /auth endpoints
│   ├── tasks/
│   │   ├── models.py            ← SQLAlchemy Task model
│   │   ├── schemas.py           ← Pydantic schemas
│   │   ├── repository.py        ← DB access layer
│   │   └── routes.py            ← /tasks endpoints
│   ├── users/
│   │   ├── models.py            ← SQLAlchemy User model
│   │   ├── schemas.py           ← Pydantic schemas
│   │   ├── repository.py        ← DB access layer
│   │   └── routes.py            ← /users endpoints
│   └── utils/
│       ├── database.py          ← Engine + Base
│       ├── deps.py              ← FastAPI dependencies
│       └── errors.py            ← AppError class
└── tests/
    ├── conftest.py              ← pytest fixtures
    ├── test_auth.py             ← Auth tests
    └── test_tasks.py            ← Task tests (includes bug scenario)
```
