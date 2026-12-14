from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User
from app.schemas.task import TaskCreate, TaskResponse, TaskStatusUpdate, TaskUpdate
from app.services import task_service

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Task:
    """Create a new task owned by the authenticated user."""
    return task_service.create_task(db, current_user.id, payload)


@router.get("", response_model=list[TaskResponse], status_code=status.HTTP_200_OK)
def list_tasks(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    status_filter: Annotated[TaskStatus | None, Query(alias="status")] = None,
    priority_filter: Annotated[TaskPriority | None, Query(alias="priority")] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Task]:
    """Retrieve tasks belonging to the authenticated user."""
    return task_service.list_tasks(
        db,
        owner_id=current_user.id,
        status_filter=status_filter,
        priority_filter=priority_filter,
        limit=limit,
        offset=offset,
    )


@router.get("/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
def get_task(
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Task:
    """Retrieve a single task owned by the authenticated user."""
    return task_service.get_task_for_owner(db, task_id, current_user.id)


@router.patch("/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Task:
    """Update details of a task owned by the authenticated user."""
    return task_service.update_task(db, task_id, current_user.id, payload)


@router.patch("/{task_id}/status", response_model=TaskResponse, status_code=status.HTTP_200_OK)
def update_task_status(
    task_id: int,
    payload: TaskStatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Task:
    """Update the status of a task owned by the authenticated user."""
    return task_service.update_task_status(db, task_id, current_user.id, payload.status)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> None:
    """Delete a task owned by the authenticated user."""
    task_service.delete_task(db, task_id, current_user.id)
