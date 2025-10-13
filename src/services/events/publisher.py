"""Event publishing helpers (e.g., NATS integration)."""
from __future__ import annotations

import json
import logging
from collections.abc import Iterable

from src.services.events.models import ClassroomEvent

try:  # pragma: no cover - optional dependency
    from nats.aio.client import Client as NATS
except ImportError:  # pragma: no cover - optional dependency
    NATS = None  # type: ignore[assignment]


_LOGGER = logging.getLogger(__name__)


class EventPublisher:
    """Interface for publishing classroom events to downstream consumers."""

    async def publish(self, session_id: str, events: Iterable[ClassroomEvent]) -> None:
        raise NotImplementedError

    async def close(self) -> None:
        return None


class NullEventPublisher(EventPublisher):
    """No-op publisher used when NATS is disabled or unavailable."""

    async def publish(self, session_id: str, events: Iterable[ClassroomEvent]) -> None:
        return None

    async def close(self) -> None:
        return None


class NatsEventPublisher(EventPublisher):
    """Publish classroom events to a NATS subject."""

    def __init__(self, url: str) -> None:
        if NATS is None:  # pragma: no cover - optional dependency
            raise RuntimeError("nats-py is not installed; cannot use NatsEventPublisher")
        self._url = url
        self._client = NATS()
        self._connected = False

    async def _ensure_connection(self) -> None:
        if not self._connected:
            await self._client.connect(self._url)
            self._connected = True

    async def publish(self, session_id: str, events: Iterable[ClassroomEvent]) -> None:
        await self._ensure_connection()
        subject = f"class/{session_id}/events"
        for event in events:
            payload = json.dumps(
                {
                    "sessionId": session_id,
                    "eventType": event.event_type.value,
                    "teacherId": event.teacher_id,
                    "classId": event.class_id,
                    "studentId": event.student_id,
                    "actionValue": event.action_value,
                    "text": event.transcript,
                    "asrConfidence": event.confidence,
                    "visibilityScope": event.visibility_scope.value,
                    "createdAt": event.created_at.isoformat(),
                    "startIndex": event.start_index,
                    "endIndex": event.end_index,
                    "startMs": event.start_ms,
                    "endMs": event.end_ms,
                    "audioRef": event.audio_reference,
                    "metadata": event.metadata,
                }
            ).encode("utf-8")
            try:
                await self._client.publish(subject, payload)
            except Exception:  # pragma: no cover - network failure fallback
                _LOGGER.exception("Failed to publish event to NATS", extra={"subject": subject})

    async def close(self) -> None:
        if self._connected:
            await self._client.drain()
            self._connected = False
