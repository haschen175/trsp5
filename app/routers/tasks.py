"""Tasks router."""

from fastapi import APIRouter, HTTPException, status, Query, Depends
from app.schemas import Task, TaskCreate, TaskStatusUpdate, User
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=Task)
async def create_task(
    task_create: TaskCreate,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Create a new task."""
    task = storage.create_task(
        title=task_create.title,
        description=task_create.description,
        status=task_create.status,
        priority=task_create.priority,
        owner_id=current_user.id
    )
    return task


@router.get("", response_model=list[Task])
async def get_tasks(
    status: str = Query(None),
    min_priority: int = Query(None),
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Get user's tasks with optional filtering."""
    tasks = storage.get_user_tasks(current_user.id, status=status, min_priority=min_priority)
    return [Task(**task) for task in tasks]


@router.get("/{task_id}", response_model=Task)
async def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Get a specific task."""
    task = storage.get_task(task_id)
    
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    if task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    return Task(**task)


@router.patch("/{task_id}/status", response_model=Task)
async def update_task_status(
    task_id: int,
    status_update: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Update task status."""
    task = storage.get_task(task_id)
    
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    if task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    updated_task = storage.update_task_status(task_id, status_update.status)
    return Task(**updated_task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Delete a task."""
    task = storage.get_task(task_id)
    
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    if task["owner_id"] != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    storage.delete_task(task_id)
    return None
