"""Dependency injection functions."""

from fastapi import Header, HTTPException, status
from app.schemas import User
from app.storage import task_storage
from typing import Optional


async def get_current_user(x_user_id: Optional[str] = Header(None), x_user_role: Optional[str] = Header("user")) -> User:
    """Get current user from headers."""
    if x_user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="X-User-Id header is required")
    
    try:
        user_id = int(x_user_id)
    except (ValueError, TypeError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="X-User-Id must be an integer")
    
    return User(id=user_id, role=x_user_role)


async def require_admin(current_user: User = None) -> User:
    """Check if current user is admin."""
    if current_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    
    return current_user


async def get_storage():
    """Get task storage."""
    return task_storage
