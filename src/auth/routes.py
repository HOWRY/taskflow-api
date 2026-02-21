"""Authentication routes: login and token refresh."""

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.passwords import verify_password
from src.auth.tokens import create_access_token, create_refresh_token, decode_access_token
from src.users.repository import UserRepository
from src.utils.deps import get_db
from src.utils.errors import AppError

router = APIRouter()


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


@router.post("/login", response_model=TokenResponse)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """Authenticate with email + password and receive JWT tokens."""
    repo = UserRepository(db)
    user = await repo.get_by_email(form.username)

    if not user or not verify_password(form.password, user.hashed_password):
        raise AppError(401, "Invalid email or password")

    if not user.is_active:
        raise AppError(403, "Account is disabled")

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_tokens(
    body: RefreshRequest,
    db: AsyncSession = Depends(get_db),
):
    """Exchange a valid refresh token for new access + refresh tokens."""
    from src.auth.tokens import decode_access_token as decode
    from jose import jwt, JWTError
    import os

    SECRET_KEY = os.getenv("SECRET_KEY", "CHANGE_ME_IN_PRODUCTION_USE_256_BIT_RANDOM_KEY")
    try:
        payload = jwt.decode(body.refresh_token, SECRET_KEY, algorithms=["HS256"])
        if payload.get("type") != "refresh":
            raise AppError(401, "Not a refresh token")
    except JWTError:
        raise AppError(401, "Invalid or expired refresh token")

    user_id = payload.get("sub")
    repo = UserRepository(db)
    user = await repo.get_by_id(int(user_id))
    if not user or not user.is_active:
        raise AppError(401, "User not found or inactive")

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )
