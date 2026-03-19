import os
import asyncio
import redis.asyncio as redis
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()

# Redis Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                # Handle stale connections
                pass


manager = ConnectionManager()


@app.on_event("startup")
async def startup_event():
    # Start the background task to listen to Redis
    asyncio.create_task(listen_to_redis())


async def listen_to_redis():
    """Listens to the Redis channel and broadcasts to all WebSockets."""
    r = redis.from_url(REDIS_URL, decode_responses=True)
    pubsub = r.pubsub()
    await pubsub.subscribe("sentinel_live_updates")

    async for message in pubsub.listen():
        if message["type"] == "message":
            await manager.broadcast(message["data"])


@app.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection open, wait for any client message (or just pong)
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
