"""SuperJob API. Требует secret_key (бесплатно по заявке).

Документация: https://api.superjob.ru/
"""
from __future__ import annotations

from typing import AsyncIterator

from app.core.config import settings
from app.core.logging import logger
from app.services.sources.base import BaseSource, RawVacancy


class SuperJobSource(BaseSource):
    slug = "superjob"

    async def fetch(self) -> AsyncIterator[RawVacancy]:
        if not settings.superjob_secret_key:
            logger.info("SuperJob: SUPERJOB_SECRET_KEY не задан — пропускаем источник")
            return
        # TODO: реализовать GET https://api.superjob.ru/2.0/vacancies/
        # с заголовком X-Api-App-Id: <secret_key>
        # Пока заглушка, чтобы интерфейс был.
        if False:  # pragma: no cover
            yield  # type: ignore
