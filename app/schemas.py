"""Pydantic schemas for the application."""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal


class TaskCreate(BaseModel):
    """Schema for creating a task."""
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: Literal["todo", "in_progress", "done"] = "todo"
    priority: int = Field(..., ge=1, le=5)


class TaskUpdate(BaseModel):
    """Schema for updating a task."""
    title: Optional[str] = Field(None, min_length=3, max_length=80)
    description: Optional[str] = None
    status: Optional[Literal["todo", "in_progress", "done"]] = None
    priority: Optional[int] = Field(None, ge=1, le=5)


class TaskStatusUpdate(BaseModel):
    """Schema for updating task status."""
    status: Literal["todo", "in_progress", "done"]


class Task(BaseModel):
    """Schema for a task."""
    id: int
    title: str
    description: Optional[str] = None
    status: Literal["todo", "in_progress", "done"]
    priority: int
    owner_id: int

    class Config:
        from_attributes = True


class User(BaseModel):
    """Schema for a user."""
    id: int
    role: str


class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str
    env: Optional[str] = None


class StatsResponse(BaseModel):
    """Schema for stats response."""
    total_tasks: int
    by_status: dict


class RoomUsersResponse(BaseModel):
    """Schema for room users response."""
    room_id: str
    users: list[str]
