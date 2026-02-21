"""
FastAPI dependency injection providers.

These are injected into route handlers via Depends().
Centralizing them here makes testing easy — override in conftest.py.
"""

from typing import AsyncGenerator
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.utils.database import AsyncSessionLocal
from src.utils.errors import AppError
from src.auth.tokens import decode_access_token
from src.users.repository import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield a database session, closing it after the request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    """Decode JWT and return the authenticated user model."""
    payload = decode_access_token(token)
    if not payload:
        raise AppError(401, "Invalid or expired token")

    user_id: str | None = payload.get("sub")
    if not user_id:
        raise AppError(401, "Malformed token")

    repo = UserRepository(db)
    user = await repo.get_by_id(int(user_id))
    if not user:
        raise AppError(401, "User not found")

    return user
