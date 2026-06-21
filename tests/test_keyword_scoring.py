"""Минимальные тесты на keyword-фильтр и дедуп."""
from __future__ import annotations

from app.services.scoring.dedup import dedup_hash
from app.services.scoring.keyword import score_keywords
from app.services.sources.base import RawVacancy


def _make(title: str, desc: str = "", city: str = "Санкт-Петербург") -> RawVacancy:
    return RawVacancy(
        source_slug="hh",
        external_id="x",
        title=title,
        url="https://example.com",
        employer_name="ACME",
        city=city,
        description=desc,
    )


def test_keyword_strong_match() -> None:
    v = _make(
        "Ведущий юрист по земельно-имущественным отношениям",
        "Линейные объекты, публичные сервитуты, 218-ФЗ, ЗОУИТ",
    )
    res = score_keywords(v)
    assert res.has_strong is True
    assert res.score > 50


def test_keyword_no_match() -> None:
    v = _make("Юрист в магазин одежды", "Розничная торговля, кадры")
    res = score_keywords(v)
    assert res.has_strong is False


def test_dedup_stable() -> None:
    a = _make("Юрист", "Описание", city="СПб")
    b = _make("Юрист", "Описание", city="СПб")
    assert dedup_hash(a) == dedup_hash(b)
