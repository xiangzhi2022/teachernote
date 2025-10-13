"""Event ingestion service to coordinate repository writes."""
from __future__ import annotations

from collections.abc import Iterable
from time import perf_counter

from src.services.events.models import ClassroomEvent, EventIngestResult
from src.services.events.observability import EventMetrics, get_event_metrics
from src.services.events.publisher import EventPublisher, NullEventPublisher
from src.services.events.repository import EventRepository


class EventIngestService:
    """High-level orchestration for storing classroom events."""

    def __init__(
        self,
        repository: EventRepository,
        metrics: EventMetrics | None = None,
        publisher: EventPublisher | None = None,
    ) -> None:
        self._repository = repository
        self._metrics = metrics or get_event_metrics()
        self._publisher = publisher or NullEventPublisher()

    async def ingest(
        self, session_id: str, events: Iterable[ClassroomEvent]
    ) -> tuple[EventIngestResult, list[str]]:
        events_list = list(events)
        backend_name = self._repository.__class__.__name__
        start = perf_counter()
        try:
            stored = await self._repository.store_events(session_id, events_list)
        except Exception:
            self._metrics.record_failure(len(events_list), backend_name)
            raise
        latency_ms = (perf_counter() - start) * 1000
        self._metrics.record_success(len(stored), latency_ms, backend_name)
        identifiers = [entry.storage_id for entry in stored]
        result = EventIngestResult(total=len(events_list), accepted=len(stored), rejected=0)
        try:
            await self._publisher.publish(session_id, events_list)
        except Exception:  # pragma: no cover - downstream publish failure
            self._metrics.record_failure(len(events_list), "EventPublisher")
        else:
            self._metrics.record_success(len(events_list), 0.0, "EventPublisher")
        return result, identifiers
