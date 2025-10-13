"""SQLAlchemy helpers for event storage."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, CheckConstraint, DateTime, Float, Integer, String, func
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from src.services.events.models import ActionType, VisibilityScope

ACTION_TYPE_VALUES = tuple(value.value for value in ActionType)
VISIBILITY_SCOPE_VALUES = tuple(value.value for value in VisibilityScope)


class Base(DeclarativeBase):
    """Declarative base for event persistence models."""


class ClassroomEventRecord(Base):
    """SQLAlchemy representation of a classroom event."""

    __tablename__ = "classroom_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String(64), nullable=False)
    teacher_id: Mapped[str] = mapped_column(String(64), nullable=False)
    class_id: Mapped[str] = mapped_column(String(64), nullable=False)
    student_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    action_type: Mapped[str] = mapped_column(String(32), nullable=False)
    action_value: Mapped[str | None] = mapped_column(String(128), nullable=True)
    text: Mapped[str] = mapped_column(String, nullable=False)
    asr_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    visibility_scope: Mapped[str] = mapped_column(String(32), nullable=False)
    start_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    end_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    start_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    end_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    audio_ref: Mapped[str | None] = mapped_column(String, nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "asr_confidence >= 0.0 AND asr_confidence <= 1.0",
            name="ck_classroom_events_asr_confidence",
        ),
        CheckConstraint(
            "action_type IN ("
            + ", ".join(f"'{value}'" for value in ACTION_TYPE_VALUES)
            + ")",
            name="ck_classroom_events_action_type",
        ),
        CheckConstraint(
            "visibility_scope IN ("
            + ", ".join(f"'{value}'" for value in VISIBILITY_SCOPE_VALUES)
            + ")",
            name="ck_classroom_events_visibility_scope",
        ),
    )


def create_async_engine_from_url(url: str) -> AsyncEngine:
    """Factory helper to create an async engine."""

    return create_async_engine(url, future=True)


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Return an async session factory bound to the engine."""

    return async_sessionmaker(engine, expire_on_commit=False)


async def create_schema(engine: AsyncEngine) -> None:
    """Create database schema if it does not yet exist."""

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
