"""
Task management routes — full CRUD.

All routes require authentication via get_current_user.
Tasks are scoped to the authenticated user (owner_id = current_user.id).
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.tasks.schemas import TaskCreate, TaskUpdate, TaskResponse, TaskListResponse
from src.tasks.repository import TaskRepository
from src.tasks.models import TaskStatus
from src.utils.deps import get_db, get_current_user
from src.utils.errors import AppError

router = APIRouter()


@router.get("/", response_model=TaskListResponse)
async def list_tasks(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: TaskStatus | None = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all tasks for the authenticated user, with optional status filter."""
    repo = TaskRepository(db)
    tasks, total = await repo.list_for_user(
        owner_id=current_user.id,
        page=page,
        per_page=per_page,
        status=status,
    )
    return TaskListResponse(items=tasks, total=total, page=page, per_page=per_page)


@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(
    payload: TaskCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new task for the authenticated user."""
    repo = TaskRepository(db)
    task = await repo.create(
        owner_id=current_user.id,
        **payload.model_dump(),
    )
    return task


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Fetch a single task by ID."""
    repo = TaskRepository(db)
    task = await repo.get_by_id(task_id, current_user.id)
    if not task:
        raise AppError(404, f"Task {task_id} not found")
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    payload: TaskUpdate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Partially update a task. Only provided fields are changed."""
    repo = TaskRepository(db)
    task = await repo.get_by_id(task_id, current_user.id)
    if not task:
        raise AppError(404, f"Task {task_id} not found")

    updated = payload.model_dump(exclude_unset=True)
    task = await repo.update(task, **updated)
    return task


@router.delete("/{task_id}", status_code=204)
async def delete_task(
    task_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a task. Returns 204 No Content on success."""
    repo = TaskRepository(db)
    task = await repo.get_by_id(task_id, current_user.id)
    if not task:
        raise AppError(404, f"Task {task_id} not found")
    await repo.delete(task)
