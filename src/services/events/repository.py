"""Event repository abstractions."""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass

from src.services.events.models import ClassroomEvent


@dataclass(slots=True)
class PersistedEvent:
    """Represents an event persisted to some storage backend."""

    session_id: str
    event: ClassroomEvent
    storage_id: str


class EventRepository(ABC):
    """Repository interface for persisting classroom events."""

    @abstractmethod
    async def store_events(
        self, session_id: str, events: Iterable[ClassroomEvent]
    ) -> list[PersistedEvent]:
        """Persist events and return persisted handles."""


class InMemoryEventRepository(EventRepository):
    """Simple in-memory repository useful for development and testing."""

    def __init__(self) -> None:
        self._events: list[PersistedEvent] = []
        self._counter = 0

    @property
    def events(self) -> list[PersistedEvent]:
        return list(self._events)

    async def store_events(
        self, session_id: str, events: Iterable[ClassroomEvent]
    ) -> list[PersistedEvent]:
        stored: list[PersistedEvent] = []
        for event in events:
            self._counter += 1
            persisted = PersistedEvent(
                session_id=session_id,
                event=event,
                storage_id=f"mem-{self._counter:08d}",
            )
            self._events.append(persisted)
            stored.append(persisted)
        return stored
