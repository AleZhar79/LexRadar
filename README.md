# LexRadar

**Персональный агрегатор вакансий с ежедневным AI-дайджестом в Telegram.**

Раз в день собирает свежие вакансии с десятка источников (hh.ru, SuperJob, Trudvsem, карьерные сайты целевых работодателей, Telegram-каналы), прогоняет через многоступенчатый фильтр под профиль пользователя, ранжирует по релевантности и присылает аккуратный дайджест в личный Telegram-канал.

Текущая настройка фильтров — под юриста по земельно-имущественным отношениям и линейным объектам (газопроводы, ЛЭП, дороги, ж/д, ЗОУИТ, публичные сервитуты, 218-ФЗ, 44-ФЗ). Меняется в `app/core/filters.py` и в админке.

## Стек

- **Backend:** FastAPI (async), Pydantic v2
- **БД:** PostgreSQL + SQLAlchemy 2.x + Alembic
- **Очередь:** Celery + Celery Beat, RabbitMQ как брокер
- **Кэш:** Redis
- **Бот:** aiogram 3.x
- **Парсинг Telegram-каналов:** Telethon
- **HTTP:** httpx (async)
- **LLM-скоринг:** OpenAI-совместимый API или локальная Llama/Qwen
- **Деплой:** Docker Compose

## Архитектура

```
┌─────────────────────────────────────────────────────┐
│ Celery Beat (планировщик): запуск раз в день 19:00 │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        ▼                         ▼
┌──────────────┐         ┌──────────────────┐
│ API-коннекторы│         │ Web-парсеры      │
│ hh, SJ, Trud │         │ карьерные сайты, │
│ (async httpx)│         │ Telegram (Telethon)│
└──────┬───────┘         └────────┬─────────┘
       └────────┬─────────────────┘
                ▼
       ┌──────────────────┐
       │ Celery воркеры   │  ← RabbitMQ
       │ нормализация,    │
       │ дедупликация,    │
       │ LLM-скоринг      │
       └────────┬─────────┘
                ▼
       ┌──────────────────┐
       │ PostgreSQL       │
       │ + Redis (кэш)    │
       └────────┬─────────┘
                ▼
       ┌──────────────────┐
       │ FastAPI          │
       │ + Telegram-бот   │
       │ (aiogram)        │
       └────────┬─────────┘
                ▼
       Telegram-канал
```

## Структура репозитория

```
lexradar/
├── app/
│   ├── api/                 # FastAPI роуты
│   ├── bot/                 # Telegram-бот (aiogram)
│   ├── core/                # Конфиг, фильтры, ключевые слова
│   ├── db/                  # session, base
│   ├── models/              # SQLAlchemy модели
│   ├── schemas/             # Pydantic-схемы
│   ├── services/
│   │   ├── sources/         # коннекторы: hh, superjob, trudvsem, ...
│   │   └── scoring/         # ключевой фильтр + LLM-скоринг
│   ├── workers/             # Celery задачи и Beat-расписание
│   └── utils/
├── alembic/                 # миграции
├── tests/
├── scripts/
├── docs/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## Быстрый старт (когда появятся ключи)

```bash
git clone https://github.com/AleZhar79/LexRadar.git
cd LexRadar
cp .env.example .env       # заполнить токены
docker compose up -d
docker compose exec app alembic upgrade head
docker compose exec app python -m scripts.seed_sources
```

После старта:

- FastAPI: http://localhost:8000/docs
- Flower (Celery): http://localhost:5555
- Telegram-бот ловит обновления автоматически

## План разработки

1. **Дни 1–2:** скелет FastAPI + Postgres + Alembic, модели Source, Vacancy, Employer, UserReaction.
2. **Дни 3–4:** коннектор hh.ru API, нормализация, дедупликация.
3. **Дни 5–6:** Celery + Beat, ежедневный запуск, SuperJob и Trudvsem.
4. **Дни 7–8:** парсеры карьерных сайтов (Газпром, Транснефть, Россети, ...).
5. **Дни 9–10:** LLM-скоринг, ранжирование, локационные веса.
6. **Дни 11–12:** Telegram-бот (aiogram), формирование дайджеста, реакции.
7. **Дни 13–14:** Docker Compose, тесты, README, деплой на VPS.

## Лицензия

MIT
