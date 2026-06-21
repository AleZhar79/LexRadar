# Архитектура LexRadar

См. README — это рабочий конспект, который пополняется по мере разработки.

## Слои

1. **Источники (`app/services/sources/`)** — каждый класс знает, как достать
   список свежих вакансий из своего источника и привести их к `RawVacancy`.
2. **Скоринг (`app/services/scoring/`)** — keyword-фильтр и LLM-фильтр.
3. **Пайплайн (`app/services/pipeline.py`)** — оркестрация: дедуп, запись в БД.
4. **Celery (`app/workers/`)** — планировщик и фоновые задачи.
5. **Бот (`app/bot/`)** — Telegram-интерфейс, дайджест и реакции.
6. **API (`app/api/`)** — служебные ручки, в т. ч. ручной запуск задач.

## Что обязательно дописать перед запуском

- ENV: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_DIGEST_CHAT_ID`, `SUPERJOB_SECRET_KEY`,
  `TELETHON_API_ID`, `TELETHON_API_HASH`, `LLM_API_KEY`.
- `docs/resume.txt` — реальное резюме.
- `alembic revision --autogenerate -m "init"` — создать первую миграцию по моделям.
- При желании — список целевых работодателей в `Employer.is_priority=True`.
