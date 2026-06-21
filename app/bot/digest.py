"""Сборка и отправка ежедневного дайджеста в Telegram-канал."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import List

from sqlalchemy import select, update

from app.core.config import settings
from app.core.logging import logger
from app.db.session import AsyncSessionLocal
from app.models import Vacancy


def _format_salary(v: Vacancy) -> str:
    if not (v.salary_from or v.salary_to):
        return "💰 не указана"
    cur = v.salary_currency or "RUR"
    if v.salary_from and v.salary_to:
        return f"💰 {v.salary_from:,}–{v.salary_to:,} {cur}".replace(",", " ")
    if v.salary_from:
        return f"💰 от {v.salary_from:,} {cur}".replace(",", " ")
    return f"💰 до {v.salary_to:,} {cur}".replace(",", " ")


def _format_vacancy(idx: int, v: Vacancy) -> str:
    employer = v.employer.name if v.employer else "—"
    city = v.city or "—"
    fmt = f" · {v.work_format}" if v.work_format else ""
    score = int(v.final_score or 0)
    reasons: List[str] = []
    try:
        reasons = json.loads(v.score_reasons or "[]")[:3]
    except Exception:
        pass
    reasons_str = ("✅ " + ", ".join(reasons)) if reasons else ""
    return (
        f"<b>{idx}. {v.title}</b> · <b>{score}%</b>\n"
        f"🏢 {employer} · 📍 {city}{fmt} · {_format_salary(v)}\n"
        f"{reasons_str}\n"
        f"🔗 <a href=\"{v.url}\">Открыть</a>"
    )


async def build_and_send_digest() -> int:
    """Возвращает число отправленных вакансий."""
    if not settings.telegram_bot_token or not settings.telegram_digest_chat_id:
        logger.warning("Telegram bot token/chat_id не заданы — дайджест не отправляется")
        return 0

    from aiogram import Bot
    from aiogram.enums import ParseMode
    from aiogram.client.default import DefaultBotProperties

    since = datetime.now(timezone.utc) - timedelta(days=1)

    async with AsyncSessionLocal() as session:
        stmt = (
            select(Vacancy)
            .where(
                Vacancy.is_sent.is_(False),
                Vacancy.is_duplicate_of.is_(None),
                Vacancy.final_score >= settings.min_score_for_digest,
                Vacancy.created_at >= since,
            )
            .order_by(Vacancy.final_score.desc())
            .limit(10)
        )
        items: List[Vacancy] = list((await session.execute(stmt)).scalars().all())

        if not items:
            logger.info("Дайджест: подходящих вакансий нет")
            return 0

        header = (
            f"🎯 <b>Дайджест LexRadar</b> · "
            f"{datetime.now().strftime('%d.%m.%Y')} · {len(items)} вакансий"
        )
        body = "\n\n".join(_format_vacancy(i + 1, v) for i, v in enumerate(items))
        text = f"{header}\n\n{body}"

        bot = Bot(
            token=settings.telegram_bot_token,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
        try:
            await bot.send_message(
                chat_id=settings.telegram_digest_chat_id,
                text=text,
                disable_web_page_preview=True,
            )
            await session.execute(
                update(Vacancy)
                .where(Vacancy.id.in_([v.id for v in items]))
                .values(is_sent=True)
            )
            await session.commit()
        finally:
            await bot.session.close()

        return len(items)
