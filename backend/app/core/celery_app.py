"""
ImmuCore Celery Application
---------------------------
Celery application configuration for ImmuCore.
Uses Redis as the message broker and result backend.
"""

import os

from celery import Celery

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "immucore",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_hijack_root_logger=False,
)

# Auto-discover tasks in the 'tasks' module
celery_app.autodiscover_tasks(["backend.app.core"])
