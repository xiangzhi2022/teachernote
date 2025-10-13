"""SQLAlchemy-backed repository implementation."""
from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.services.events.database import ClassroomEventRecord
from src.services.events.models import ClassroomEvent
from src.services.events.repository import EventRepository, PersistedEvent


class SqlAlchemyEventRepository(EventRepository):
    """Persist classroom events using an async SQLAlchemy session."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def store_events(
        self, session_id: str, events: Iterable[ClassroomEvent]
    ) -> list[PersistedEvent]:
        events_list = list(events)
        records = [
            ClassroomEventRecord(
                session_id=session_id,
                teacher_id=event.teacher_id,
                class_id=event.class_id,
                student_id=event.student_id,
                action_type=event.event_type.value,
                action_value=event.action_value,
                text=event.transcript,
                asr_confidence=float(event.confidence),
                visibility_scope=event.visibility_scope.value,
                start_index=event.start_index,
                end_index=event.end_index,
                start_ms=event.start_ms,
                end_ms=event.end_ms,
                audio_ref=event.audio_reference,
                metadata_json=event.metadata,
                created_at=event.created_at,
            )
            for event in events_list
        ]

        async with self._session_factory() as session:
            session.add_all(records)
            await session.flush()
            storage_ids = [str(record.id) for record in records]
            await session.commit()

        return [
            PersistedEvent(session_id=session_id, event=event, storage_id=storage_id)
            for event, storage_id in zip(events_list, storage_ids, strict=False)
        ]
