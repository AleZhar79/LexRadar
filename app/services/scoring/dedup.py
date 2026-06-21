"""Дедупликация вакансий: хэш по (работодатель + должность + город + первые 200 симв.)."""
from __future__ import annotations

import hashlib
import re

from app.services.sources.base import RawVacancy

_WS = re.compile(r"\s+")


def _norm(s: str | None) -> str:
    return _WS.sub(" ", (s or "")).strip().lower()


def dedup_hash(v: RawVacancy) -> str:
    base = "|".join(
        [
            _norm(v.employer_name),
            _norm(v.title),
            _norm(v.city),
            _norm((v.description or "")[:200]),
        ]
    )
    return hashlib.sha256(base.encode("utf-8")).hexdigest()
