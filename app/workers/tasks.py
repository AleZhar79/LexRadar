"""Celery-задачи: сбор источников и отправка дайджеста."""
from __future__ import annotations

import asyncio

from app.core.logging import logger
from app.db.session import AsyncSessionLocal
from app.services.pipeline import collect_all
from app.services.sources.registry import SOURCE_REGISTRY
from app.workers.celery_app import celery_app


async def _collect_all_async() -> int:
    sources = [cls() for cls in SOURCE_REGISTRY.values()]
    async with AsyncSessionLocal() as session:
        return await collect_all(session, sources)


@celery_app.task(name="app.workers.tasks.collect_sources")
def collect_sources() -> int:
    """Запустить сбор всех активных источников."""
    logger.info("collect_sources: start")
    n = asyncio.run(_collect_all_async())
    logger.info(f"collect_sources: done, +{n} new")
    return n


@celery_app.task(name="app.workers.tasks.score_pending")
def score_pending() -> int:
    """Отдельный обход для LLM-скоринга вакансий, которые ещё без llm_score."""
    # На MVP скоринг живёт внутри pipeline, поэтому здесь — заглушка.
    return 0


@celery_app.task(name="app.workers.tasks.send_daily_digest")
def send_daily_digest() -> int:
    """Сформировать и отправить дайджест в Telegram."""
    from app.bot.digest import build_and_send_digest

    logger.info("send_daily_digest: start")
    n = asyncio.run(build_and_send_digest())
    logger.info(f"send_daily_digest: sent {n} items")
    return n
