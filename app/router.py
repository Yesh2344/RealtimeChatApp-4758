import logging
from typing import List, Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse

from app.logger import configure_logging
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# In‑memory store of active connections
class ConnectionManager:
    """
    Manages active WebSocket connections.
    """
    def __init__(self, max_connections: int):
        self.active_connections: Set[WebSocket] = set()
        self.max_connections = max_connections

    async def connect(self, websocket: WebSocket) -> None:
        if len(self.active_connections) >= self.max_connections:
            await websocket.close(code=1001)
            raise HTTPException(status_code=503, detail="Server overloaded")
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.debug(f"WebSocket connected: {websocket.client}")

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections.discard(websocket)
        logger.debug(f"WebSocket disconnected: {websocket.client}")

    async def broadcast(self, message: str) -> None:
        logger.debug(f"Broadcasting message to {len(self.active_connections)} clients")
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as exc:
                logger.error(f"Failed to send message: {exc}")

manager = ConnectionManager(settings.MAX_CONNECTIONS)

# Simple HTML client for manual testing
HTML_CLIENT = """
<!DOCTYPE html>
<html>
<head>
    <title>Realtime Chat</title>
</head>
<body>
    <h1>Realtime Chat</h1>
    <ul id="messages"></ul>
    <input id="msgInput" type="text" placeholder="Type a message..." autocomplete="off"/>
    <script>
        const ws = new WebSocket(`ws://${location.host}/ws/chat`);
        ws.onmessage = (event) => {
            const li = document.createElement('li');
            li.textContent = event.data;
            document.getElementById('messages').appendChild(li);
        };
        document.getElementById('msgInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                ws.send(e.target.value);
                e.target.value = '';
            }
        });
    </script>
</body>
</html>
"""

@router.get("/", response_class=HTMLResponse)
async def get():
    """
    Serve a minimal HTML client for manual interaction.
    """
    return HTML_CLIENT

@router.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint that broadcasts any received message to all connected clients.
    """
    try:
        await manager.connect(websocket)
        while True:
            data = await websocket.receive_text()
            logger.info(f"Received message from {websocket.client}: {data}")
            await manager.broadcast(data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"Client left the chat")
    except Exception as exc:
        logger.exception(f"Unexpected error: {exc}")
        manager.disconnect(websocket)
        await websocket.close(code=1011)