"""Настройки приложения, читаются из .env через pydantic-settings."""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # App
    app_env: str = "development"
    app_debug: bool = True
    app_timezone: str = "Europe/Moscow"
    secret_key: str = "change-me"

    # Database
    database_url: str = (
        "postgresql+asyncpg://lexradar:lexradar@postgres:5432/lexradar"
    )
    database_url_sync: str = (
        "postgresql+psycopg2://lexradar:lexradar@postgres:5432/lexradar"
    )

    # Redis / Celery
    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "amqp://lexradar:lexradar@rabbitmq:5672//"
    celery_result_backend: str = "redis://redis:6379/1"

    # Telegram bot
    telegram_bot_token: str = ""
    telegram_digest_chat_id: str = ""
    telegram_owner_user_id: str = ""

    # Telethon
    telethon_api_id: str = ""
    telethon_api_hash: str = ""
    telethon_session_name: str = "lexradar"
    telethon_channels: str = ""

    # Sources
    hh_user_agent: str = "LexRadar/0.1"
    superjob_secret_key: str = ""
    trudvsem_base_url: str = "http://opendata.trudvsem.ru/api/v1"

    # LLM
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_key: str = ""
    llm_base_url: str = ""

    # Schedule
    digest_cron_hour: int = 20
    digest_cron_minute: int = 0

    # Filters
    user_home_cities: str = "Санкт-Петербург,Ленинградская область"
    user_resume_path: str = "/app/docs/resume.txt"
    min_score_for_digest: int = 60

    @property
    def home_cities_list(self) -> List[str]:
        return [c.strip() for c in self.user_home_cities.split(",") if c.strip()]

    @property
    def telethon_channels_list(self) -> List[str]:
        return [c.strip() for c in self.telethon_channels.split(",") if c.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
