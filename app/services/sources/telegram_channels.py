"""Чтение Telegram-каналов с вакансиями через Telethon.

Часто закрытые позиции «по знакомству» всплывают именно тут.
"""
from __future__ import annotations

from typing import AsyncIterator

from app.core.config import settings
from app.core.logging import logger
from app.services.sources.base import BaseSource, RawVacancy


class TelegramChannelsSource(BaseSource):
    slug = "tg_channels"

    async def fetch(self) -> AsyncIterator[RawVacancy]:
        if not (settings.telethon_api_id and settings.telethon_api_hash):
            logger.info("Telethon: api_id/api_hash не заданы — пропускаем источник")
            return
        # TODO: подключиться через Telethon, прочитать N последних сообщений из
        # каналов settings.telethon_channels_list, нормализовать в RawVacancy.
        if False:  # pragma: no cover
            yield  # type: ignore
