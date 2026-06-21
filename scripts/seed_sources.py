"""Заполнить таблицу sources записями по умолчанию."""
from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models import Source
from app.models.source import SourceKind

DEFAULT_SOURCES = [
    {"slug": "hh", "name": "HeadHunter", "kind": SourceKind.api, "base_url": "https://api.hh.ru"},
    {"slug": "superjob", "name": "SuperJob", "kind": SourceKind.api, "base_url": "https://api.superjob.ru"},
    {"slug": "trudvsem", "name": "Работа России", "kind": SourceKind.api, "base_url": "http://opendata.trudvsem.ru"},
    {"slug": "tg_channels", "name": "Telegram-каналы", "kind": SourceKind.telegram, "base_url": None},
]


async def main() -> None:
    async with AsyncSessionLocal() as session:
        for s in DEFAULT_SOURCES:
            res = await session.execute(select(Source).where(Source.slug == s["slug"]))
            if res.scalar_one_or_none():
                continue
            session.add(Source(**s))
        await session.commit()
        print("OK: seed_sources done")


if __name__ == "__main__":
    asyncio.run(main())
