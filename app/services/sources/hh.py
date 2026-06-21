"""Коннектор к hh.ru.

Документация API: https://github.com/hhru/api
Эндпоинт поиска: GET https://api.hh.ru/vacancies

Без авторизации работает, но лучше представляться через User-Agent.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import AsyncIterator, Dict, List, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logging import logger
from app.services.sources.base import BaseSource, RawVacancy

HH_API = "https://api.hh.ru/vacancies"

# Поисковые запросы, которые мы посылаем в hh. Каждый = одна "корзина".
# Меняется без выкладки: можно вынести в БД позже.
DEFAULT_QUERIES: List[Dict] = [
    {
        "text": "юрист земельно-имущественные отношения",
        "search_field": "name",
    },
    {"text": "юрист линейные объекты"},
    {"text": "юрист публичный сервитут"},
    {"text": "юрисконсульт ЗОУИТ"},
    {"text": "юрист 218-ФЗ кадастр"},
    {"text": "юрист инфраструктурные проекты"},
]

# Регионы: 1 = Москва, 2 = Санкт-Петербург, 113 = Россия (вся).
DEFAULT_AREAS: List[int] = [113]


class HHSource(BaseSource):
    slug = "hh"

    def __init__(
        self,
        queries: Optional[List[Dict]] = None,
        areas: Optional[List[int]] = None,
        per_page: int = 50,
        max_pages: int = 4,
    ) -> None:
        self.queries = queries or DEFAULT_QUERIES
        self.areas = areas or DEFAULT_AREAS
        self.per_page = per_page
        self.max_pages = max_pages

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def _get(self, client: httpx.AsyncClient, params: Dict) -> Dict:
        resp = await client.get(HH_API, params=params, timeout=20.0)
        resp.raise_for_status()
        return resp.json()

    async def fetch(self) -> AsyncIterator[RawVacancy]:
        headers = {"User-Agent": settings.hh_user_agent}
        async with httpx.AsyncClient(headers=headers) as client:
            for area in self.areas:
                for query in self.queries:
                    for page in range(self.max_pages):
                        params = {
                            **query,
                            "area": area,
                            "per_page": self.per_page,
                            "page": page,
                            "order_by": "publication_time",
                            "period": 1,  # за сутки
                        }
                        try:
                            data = await self._get(client, params)
                        except Exception as exc:  # pragma: no cover
                            logger.warning(
                                f"hh.ru error on {params!r}: {exc!r}; stop pagination"
                            )
                            break

                        items = data.get("items", [])
                        if not items:
                            break

                        for item in items:
                            yield self._normalize(item)

                        if page + 1 >= data.get("pages", 0):
                            break

    @staticmethod
    def _normalize(item: Dict) -> RawVacancy:
        salary = item.get("salary") or {}
        area = item.get("area") or {}
        employer = item.get("employer") or {}
        snippet = item.get("snippet") or {}
        description = " ".join(
            filter(None, [snippet.get("requirement"), snippet.get("responsibility")])
        )

        published_at_str = item.get("published_at")
        published_at: Optional[datetime] = None
        if published_at_str:
            try:
                published_at = datetime.fromisoformat(
                    published_at_str.replace("Z", "+00:00")
                ).astimezone(timezone.utc)
            except ValueError:
                published_at = None

        schedule = (item.get("schedule") or {}).get("id")  # remote / fullDay / ...
        return RawVacancy(
            source_slug="hh",
            external_id=str(item["id"]),
            title=item.get("name", ""),
            url=item.get("alternate_url", ""),
            employer_name=employer.get("name") or "",
            employer_external_id=str(employer.get("id")) if employer.get("id") else None,
            city=area.get("name"),
            region=area.get("name"),
            work_format=schedule,
            salary_from=salary.get("from"),
            salary_to=salary.get("to"),
            salary_currency=salary.get("currency"),
            salary_gross=salary.get("gross"),
            description=description or None,
            published_at=published_at,
            raw_payload=json.dumps(item, ensure_ascii=False),
        )
