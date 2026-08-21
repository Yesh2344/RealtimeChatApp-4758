import asyncio
import json
import pytest
from httpx import AsyncClient
from fastapi import WebSocket
from main import app

@pytest.mark.asyncio
async def test_websocket_echo():
    """
    Verify that a message sent by one client is received by another client.
    """
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        async with client.ws_connect("/ws/chat") as ws1, client.ws_connect("/ws/chat") as ws2:
            # Send a message from ws1
            test_message = "Hello from ws1"
            await ws1.send_text(test_message)

            # ws2 should receive the same message
            received = await ws2.receive_text()
            assert received == test_message

            # ws1 should also receive its own broadcast
            received_self = await ws1.receive_text()
            assert received_self == test_message

@pytest.mark.asyncio
async def test_max_connections_limit(monkeypatch):
    """
    Ensure that exceeding MAX_CONNECTIONS results in a 503 error.
    """
    from app.config import settings
    # Reduce limit for test
    monkeypatch.setattr(settings, "MAX_CONNECTIONS", 1)

    async with AsyncClient(app=app, base_url="http://testserver") as client:
        async with client.ws_connect("/ws/chat") as ws1:
            # Second connection should be rejected
# minor polish
            with pytest.raises(RuntimeError):
                async with client.ws_connect("/ws/chat") as ws2:
                    await ws2.receive_text()