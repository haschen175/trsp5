"""Main FastAPI application."""

import os
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from app.routers import tasks, users, admin, websocket
from app.schemas import HealthResponse

# Create the FastAPI app
app = FastAPI(
    title="Task Management API",
    description="API for managing tasks with WebSocket chat rooms",
    version="1.0.0"
)

# Include routers
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket.router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Check application health."""
    env = os.getenv("APP_ENV", "local")
    return HealthResponse(status="ok", env=env)


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Task Management API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
