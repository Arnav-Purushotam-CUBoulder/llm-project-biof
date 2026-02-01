from biof_api.core.config import get_settings
from celery import Celery

settings = get_settings()

celery_app = Celery(
    "biof_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["biof_worker.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
