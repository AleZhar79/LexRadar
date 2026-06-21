"""Celery приложение и расписание Beat."""
from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "lexradar",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    timezone=settings.app_timezone,
    enable_utc=False,
    task_default_queue="default",
    task_routes={
        "app.workers.tasks.collect_sources": {"queue": "sources"},
        "app.workers.tasks.score_pending": {"queue": "scoring"},
        "app.workers.tasks.send_daily_digest": {"queue": "digest"},
    },
    beat_schedule={
        "collect-every-3h": {
            "task": "app.workers.tasks.collect_sources",
            "schedule": crontab(minute=0, hour="*/3"),
        },
        "send-daily-digest": {
            "task": "app.workers.tasks.send_daily_digest",
            "schedule": crontab(
                hour=settings.digest_cron_hour, minute=settings.digest_cron_minute
            ),
        },
    },
)
