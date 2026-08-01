from fastapi import WebSocket
from typing import List

class ConnectionManager:
    def __init__(self):
        """
        Manages active WebSocket connections to broadcast simulation logs live.
        """
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"[WS Manager] Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        print(f"[WS Manager] Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        # Create a copy to prevent mutation during iteration
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception as e:
                # If connection has died, remove it
                print(f"[WS Manager] Stale connection removed: {e}")
                self.disconnect(connection)

manager = ConnectionManager()
