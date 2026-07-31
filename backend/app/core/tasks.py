"""
ImmuCore Celery Tasks
---------------------
Celery tasks for asynchronous data ingestion.

These tasks are dispatched by the API and report progress that can be
streamed to the frontend via the WebSocket /ws/progress endpoint.
"""

import json
import os
import tempfile

from backend.app.core.celery_app import celery_app
from backend.app.core.models import init_db

# In-memory progress store (simple dict; swap for Redis pub/sub in production)
_progress_store: dict[str, dict] = {}


def get_progress(task_id: str) -> dict:
    """Retrieve current progress for a task."""
    return _progress_store.get(task_id, {"status": "unknown"})


@celery_app.task(bind=True, name="ingest_apple_health")
def ingest_apple_health(self, zip_path: str):
    """
    Async task: parse an Apple Health Export.zip and ingest into SQLite.
    Reports progress via self.update_state and the in-memory store.
    """
    init_db()
    task_id = self.request.id or "unknown"
    _progress_store[task_id] = {"status": "STARTED", "progress": 0}

    try:
        self.update_state(state="PROGRESS", meta={"progress": 10, "step": "Unzipping"})
        _progress_store[task_id] = {
            "status": "PROGRESS",
            "progress": 10,
            "step": "Unzipping",
        }

        from backend.app.connectors.apple.parser import unzip_and_parse

        extract_dir = tempfile.mkdtemp(prefix="ohos_apple_")
        self.update_state(
            state="PROGRESS", meta={"progress": 30, "step": "Parsing XML"}
        )
        _progress_store[task_id] = {
            "status": "PROGRESS",
            "progress": 30,
            "step": "Parsing XML",
        }

        counts = unzip_and_parse(zip_path, extract_dir)

        self.update_state(state="PROGRESS", meta={"progress": 90, "step": "Finalising"})
        _progress_store[task_id] = {
            "status": "PROGRESS",
            "progress": 90,
            "step": "Finalising",
        }

        result = {"status": "SUCCESS", "progress": 100, "counts": counts}
        _progress_store[task_id] = result
        return result

    except Exception as exc:
        _progress_store[task_id] = {"status": "FAILURE", "error": str(exc)}
        raise


@celery_app.task(bind=True, name="ingest_garmin_fit")
def ingest_garmin_fit(self, fit_path: str):
    """Async task: parse a Garmin .fit file."""
    init_db()
    task_id = self.request.id or "unknown"
    _progress_store[task_id] = {"status": "STARTED", "progress": 0}

    try:
        self.update_state(
            state="PROGRESS", meta={"progress": 20, "step": "Parsing FIT"}
        )
        _progress_store[task_id] = {
            "status": "PROGRESS",
            "progress": 20,
            "step": "Parsing FIT",
        }

        from backend.app.connectors.garmin.parser import parse_fit_file

        counts = parse_fit_file(fit_path)

        result = {"status": "SUCCESS", "progress": 100, "counts": counts}
        _progress_store[task_id] = result
        return result

    except Exception as exc:
        _progress_store[task_id] = {"status": "FAILURE", "error": str(exc)}
        raise


@celery_app.task(bind=True, name="ingest_garmin_json")
def ingest_garmin_json(self, json_path: str):
    """Async task: parse a Garmin Connect JSON export."""
    init_db()
    task_id = self.request.id or "unknown"
    _progress_store[task_id] = {"status": "STARTED", "progress": 0}

    try:
        self.update_state(
            state="PROGRESS", meta={"progress": 20, "step": "Parsing JSON"}
        )
        _progress_store[task_id] = {
            "status": "PROGRESS",
            "progress": 20,
            "step": "Parsing JSON",
        }

        from backend.app.connectors.garmin.parser import parse_garmin_json

        counts = parse_garmin_json(json_path)

        result = {"status": "SUCCESS", "progress": 100, "counts": counts}
        _progress_store[task_id] = result
        return result

    except Exception as exc:
        _progress_store[task_id] = {"status": "FAILURE", "error": str(exc)}
        raise
