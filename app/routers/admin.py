"""Admin router."""

from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas import StatsResponse, Task
from app.dependencies import get_current_user, get_storage, require_admin
from app.storage import TaskStorage
from app.schemas import User

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Get statistics about all tasks."""
    # Check admin role
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    
    all_tasks = storage.get_all_tasks()
    
    stats = {
        "total_tasks": len(all_tasks),
        "by_status": {
            "todo": len([t for t in all_tasks if t["status"] == "todo"]),
            "in_progress": len([t for t in all_tasks if t["status"] == "in_progress"]),
            "done": len([t for t in all_tasks if t["status"] == "done"])
        }
    }
    
    return stats


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_any_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Delete any task (admin only)."""
    # Check admin role
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    
    task = storage.get_task(task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    storage.delete_task(task_id)
    return None
