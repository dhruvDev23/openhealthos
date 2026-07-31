from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from backend.app.worker import parse_file_in_background, celery_app
import asyncio 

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


@app.post("/upload")
def upload_files(file_path: str):
    task = parse_file_in_background.delay(file_path)

    return {
        "message": "Processing data in background.",
        "task_id": task.id
    }


@app.websocket("/ws/progress/{task_id}")
async def progress_tracker(websocket: WebSocket, task_id: str):
    # Accept the incoming connection from the browser
    await websocket.accept()
    
    # Poll Celery for the task status
    while True:
        task = celery_app.AsyncResult(task_id)
        
        if task.state == 'PENDING':
            await websocket.send_text("Task is pending/waiting in the queue...")
        elif task.state == 'PROGRESS':
            # task.info contains the metadata we sent in self.update_state()
            await websocket.send_text(task.info.get('message', 'Parsing in progress...'))
        elif task.state == 'SUCCESS':
            await websocket.send_text("Parsing is 100% complete!")
            break
        elif task.state == 'FAILURE':
            await websocket.send_text(f"Task Failed: {str(task.info)}")
            break
            
        await asyncio.sleep(0.5)
        
    # Close the connection once the task is done
    await websocket.close()
