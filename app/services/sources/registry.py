"""Реестр доступных источников."""
from __future__ import annotations

from typing import Dict, Type

from app.services.sources.base import BaseSource
from app.services.sources.hh import HHSource
from app.services.sources.superjob import SuperJobSource
from app.services.sources.telegram_channels import TelegramChannelsSource
from app.services.sources.trudvsem import TrudvsemSource

SOURCE_REGISTRY: Dict[str, Type[BaseSource]] = {
    HHSource.slug: HHSource,
    SuperJobSource.slug: SuperJobSource,
    TrudvsemSource.slug: TrudvsemSource,
    TelegramChannelsSource.slug: TelegramChannelsSource,
}
