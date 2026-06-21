"""Базовый класс источника вакансий."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import AsyncIterator, Optional


@dataclass
class RawVacancy:
    """Унифицированное представление вакансии до сохранения в БД."""

    source_slug: str
    external_id: str
    title: str
    url: str
    employer_name: str
    employer_external_id: Optional[str] = None
    city: Optional[str] = None
    region: Optional[str] = None
    work_format: Optional[str] = None
    salary_from: Optional[int] = None
    salary_to: Optional[int] = None
    salary_currency: Optional[str] = None
    salary_gross: Optional[bool] = None
    description: Optional[str] = None
    published_at: Optional[datetime] = None
    raw_payload: Optional[str] = None


class BaseSource(ABC):
    """Каждый источник реализует асинхронный итератор по свежим вакансиям."""

    slug: str = ""

    @abstractmethod
    async def fetch(self) -> AsyncIterator[RawVacancy]:  # pragma: no cover
        ...
