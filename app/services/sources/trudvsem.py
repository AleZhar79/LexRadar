"""Trudvsem (Работа России) — открытый госпортал.

Документация: http://opendata.trudvsem.ru/
"""
from __future__ import annotations

from typing import AsyncIterator

from app.core.logging import logger
from app.services.sources.base import BaseSource, RawVacancy


class TrudvsemSource(BaseSource):
    slug = "trudvsem"

    async def fetch(self) -> AsyncIterator[RawVacancy]:
        # TODO: GET {base_url}/vacancies?text=...&offset=...&limit=...
        logger.info("Trudvsem: заготовка коннектора, реализация — на этапе 5–6")
        if False:  # pragma: no cover
            yield  # type: ignore
