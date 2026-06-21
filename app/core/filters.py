"""Ключевые слова и регулярные выражения для первого фильтра.

Сделано под профиль: юрист по земельно-имущественным отношениям и линейным
объектам (газопроводы, ЛЭП, дороги, ж/д, ЗОУИТ, публичные сервитуты).
Меняется без перезапуска через админку / БД (см. app/models/keyword.py).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class KeywordGroup:
    """Группа ключевых слов с весом и режимом (regex / substring)."""

    name: str
    patterns: List[str] = field(default_factory=list)
    weight: float = 1.0
    is_regex: bool = True

    def compile(self) -> List[re.Pattern]:
        flags = re.IGNORECASE | re.UNICODE
        if self.is_regex:
            return [re.compile(p, flags) for p in self.patterns]
        return [re.compile(re.escape(p), flags) for p in self.patterns]


# === Сильные плюсы (хотя бы одно совпадение обязательно) ===
STRONG_POSITIVE = KeywordGroup(
    name="strong_positive",
    weight=3.0,
    patterns=[
        r"земельно[- ]?имуществен",
        r"линейн\w+ объект",
        r"публичн\w+ сервитут",
        r"\bЗОУИТ\b",
        r"\bВРИ\b",
        r"изъят\w+ для государствен",
        r"кадастров\w+ учёт",
        r"кадастров\w+ учет",
        r"218[- ]?ФЗ",
        r"градостроительн",
        r"\bППТ\b",
        r"\bПМТ\b",
        r"\bГПЗУ\b",
        r"\bПЗЗ\b",
        r"инфраструктурн\w+ проект",
        r"размещени\w+ объект",
        r"оформлени\w+ прав на недвижим",
    ],
)

# === Контекстные плюсы (повышают релевантность, но сами по себе не пропускают) ===
CONTEXT_POSITIVE = KeywordGroup(
    name="context_positive",
    weight=1.0,
    patterns=[
        r"газопровод",
        r"нефтепровод",
        r"\bЛЭП\b",
        r"\bВЛ[- ]?\d*",
        r"автомобильн\w+ дорог",
        r"железн\w+ дорог",
        r"трамвайн",
        r"водовод",
        r"\bГРС\b",
        r"\bГРП\b",
        r"\bАЗС\b",
        r"нефтебаз",
        r"44[- ]?ФЗ",
        r"госзакуп",
        r"госконтракт",
    ],
)

# === Должность ===
POSITION_POSITIVE = KeywordGroup(
    name="position",
    weight=1.5,
    patterns=[
        r"\bюрист\b",
        r"юрисконсульт",
        r"начальник юридическо",
        r"руководител\w+ направлени",
        r"ведущ\w+ специалист",
        r"главн\w+ специалист",
        r"руководител\w+ проект",
    ],
)

# === Минусы — исключаем как нерелевантные ===
NEGATIVE = KeywordGroup(
    name="negative",
    weight=-5.0,
    patterns=[
        r"юрист по банкротству",
        r"семейн\w+ право",
        r"уголовн\w+ право",
        r"налоговый консультант",
        r"банковский комплаенс",
        r"\bM&A\b",
        r"корпоративный юрист",
    ],
)

ALL_GROUPS: List[KeywordGroup] = [
    STRONG_POSITIVE,
    CONTEXT_POSITIVE,
    POSITION_POSITIVE,
    NEGATIVE,
]
