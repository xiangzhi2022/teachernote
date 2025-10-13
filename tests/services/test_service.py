"""Tests for the event ingestion service."""
from __future__ import annotations

import pytest

from src.services.events.models import ActionType, ClassroomEvent, VisibilityScope
from src.services.events.observability import get_event_metrics, reset_event_metrics
from src.services.events.publisher import EventPublisher
from src.services.events.repository import InMemoryEventRepository
from src.services.events.service import EventIngestService


@pytest.mark.asyncio
async def test_event_ingest_service_updates_metrics() -> None:
    reset_event_metrics()
    repo = InMemoryEventRepository()
    service = EventIngestService(repo)
    events = [
        ClassroomEvent(
            event_type=ActionType.WAKE_WORD,
            transcript="hello",
            confidence=0.8,
            teacher_id="teacher-1",
            class_id="class-1",
            visibility_scope=VisibilityScope.TEACHER_ONLY,
        )
    ]
    result, storage_ids = await service.ingest("session-1", events)
    metrics = get_event_metrics()
    assert result.accepted == result.total == 1
    assert storage_ids and storage_ids[0].startswith("mem-")
    assert metrics.total_ingested >= 1
    assert metrics.backend_counts["InMemoryEventRepository"] >= 1


class StubEventPublisher(EventPublisher):
    def __init__(self) -> None:
        self.calls: list[tuple[str, list[ClassroomEvent]]] = []

    async def publish(self, session_id: str, events):  # type: ignore[override]
        self.calls.append((session_id, list(events)))


@pytest.mark.asyncio
async def test_event_ingest_service_publishes_events() -> None:
    reset_event_metrics()
    repo = InMemoryEventRepository()
    publisher = StubEventPublisher()
    service = EventIngestService(repo, publisher=publisher)
    events = [
        ClassroomEvent(
            event_type=ActionType.SPEECH,
            transcript="test",
            confidence=0.9,
            teacher_id="teacher-2",
            class_id="class-2",
            visibility_scope=VisibilityScope.TEACHER_ONLY,
        )
    ]
    await service.ingest("session-2", events)
    assert publisher.calls
    assert publisher.calls[0][0] == "session-2"
    assert publisher.calls[0][1][0].transcript == "test"
