"""Tests for dependencies and routing."""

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


def test_get_current_user(client, cleanup):
    """Test getting current user."""
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 10
    assert data["role"] == "user"


def test_missing_user_id_header(client, cleanup):
    """Test missing X-User-Id header."""
    response = client.get("/users/me")
    assert response.status_code == 401


def test_invalid_user_id_header(client, cleanup):
    """Test invalid X-User-Id header."""
    response = client.get("/users/me", headers={"X-User-Id": "not_a_number"})
    assert response.status_code == 401


def test_admin_stats_unauthorized(client, cleanup):
    """Test unauthorized access to admin stats."""
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403


def test_admin_stats_authorized(client, cleanup):
    """Test authorized access to admin stats."""
    # Create some tasks
    client.post(
        "/tasks",
        json={"title": "Task 1", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    client.post(
        "/tasks",
        json={"title": "Task 2", "status": "done", "priority": 3},
        headers={"X-User-Id": "20"}
    )
    
    # Get stats as admin
    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_other_task(client, cleanup):
    """Test that user cannot delete another user's task."""
    # Create task as user 10
    create_response = client.post(
        "/tasks",
        json={"title": "Task 1", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Try to delete as user 20
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404


def test_admin_can_delete_any_task(client, cleanup):
    """Test that admin can delete any task."""
    # Create task as user 10
    create_response = client.post(
        "/tasks",
        json={"title": "Task 1", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Delete as admin
    response = client.delete(
        f"/admin/tasks/{task_id}",
        headers={"X-User-Id": "999", "X-User-Role": "admin"}
    )
    assert response.status_code == 204
    
    # Verify deleted
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404


def test_non_admin_cannot_delete_with_admin_endpoint(client, cleanup):
    """Test that non-admin cannot use admin delete endpoint."""
    # Create task
    create_response = client.post(
        "/tasks",
        json={"title": "Task 1", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Try to delete with admin endpoint as regular user
    response = client.delete(
        f"/admin/tasks/{task_id}",
        headers={"X-User-Id": "10", "X-User-Role": "user"}
    )
    assert response.status_code == 403


def test_swagger_ui_available(client, cleanup):
    """Test that Swagger UI is available."""
    response = client.get("/docs")
    assert response.status_code == 200


def test_health_check(client, cleanup):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_health_check_with_env(client, cleanup):
    """Test health check includes env variable."""
    import os
    os.environ["APP_ENV"] = "test"
    
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["env"] == "test"
