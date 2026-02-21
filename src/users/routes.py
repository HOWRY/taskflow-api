"""User management routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.users.schemas import UserCreate, UserResponse
from src.users.repository import UserRepository
from src.utils.deps import get_db, get_current_user
from src.utils.errors import AppError
from src.auth.passwords import hash_password

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user account."""
    repo = UserRepository(db)
    existing = await repo.get_by_email(payload.email)
    if existing:
        raise AppError(409, "Email already registered")

    user = await repo.create(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    return user


@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    """Return the authenticated user's profile."""
    return current_user
