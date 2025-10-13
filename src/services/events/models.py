"""Shared data models for the events service."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel

Metadata = dict[str, float | int | str | bool]


class ActionType(str, Enum):
    """Standardized action types captured from classroom detections."""

    SPEECH = "speech"
    WAKE_WORD = "wake_word"
    PRAISE = "praise"
    REMINDER = "reminder"
    QUESTION = "question"
    NOTE = "note"
    OTHER = "other"


class VisibilityScope(str, Enum):
    """Visibility policy describing who can view an event."""

    TEACHER_ONLY = "teacher_only"
    STAFF = "staff"
    GUARDIAN = "guardian"


@dataclass(slots=True)
class AudioDetection:
    """Lightweight detection produced by the audio pipeline."""

    event_type: ActionType
    transcript: str
    confidence: float
    teacher_id: str = "unknown"
    class_id: str = "unknown"
    student_id: str | None = None
    action_value: str | None = None
    visibility_scope: VisibilityScope = VisibilityScope.TEACHER_ONLY
    start_index: int = 0
    end_index: int = 0
    start_ms: int = 0
    end_ms: int = 0
    audio_reference: str | None = None
    metadata: Metadata = field(default_factory=dict)


@dataclass(slots=True)
class ClassroomEvent:
    """Canonical classroom event persisted to storage and analytics."""

    event_type: ActionType
    transcript: str
    confidence: float
    teacher_id: str
    class_id: str
    student_id: str | None = None
    action_value: str | None = None
    visibility_scope: VisibilityScope = VisibilityScope.TEACHER_ONLY
    created_at: datetime = datetime.now(timezone.utc)
    start_index: int | None = None
    end_index: int | None = None
    start_ms: int | None = None
    end_ms: int | None = None
    audio_reference: str | None = None
    metadata: Metadata | None = None

    @classmethod
    def from_detection(cls, detection: AudioDetection) -> ClassroomEvent:
        return cls(
            event_type=detection.event_type,
            transcript=detection.transcript,
            confidence=detection.confidence,
            teacher_id=detection.teacher_id,
            class_id=detection.class_id,
            student_id=detection.student_id,
            action_value=detection.action_value,
            visibility_scope=detection.visibility_scope,
            start_index=detection.start_index,
            end_index=detection.end_index,
            start_ms=detection.start_ms,
            end_ms=detection.end_ms,
            audio_reference=detection.audio_reference,
            metadata=detection.metadata or None,
        )


@dataclass(slots=True)
class EventIngestResult:
    """Summary of an ingest operation into downstream services."""

    total: int
    accepted: int
    rejected: int

    @property
    def acceptance_rate(self) -> float:
        return 0.0 if self.total == 0 else self.accepted / self.total


class HealthResponse(BaseModel):
    """Response payload for the public health endpoint."""

    status: str = "ok"
    environment: str = "development"
    revision: str = "local"
