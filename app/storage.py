"""Storage for tasks and rooms."""

from typing import Dict, List, Optional
from app.schemas import Task


class TaskStorage:
    """In-memory storage for tasks."""
    
    def __init__(self):
        self.tasks: Dict[int, dict] = {}
        self._id_counter = 1
    
    def create_task(self, title: str, description: Optional[str], status: str, priority: int, owner_id: int) -> Task:
        """Create a new task."""
        task_id = self._id_counter
        self._id_counter += 1
        
        task_data = {
            "id": task_id,
            "title": title,
            "description": description,
            "status": status,
            "priority": priority,
            "owner_id": owner_id
        }
        self.tasks[task_id] = task_data
        return Task(**task_data)
    
    def get_task(self, task_id: int) -> Optional[dict]:
        """Get a task by ID."""
        return self.tasks.get(task_id)
    
    def get_user_tasks(self, owner_id: int, status: Optional[str] = None, min_priority: Optional[int] = None) -> List[dict]:
        """Get user's tasks with optional filtering."""
        user_tasks = [task for task in self.tasks.values() if task["owner_id"] == owner_id]
        
        if status:
            user_tasks = [task for task in user_tasks if task["status"] == status]
        
        if min_priority is not None:
            user_tasks = [task for task in user_tasks if task["priority"] >= min_priority]
        
        return user_tasks
    
    def update_task_status(self, task_id: int, status: str) -> Optional[dict]:
        """Update task status."""
        if task_id in self.tasks:
            self.tasks[task_id]["status"] = status
            return self.tasks[task_id]
        return None
    
    def delete_task(self, task_id: int) -> bool:
        """Delete a task."""
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False
    
    def get_all_tasks(self) -> List[dict]:
        """Get all tasks."""
        return list(self.tasks.values())
    
    def clear(self):
        """Clear all tasks."""
        self.tasks.clear()
        self._id_counter = 1


# Global storage instance
task_storage = TaskStorage()
