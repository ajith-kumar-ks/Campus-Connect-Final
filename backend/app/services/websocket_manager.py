
from fastapi import WebSocket, WebSocketDisconnect


class ConnectionManager:

    def __init__(self):
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, user_id: int, websocket: WebSocket):

        await websocket.accept()

        self.active_connections.setdefault(user_id, []).append(websocket)

    def disconnect(self, user_id: int, websocket: WebSocket):

        connections = self.active_connections.get(user_id)

        if connections is None:
            return

        if websocket in connections:
            connections.remove(websocket)

        if not connections:
            del self.active_connections[user_id]

    async def send_personal_message(self, user_id: int, message: dict):

        connections = self.active_connections.get(user_id, [])

        # Take a snapshot before sending
        for connection in connections.copy():

            try:
                await connection.send_json(message)

            except (WebSocketDisconnect, RuntimeError, OSError):
                self.disconnect(user_id, connection)


manager = ConnectionManager()
