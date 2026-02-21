"""
Task repository — all DB access for tasks lives here.

Follows the Repository pattern defined in CLAUDE.md.
Routes never call SQLAlchemy directly.
"""

from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.tasks.models import Task, TaskStatus, TaskPriority


class TaskRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, task_id: int, owner_id: int) -> Task | None:
        """Fetch a task by ID, scoped to the owner."""
        result = await self.db.execute(
            select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        owner_id: int,
        page: int = 1,
        per_page: int = 20,
        status: TaskStatus | None = None,
    ) -> tuple[list[Task], int]:
        """Return paginated tasks for a user, optionally filtered by status."""
        query = select(Task).where(Task.owner_id == owner_id)
        if status:
            query = query.where(Task.status == status)

        count_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar_one()

        query = query.offset((page - 1) * per_page).limit(per_page)
        result = await self.db.execute(query)
        return result.scalars().all(), total

    async def create(
        self,
        owner_id: int,
        title: str,
        description: str | None = None,
        status: TaskStatus = TaskStatus.todo,
        priority: TaskPriority = TaskPriority.medium,
        due_date: datetime | None = None,
    ) -> Task:
        task = Task(
            owner_id=owner_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
            due_date=due_date,
        )
        self.db.add(task)
        await self.db.flush()
        await self.db.refresh(task)
        return task

    async def update(self, task: Task, **fields) -> Task:
        """Apply partial updates to a task model."""
        for key, value in fields.items():
            if value is not None:
                setattr(task, key, value)
        await self.db.flush()
        await self.db.refresh(task)
        return task

    async def delete(self, task: Task) -> None:
        await self.db.delete(task)
        await self.db.flush()
