from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task, TaskPriority, TaskStatus
from app.schemas.task import TaskCreate, TaskUpdate


def create_task(db: Session, owner_id: int, payload: TaskCreate) -> Task:
    """Create a new task owned by the specified user."""
    task = Task(
        title=payload.title,
        description=payload.description,
        status=payload.status,
        priority=payload.priority,
        deadline=payload.deadline,
        owner_id=owner_id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_tasks(
    db: Session,
    owner_id: int,
    status_filter: TaskStatus | None = None,
    priority_filter: TaskPriority | None = None,
) -> list[Task]:
    """List tasks belonging to the specified user with optional filters."""
    stmt = select(Task).where(Task.owner_id == owner_id)
    if status_filter is not None:
        stmt = stmt.where(Task.status == status_filter)
    if priority_filter is not None:
        stmt = stmt.where(Task.priority == priority_filter)
    stmt = stmt.order_by(Task.created_at.desc(), Task.id.desc())
    return list(db.scalars(stmt).all())


def get_task_for_owner(db: Session, task_id: int, owner_id: int) -> Task:
    """Fetch a task by ID and enforce ownership."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found.",
        )
    if task.owner_id != owner_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this task.",
        )
    return task


def update_task(db: Session, task_id: int, owner_id: int, payload: TaskUpdate) -> Task:
    """Update fields on an existing task after verifying ownership."""
    task = get_task_for_owner(db, task_id, owner_id)
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def update_task_status(
    db: Session, task_id: int, owner_id: int, new_status: TaskStatus
) -> Task:
    """Update the status of an existing task."""
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found.",
        )
    task.status = new_status
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, owner_id: int) -> None:
    """Delete an existing task after verifying ownership."""
    task = get_task_for_owner(db, task_id, owner_id)
    db.delete(task)
    db.commit()
