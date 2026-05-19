"""Tests for tasks API."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import task_storage


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def cleanup():
    """Clear storage before each test."""
    task_storage.clear()
    yield
    task_storage.clear()


def test_create_task_success(client, cleanup):
    """Test successful task creation."""
    response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "description": "Test Description",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["owner_id"] == 10
    assert data["status"] == "todo"
    assert data["priority"] == 3


def test_create_task_title_too_short(client, cleanup):
    """Test task creation with short title."""
    response = client.post(
        "/tasks",
        json={
            "title": "ab",  # Less than 3 characters
            "description": "Test",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    
    assert response.status_code == 422


def test_create_task_missing_auth_header(client, cleanup):
    """Test task creation without X-User-Id header."""
    response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "description": "Test",
            "status": "todo",
            "priority": 3
        }
    )
    
    assert response.status_code == 401


def test_get_user_tasks(client, cleanup):
    """Test getting user's tasks."""
    # Create tasks for user 10
    client.post(
        "/tasks",
        json={
            "title": "Task 1",
            "description": "Desc 1",
            "status": "todo",
            "priority": 1
        },
        headers={"X-User-Id": "10"}
    )
    
    client.post(
        "/tasks",
        json={
            "title": "Task 2",
            "description": "Desc 2",
            "status": "done",
            "priority": 5
        },
        headers={"X-User-Id": "10"}
    )
    
    # Create task for user 20
    client.post(
        "/tasks",
        json={
            "title": "Task 3",
            "description": "Desc 3",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "20"}
    )
    
    # Get tasks for user 10
    response = client.get("/tasks", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 2
    assert all(task["owner_id"] == 10 for task in tasks)


def test_filter_tasks_by_status(client, cleanup):
    """Test filtering tasks by status."""
    # Create tasks
    client.post(
        "/tasks",
        json={
            "title": "Task 1",
            "status": "todo",
            "priority": 1
        },
        headers={"X-User-Id": "10"}
    )
    
    client.post(
        "/tasks",
        json={
            "title": "Task 2",
            "status": "done",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    
    # Filter by status
    response = client.get("/tasks?status=done", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["status"] == "done"


def test_filter_tasks_by_min_priority(client, cleanup):
    """Test filtering tasks by minimum priority."""
    # Create tasks
    client.post(
        "/tasks",
        json={"title": "Task 1", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    
    client.post(
        "/tasks",
        json={"title": "Task 2", "status": "todo", "priority": 4},
        headers={"X-User-Id": "10"}
    )
    
    # Filter by minimum priority
    response = client.get("/tasks?min_priority=3", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == 4


def test_get_single_task(client, cleanup):
    """Test getting a single task."""
    # Create task
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Get task
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    task = response.json()
    assert task["id"] == task_id


def test_get_nonexistent_task(client, cleanup):
    """Test getting a non-existent task."""
    response = client.get("/tasks/9999", headers={"X-User-Id": "10"})
    assert response.status_code == 404


def test_get_other_user_task(client, cleanup):
    """Test accessing another user's task."""
    # Create task for user 10
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Try to get task as user 20
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404


def test_update_task_status(client, cleanup):
    """Test updating task status."""
    # Create task
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Update status
    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "done"},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 200
    task = response.json()
    assert task["status"] == "done"


def test_delete_task(client, cleanup):
    """Test deleting a task."""
    # Create task
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Delete task
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 204
    
    # Verify it's deleted
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404


def test_delete_other_user_task(client, cleanup):
    """Test deleting another user's task."""
    # Create task for user 10
    create_response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Try to delete as user 20
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404
