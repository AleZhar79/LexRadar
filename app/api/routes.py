"""HTTP-эндпоинты FastAPI."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_async_session
from app.models import Vacancy

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@router.get("/stats")
async def stats(session: AsyncSession = Depends(get_async_session)) -> dict:
    total = (await session.execute(select(func.count(Vacancy.id)))).scalar_one()
    sent = (
        await session.execute(
            select(func.count(Vacancy.id)).where(Vacancy.is_sent.is_(True))
        )
    ).scalar_one()
    return {"vacancies_total": total, "vacancies_sent": sent}


@router.get("/vacancies/top")
async def top_vacancies(
    limit: int = 20,
    session: AsyncSession = Depends(get_async_session),
) -> list[dict]:
    stmt = (
        select(Vacancy)
        .where(Vacancy.is_duplicate_of.is_(None))
        .order_by(Vacancy.final_score.desc().nulls_last())
        .limit(limit)
    )
    rows = (await session.execute(stmt)).scalars().all()
    return [
        {
            "id": v.id,
            "title": v.title,
            "employer": v.employer.name if v.employer else None,
            "city": v.city,
            "score": v.final_score,
            "url": v.url,
        }
        for v in rows
    ]


@router.post("/tasks/collect")
async def trigger_collect() -> dict:
    from app.workers.tasks import collect_sources

    task = collect_sources.delay()
    return {"task_id": task.id}


@router.post("/tasks/digest")
async def trigger_digest() -> dict:
    from app.workers.tasks import send_daily_digest

    task = send_daily_digest.delay()
    return {"task_id": task.id}
