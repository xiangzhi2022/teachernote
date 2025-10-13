"""Tests for event repository abstractions."""
from __future__ import annotations

import pytest

from src.services.events.database import (
    create_async_engine_from_url,
    create_schema,
    create_session_factory,
)
from src.services.events.models import ActionType, ClassroomEvent, VisibilityScope
from src.services.events.repository import InMemoryEventRepository
from src.services.events.sqlalchemy_repository import SqlAlchemyEventRepository


@pytest.mark.asyncio
async def test_in_memory_repository_stores_events() -> None:
    repo = InMemoryEventRepository()
    event = ClassroomEvent(
        event_type=ActionType.SPEECH,
        transcript="hi",
        confidence=0.9,
        teacher_id="teacher-1",
        class_id="class-1",
        visibility_scope=VisibilityScope.TEACHER_ONLY,
    )
    stored = await repo.store_events("session-1", [event])
    assert stored[0].event.transcript == "hi"
    assert stored[0].storage_id.startswith("mem-")
    assert len(repo.events) == 1


@pytest.mark.asyncio
async def test_sqlalchemy_repository_stores_events() -> None:
    engine = create_async_engine_from_url("sqlite+aiosqlite:///:memory:")
    await create_schema(engine)
    session_factory = create_session_factory(engine)
    repo = SqlAlchemyEventRepository(session_factory)
    event = ClassroomEvent(
        event_type=ActionType.OTHER,
        transcript="hello",
        confidence=0.85,
        teacher_id="teacher-2",
        class_id="class-2",
        visibility_scope=VisibilityScope.STAFF,
    )
    stored = await repo.store_events("session-42", [event])
    assert stored[0].storage_id == "1"
    assert stored[0].session_id == "session-42"
    assert stored[0].event.teacher_id == "teacher-2"
    assert stored[0].event.class_id == "class-2"
    await engine.dispose()
