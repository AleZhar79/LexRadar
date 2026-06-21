"""Пайплайн: сбор → нормализация → дедуп → keyword-фильтр → LLM-скоринг → запись в БД."""
from __future__ import annotations

import json
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import logger
from app.models import Employer, Source, Vacancy
from app.services.scoring.dedup import dedup_hash
from app.services.scoring.keyword import score_keywords
from app.services.scoring.llm import score_with_llm
from app.services.sources.base import BaseSource, RawVacancy


async def _get_or_create_source(session: AsyncSession, slug: str) -> Source:
    res = await session.execute(select(Source).where(Source.slug == slug))
    src = res.scalar_one_or_none()
    if src:
        return src
    from app.models.source import SourceKind

    src = Source(slug=slug, name=slug, kind=SourceKind.api)
    session.add(src)
    await session.flush()
    return src


async def _get_or_create_employer(
    session: AsyncSession, name: str, external_id: str | None
) -> Employer:
    if external_id:
        res = await session.execute(
            select(Employer).where(Employer.external_id == external_id)
        )
        emp = res.scalar_one_or_none()
        if emp:
            return emp
    res = await session.execute(select(Employer).where(Employer.name == name))
    emp = res.scalar_one_or_none()
    if emp:
        if external_id and not emp.external_id:
            emp.external_id = external_id
        return emp
    emp = Employer(name=name or "Unknown", external_id=external_id)
    session.add(emp)
    await session.flush()
    return emp


async def process_source(session: AsyncSession, source: BaseSource) -> int:
    """Возвращает количество новых вакансий, добавленных в БД."""
    src_db = await _get_or_create_source(session, source.slug)
    count_new = 0
    async for raw in source.fetch():
        try:
            n = await _process_one(session, src_db, raw)
            count_new += n
        except Exception as exc:  # pragma: no cover
            logger.exception(f"process_one failed: {exc!r}")
    await session.commit()
    return count_new


async def _process_one(
    session: AsyncSession, src_db: Source, raw: RawVacancy
) -> int:
    # 1. Дубль по (source, external_id)?
    res = await session.execute(
        select(Vacancy).where(
            Vacancy.source_id == src_db.id, Vacancy.external_id == raw.external_id
        )
    )
    if res.scalar_one_or_none():
        return 0

    # 2. Keyword-фильтр (1-я ступень)
    kw = score_keywords(raw)
    if not kw.has_strong:
        return 0  # отбрасываем, даже не сохраняем

    # 3. Дедуп по hash в БД
    h = dedup_hash(raw)
    res = await session.execute(select(Vacancy).where(Vacancy.dedup_hash == h))
    twin = res.scalar_one_or_none()

    # 4. Работодатель
    employer = await _get_or_create_employer(
        session, raw.employer_name, raw.employer_external_id
    )

    # 5. LLM-скоринг (только если ключ задан, иначе вернёт 0 и не повлияет)
    llm = await score_with_llm(raw)
    final_score = max(kw.score, llm.score) if llm.score else kw.score

    vacancy = Vacancy(
        source_id=src_db.id,
        external_id=raw.external_id,
        employer_id=employer.id,
        title=raw.title,
        url=raw.url,
        city=raw.city,
        region=raw.region,
        work_format=raw.work_format,
        salary_from=raw.salary_from,
        salary_to=raw.salary_to,
        salary_currency=raw.salary_currency,
        salary_gross=raw.salary_gross,
        description=raw.description,
        raw_payload=raw.raw_payload,
        published_at=raw.published_at,
        dedup_hash=h,
        keyword_score=kw.score,
        llm_score=llm.score or None,
        final_score=final_score,
        score_reasons=json.dumps(
            (kw.matched or []) + (llm.reasons or []), ensure_ascii=False
        ),
        score_red_flags=json.dumps(
            (kw.red_flags or []) + (llm.red_flags or []), ensure_ascii=False
        ),
        is_duplicate_of=twin.id if twin else None,
    )
    session.add(vacancy)
    return 1


async def collect_all(session: AsyncSession, sources: Iterable[BaseSource]) -> int:
    total = 0
    for src in sources:
        n = await process_source(session, src)
        logger.info(f"Source {src.slug}: +{n} new vacancies")
        total += n
    return total
