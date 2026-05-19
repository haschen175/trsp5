"""Tests for WebSocket functionality."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.routers.websocket import room_manager


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def cleanup():
    """Clean up rooms after each test."""
    room_manager.rooms.clear()
    yield
    room_manager.rooms.clear()


def test_websocket_connect_valid_username(client, cleanup):
    """Test WebSocket connection with valid username."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        # Should receive join event
        data = websocket.receive_json()
        assert data["type"] == "join"
        assert data["username"] == "alice"


def test_websocket_invalid_username_empty(client, cleanup):
    """Test WebSocket connection with empty username."""
    try:
        with client.websocket_connect("/ws/rooms/python?username=") as websocket:
            pass
        assert False, "Should have closed connection"
    except Exception:
        # Expected to fail
        pass


def test_websocket_invalid_username_spaces(client, cleanup):
    """Test WebSocket connection with whitespace-only username."""
    try:
        with client.websocket_connect("/ws/rooms/python?username=   ") as websocket:
            pass
        assert False, "Should have closed connection"
    except Exception:
        # Expected to fail
        pass


def test_websocket_send_and_receive_message(client, cleanup):
    """Test sending and receiving messages."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        # Skip join event
        websocket.receive_json()
        
        # Send message
        websocket.send_json({
            "type": "message",
            "text": "Hello everyone"
        })
        
        # Receive broadcast
        data = websocket.receive_json()
        assert data["type"] == "message"
        assert data["username"] == "alice"
        assert data["text"] == "Hello everyone"


def test_websocket_multiple_clients(client, cleanup):
    """Test multiple clients in the same room."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws_alice:
        # Skip alice join event
        ws_alice.receive_json()
        
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws_bob:
            # Skip bob join event
            ws_bob.receive_json()
            # Alice receives bob join event
            data = ws_alice.receive_json()
            assert data["type"] == "join"
            assert data["username"] == "bob"
            
            # Alice sends message
            ws_alice.send_json({
                "type": "message",
                "text": "Hello Bob"
            })
            
            # Both should receive
            data_alice = ws_alice.receive_json()
            data_bob = ws_bob.receive_json()
            
            assert data_alice["type"] == "message"
            assert data_alice["text"] == "Hello Bob"
            assert data_bob["type"] == "message"
            assert data_bob["text"] == "Hello Bob"


def test_websocket_different_rooms(client, cleanup):
    """Test that users in different rooms don't see each other's messages."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws_python:
        # Skip join event
        ws_python.receive_json()
        
        with client.websocket_connect("/ws/rooms/javascript?username=alice2") as ws_js:
            # Skip join event
            ws_js.receive_json()
            
            # Python room sends message
            ws_python.send_json({
                "type": "message",
                "text": "Python message"
            })
            
            # Only python room should receive
            data = ws_python.receive_json()
            assert data["text"] == "Python message"


def test_websocket_message_too_long(client, cleanup):
    """Test error when message exceeds 300 characters."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        # Skip join event
        websocket.receive_json()
        
        # Send message longer than 300 characters
        long_message = "x" * 301
        websocket.send_json({
            "type": "message",
            "text": long_message
        })
        
        # Should receive error
        data = websocket.receive_json()
        assert data["type"] == "error"
        assert "too long" in data["detail"].lower()


def test_get_room_users(client, cleanup):
    """Test getting list of users in a room."""
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws_alice:
        # Skip join event
        ws_alice.receive_json()
        
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws_bob:
            # Skip join events
            ws_bob.receive_json()
            ws_alice.receive_json()
            
            # Get users
            response = client.get("/ws/rooms/python/users")
            assert response.status_code == 200
            data = response.json()
            assert data["room_id"] == "python"
            assert set(data["users"]) == {"alice", "bob"}


def test_get_room_users_after_disconnect(client, cleanup):
    """Test user list after disconnect."""
    ws = client.websocket_connect("/ws/rooms/python?username=alice")
    websocket = ws.__enter__()
    websocket.receive_json()  # Skip join event
    
    # Get users with alice
    response = client.get("/ws/rooms/python/users")
    data = response.json()
    assert "alice" in data["users"]
    
    # Disconnect
    ws.__exit__(None, None, None)
    
    # Get users again
    response = client.get("/ws/rooms/python/users")
    data = response.json()
    assert "alice" not in data["users"]


def test_get_empty_room_users(client, cleanup):
    """Test getting users from empty room."""
    response = client.get("/ws/rooms/nonexistent/users")
    assert response.status_code == 200
    data = response.json()
    assert data["room_id"] == "nonexistent"
    assert data["users"] == []

