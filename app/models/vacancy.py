"""Вакансия — основная сущность."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Vacancy(Base):
    __tablename__ = "vacancies"
    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_vacancy_source_extid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    source_id: Mapped[int] = mapped_column(ForeignKey("sources.id"), index=True)
    external_id: Mapped[str] = mapped_column(String(128), index=True)
    employer_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("employers.id"), index=True, nullable=True
    )

    title: Mapped[str] = mapped_column(String(512), nullable=False)
    url: Mapped[str] = mapped_column(String(1024), nullable=False)
    city: Mapped[Optional[str]] = mapped_column(String(255), index=True)
    region: Mapped[Optional[str]] = mapped_column(String(255))
    work_format: Mapped[Optional[str]] = mapped_column(String(64))  # офис/гибрид/удалёнка/вахта

    salary_from: Mapped[Optional[int]] = mapped_column(Integer)
    salary_to: Mapped[Optional[int]] = mapped_column(Integer)
    salary_currency: Mapped[Optional[str]] = mapped_column(String(8))
    salary_gross: Mapped[Optional[bool]] = mapped_column(Boolean)

    description: Mapped[Optional[str]] = mapped_column(Text)
    raw_payload: Mapped[Optional[str]] = mapped_column(Text)

    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Хэш для дедупликации (employer + title + city + первые 200 символов)
    dedup_hash: Mapped[str] = mapped_column(String(64), index=True)

    # Скоринг
    keyword_score: Mapped[Optional[float]] = mapped_column(Float)
    llm_score: Mapped[Optional[float]] = mapped_column(Float)
    final_score: Mapped[Optional[float]] = mapped_column(Float, index=True)
    score_reasons: Mapped[Optional[str]] = mapped_column(Text)
    score_red_flags: Mapped[Optional[str]] = mapped_column(Text)

    # Статусы
    is_sent: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    is_duplicate_of: Mapped[Optional[int]] = mapped_column(
        ForeignKey("vacancies.id"), nullable=True
    )

    source = relationship("Source", lazy="joined")
    employer = relationship("Employer", lazy="joined")

    def __repr__(self) -> str:
        return f"<Vacancy {self.id} {self.title[:40]!r}>"
