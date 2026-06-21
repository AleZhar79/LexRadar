"""Точка входа FastAPI."""
from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings

app = FastAPI(
    title="LexRadar API",
    version="0.1.0",
    description="Персональный агрегатор вакансий с ежедневным AI-дайджестом",
    debug=settings.app_debug,
)

app.include_router(router)


@app.get("/")
async def root() -> dict:
    return {"app": "LexRadar", "docs": "/docs"}
