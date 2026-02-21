"""
TaskFlow API — Main Application Factory

This module initializes the FastAPI app, registers all routers,
and configures middleware. Claude Code uses this as the entry point
when you run: uvicorn src.main:app --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.auth.routes import router as auth_router
from src.tasks.routes import router as tasks_router
from src.users.routes import router as users_router
from src.utils.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables on startup (use Alembic in production)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title="TaskFlow API",
        description="A task management REST API — demo project for Claude Code",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth_router, prefix="/auth", tags=["auth"])
    app.include_router(tasks_router, prefix="/tasks", tags=["tasks"])
    app.include_router(users_router, prefix="/users", tags=["users"])

    return app


app = create_app()
