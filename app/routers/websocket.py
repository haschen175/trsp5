"""WebSocket router for chat rooms."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, HTTPException, status
from app.schemas import RoomUsersResponse
from typing import Dict, List, Set
import json

router = APIRouter(prefix="/ws", tags=["websocket"])


class RoomManager:
    """Manages WebSocket connections in rooms."""
    
    def __init__(self):
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}
    
    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        """Connect a user to a room."""
        await websocket.accept()
        
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        
        self.rooms[room_id][username] = websocket
        
        # Send join event to all users in the room
        await self.broadcast(room_id, {
            "type": "join",
            "username": username
        })
    
    async def disconnect(self, room_id: str, username: str):
        """Disconnect a user from a room."""
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            
            # Clean up empty rooms
            if not self.rooms[room_id]:
                del self.rooms[room_id]
            
            # Notify others
            if room_id in self.rooms:
                await self.broadcast(room_id, {
                    "type": "leave",
                    "username": username
                })
    
    async def broadcast(self, room_id: str, message: dict):
        """Send message to all users in a room."""
        if room_id not in self.rooms:
            return
        
        for websocket in self.rooms[room_id].values():
            try:
                await websocket.send_json(message)
            except:
                pass
    
    async def send_to_user(self, room_id: str, username: str, message: dict):
        """Send message to specific user."""
        if room_id in self.rooms and username in self.rooms[room_id]:
            try:
                await self.rooms[room_id][username].send_json(message)
            except:
                pass
    
    def get_users(self, room_id: str) -> List[str]:
        """Get list of users in a room."""
        if room_id not in self.rooms:
            return []
        return list(self.rooms[room_id].keys())


room_manager = RoomManager()


@router.websocket("/rooms/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, username: str = Query(...)):
    """WebSocket endpoint for chat rooms."""
    # Validate username
    if not username:
        await websocket.close(code=1008, reason="Invalid username")
        return
    
    username_stripped = username.strip()
    if username_stripped == "":
        await websocket.close(code=1008, reason="Invalid username")
        return
    
    username = username_stripped
    
    try:
        await room_manager.connect(room_id, username, websocket)
        
        while True:
            data = await websocket.receive_json()
            
            if data.get("type") == "message":
                message_text = data.get("text", "")
                
                # Check message length
                if len(message_text) > 300:
                    await room_manager.send_to_user(room_id, username, {
                        "type": "error",
                        "detail": "Message is too long"
                    })
                    continue
                
                # Broadcast message
                await room_manager.broadcast(room_id, {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": message_text
                })
    
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username)


@router.get("/rooms/{room_id}/users", response_model=RoomUsersResponse)
async def get_room_users(room_id: str):
    """Get list of users in a room."""
    users = room_manager.get_users(room_id)
    return RoomUsersResponse(room_id=room_id, users=users)
