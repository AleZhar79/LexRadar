"""Реакции пользователя на вакансию (👍 / 👎 / 🔕 скрыть работодателя)."""
from __future__ import annotations

import enum

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ReactionKind(str, enum.Enum):
    like = "like"
    dislike = "dislike"
    mute_employer = "mute_employer"
    snooze = "snooze"


class UserReaction(Base):
    __tablename__ = "user_reactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_telegram_id: Mapped[str] = mapped_column(String(64), index=True)
    vacancy_id: Mapped[int] = mapped_column(ForeignKey("vacancies.id"), index=True)
    kind: Mapped[ReactionKind] = mapped_column(Enum(ReactionKind), nullable=False)
