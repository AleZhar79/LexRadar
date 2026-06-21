"""Telegram-бот: обработка команд и реакций пользователя.

Запуск: `python -m app.bot.main` (в docker-compose сервис `bot`).
"""
from __future__ import annotations

import asyncio

from app.core.config import settings
from app.core.logging import logger


async def run() -> None:
    if not settings.telegram_bot_token:
        logger.warning("TELEGRAM_BOT_TOKEN не задан — бот не стартует, спим")
        while True:
            await asyncio.sleep(3600)

    from aiogram import Bot, Dispatcher, F
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    from aiogram.filters import Command
    from aiogram.types import Message

    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    @dp.message(Command("start"))
    async def cmd_start(message: Message) -> None:
        await message.answer(
            "👋 LexRadar на связи. Дайджест приходит раз в день в "
            f"{settings.digest_cron_hour:02d}:{settings.digest_cron_minute:02d} "
            f"({settings.app_timezone})."
        )

    @dp.message(Command("ping"))
    async def cmd_ping(message: Message) -> None:
        await message.answer("pong")

    @dp.message(Command("digest"))
    async def cmd_digest(message: Message) -> None:
        from app.bot.digest import build_and_send_digest

        n = await build_and_send_digest()
        await message.answer(f"Готово. Отправлено: {n}.")

    @dp.message(F.text)
    async def fallback(message: Message) -> None:
        await message.answer("Доступно: /start, /ping, /digest")

    logger.info("Bot polling started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run())
