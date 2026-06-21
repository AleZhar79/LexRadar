"""Вторая ступень — семантический скоринг через LLM.

На вход — резюме (один раз вшито) + текст вакансии. На выходе — JSON со
score 0..100, reasons и red_flags. Используется только для вакансий, прошедших
первую ступень.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from app.core.config import settings
from app.core.logging import logger
from app.services.sources.base import RawVacancy


@dataclass
class LLMResult:
    score: float
    reasons: List[str]
    red_flags: List[str]
    salary_fit: Optional[bool] = None


SYSTEM_PROMPT = """Ты — помощник по подбору вакансий для юриста с узким профилем
(земельно-имущественные отношения, линейные объекты: газопроводы, ЛЭП, дороги,
ж/д; ЗОУИТ, публичные сервитуты, 218-ФЗ, 44-ФЗ, кадастровый учёт). Оцени, насколько
вакансия подходит под резюме. Верни СТРОГО JSON со схемой:
{"score": <int 0..100>, "reasons": [str, ...], "red_flags": [str, ...],
 "salary_fit": <bool|null>}.
Поле salary_fit = true, если зарплата >= 200000 руб./мес. (или диапазон покрывает),
false если ниже, null если не указана.
"""


def _read_resume() -> str:
    path = Path(settings.user_resume_path)
    if path.exists():
        return path.read_text(encoding="utf-8")[:8000]
    return "[Резюме не загружено]"


async def score_with_llm(v: RawVacancy) -> LLMResult:
    """Если LLM-ключ не задан — возвращаем «нейтральный» результат и логируем."""
    if not settings.llm_api_key:
        logger.debug("LLM_API_KEY не задан, пропускаем LLM-скоринг")
        return LLMResult(score=0.0, reasons=[], red_flags=[], salary_fit=None)

    # Импорт здесь, чтобы пакет openai не требовался без ключа
    from openai import AsyncOpenAI  # type: ignore

    client = AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url or None,
    )

    resume = _read_resume()
    user_prompt = (
        f"=== РЕЗЮМЕ ===\n{resume}\n\n"
        f"=== ВАКАНСИЯ ===\nНазвание: {v.title}\n"
        f"Работодатель: {v.employer_name}\nГород: {v.city}\n"
        f"Зарплата: {v.salary_from}-{v.salary_to} {v.salary_currency}\n"
        f"Формат: {v.work_format}\n\n"
        f"Описание:\n{(v.description or '')[:4000]}\n"
    )

    try:
        resp = await client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.1,
        )
        raw = resp.choices[0].message.content or "{}"
        data = json.loads(raw)
        return LLMResult(
            score=float(data.get("score", 0)),
            reasons=list(data.get("reasons", []))[:5],
            red_flags=list(data.get("red_flags", []))[:5],
            salary_fit=data.get("salary_fit"),
        )
    except Exception as exc:  # pragma: no cover
        logger.warning(f"LLM scoring failed: {exc!r}")
        return LLMResult(score=0.0, reasons=[], red_flags=[], salary_fit=None)
