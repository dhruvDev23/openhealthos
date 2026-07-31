"""
ImmuCore FastAPI Server
-----------------------
Main entry point for the FastAPI application, providing the core endpoints
and WebSocket connections for real-time progress updates.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.models import init_db

app = FastAPI(
    title="ImmuCore",
    description="Privacy focused personal health operating system.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Lifecycle – create tables on startup
# ---------------------------------------------------------------------------
@app.on_event("startup")
def on_startup():
    init_db()


# ---------------------------------------------------------------------------
# Core endpoints
# ---------------------------------------------------------------------------
@app.get("/health")
def health_check():
    return {"status": "healthy", "app": "ImmuCore", "database": "connected"}


@app.get("/")
def read_root():
    return {"message": "Welcome to ImmuCore! Your FastAPI server is running perfectly."}


# ---------------------------------------------------------------------------
# WebSocket – real-time ingestion progress
# ---------------------------------------------------------------------------
class ConnectionManager:
    """Manage active WebSocket connections for progress updates."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass


ws_manager = ConnectionManager()


@app.websocket("/ws/progress")
async def websocket_progress(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back for keep-alive; real progress is pushed by tasks
            await websocket.send_json({"type": "ack", "data": data})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
