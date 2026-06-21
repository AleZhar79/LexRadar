"""Первая ступень — быстрый текстовый фильтр на ключевых словах + локационные веса."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from app.core.config import settings
from app.core.filters import (
    ALL_GROUPS,
    CONTEXT_POSITIVE,
    NEGATIVE,
    POSITION_POSITIVE,
    STRONG_POSITIVE,
)
from app.services.sources.base import RawVacancy


@dataclass
class KeywordResult:
    score: float
    has_strong: bool
    matched: List[str]
    red_flags: List[str]


def location_weight(city: str | None) -> float:
    if not city:
        return 1.0
    lowered = city.lower()
    if any(h.lower() in lowered for h in settings.home_cities_list):
        return 1.5
    if "москв" in lowered:
        return 1.2
    if "вахт" in lowered:
        return 0.7
    return 1.0


def score_keywords(v: RawVacancy) -> KeywordResult:
    """Возвращает суммарный балл и причины. Если has_strong=False → отбрасываем."""
    text = " ".join(filter(None, [v.title or "", v.description or ""]))
    matched: List[str] = []
    red_flags: List[str] = []
    score = 0.0
    has_strong = False

    for group in ALL_GROUPS:
        for pat in group.compile():
            if pat.search(text):
                score += group.weight
                if group is NEGATIVE:
                    red_flags.append(pat.pattern)
                else:
                    matched.append(pat.pattern)
                if group is STRONG_POSITIVE:
                    has_strong = True

    # Бонус, если в названии должности — наш ключ
    title_text = (v.title or "").lower()
    for pat in POSITION_POSITIVE.compile():
        if pat.search(title_text):
            score += 1.0

    # Бонус за контекст уже учтён в цикле выше, добавим лёгкий буст за множественность
    score += min(len(matched), 5) * 0.2  # type: ignore[arg-type]
    _ = CONTEXT_POSITIVE  # подавляем "unused" линтер

    score *= location_weight(v.city)

    # Нормализуем в шкалу 0..100 (эмпирически)
    score_100 = max(0.0, min(100.0, score * 8))

    return KeywordResult(
        score=score_100,
        has_strong=has_strong,
        matched=matched,
        red_flags=red_flags,
    )
