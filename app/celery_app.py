"""
Celery configuration for async job processing
"""
from celery import Celery
from app.config import settings

celery_app = Celery(
    "rpa_automation",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=7200,  # 2 hours max
    task_soft_time_limit=3600,  # 1 hour soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
)

