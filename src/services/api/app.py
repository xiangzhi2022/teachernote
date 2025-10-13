"""FastAPI application entrypoint."""
from __future__ import annotations

import logging
from typing import Annotated, Any

from fastapi import Depends, FastAPI
from pydantic import BaseModel, ConfigDict, Field

from src.common.config import get_settings
from src.common.logging import setup_logging
from src.services.api.dependencies import get_event_ingest_service, get_event_publisher
from src.services.api.metrics import router as metrics_router
from src.services.events.models import (
    ActionType,
    AudioDetection,
    ClassroomEvent,
    EventIngestResult,
    HealthResponse,
    VisibilityScope,
)
from src.services.events.service import EventIngestService

settings = get_settings()
setup_logging(level=logging.DEBUG if settings.debug else logging.INFO)

app = FastAPI(title="TecherAI Classroom API", version="0.1.0")
app.include_router(metrics_router)


@app.on_event("shutdown")
async def shutdown_services() -> None:
    publisher = get_event_publisher()
    try:
        await publisher.close()
    except Exception:  # pragma: no cover - cleanup failure
        logging.getLogger(__name__).exception("Failed to close event publisher")


class DetectionPayload(BaseModel):
    """Incoming detection structure supplied by pipeline clients."""

    model_config = ConfigDict(populate_by_name=True, extra="forbid")

    teacher_id: str = Field(..., alias="teacherId", min_length=1, max_length=64)
    class_id: str = Field(..., alias="classId", min_length=1, max_length=64)
    student_id: str | None = Field(None, alias="studentId", max_length=64)
    action_type: ActionType = Field(..., alias="actionType")
    action_value: str | None = Field(None, alias="actionValue", max_length=128)
    text: str = Field(..., min_length=1)
    asr_confidence: float = Field(..., alias="asrConfidence", ge=0.0, le=1.0)
    start_index: int | None = Field(None, alias="startIndex", ge=0)
    end_index: int | None = Field(None, alias="endIndex", ge=0)
    start_ms: int | None = Field(None, alias="startMs", ge=0)
    end_ms: int | None = Field(None, alias="endMs", ge=0)
    audio_ref: str | None = Field(None, alias="audioRef")
    metadata: dict[str, Any] | None = None
    visibility_scope: VisibilityScope = Field(
        default=VisibilityScope.TEACHER_ONLY, alias="visibilityScope"
    )

    def to_detection(self) -> AudioDetection:
        start_index = self.start_index or 0
        end_index = self.end_index if self.end_index is not None else start_index
        start_ms = self.start_ms or 0
        end_ms = self.end_ms if self.end_ms is not None else start_ms
        return AudioDetection(
            event_type=self.action_type,
            transcript=self.text,
            confidence=self.asr_confidence,
            teacher_id=self.teacher_id,
            class_id=self.class_id,
            student_id=self.student_id,
            action_value=self.action_value,
            visibility_scope=self.visibility_scope,
            start_index=start_index,
            end_index=end_index,
            start_ms=start_ms,
            end_ms=end_ms,
            audio_reference=self.audio_ref,
            metadata=self.metadata or {},
        )


class EventIngestRequest(BaseModel):
    session_id: str = Field(..., alias="sessionId")
    detections: list[DetectionPayload]

    model_config = ConfigDict(populate_by_name=True, extra="forbid")


class ClassroomEventModel(BaseModel):
    action_type: ActionType = Field(..., alias="actionType")
    teacher_id: str = Field(..., alias="teacherId")
    class_id: str = Field(..., alias="classId")
    student_id: str | None = Field(None, alias="studentId")
    action_value: str | None = Field(None, alias="actionValue")
    text: str
    asr_confidence: float = Field(..., alias="asrConfidence")
    visibility_scope: VisibilityScope = Field(..., alias="visibilityScope")
    created_at: str = Field(..., alias="createdAt")
    start_index: int | None = Field(None, alias="startIndex")
    end_index: int | None = Field(None, alias="endIndex")
    start_ms: int | None = Field(None, alias="startMs")
    end_ms: int | None = Field(None, alias="endMs")
    audio_ref: str | None = Field(None, alias="audioRef")
    metadata: dict[str, Any] | None = None

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    @classmethod
    def from_dataclass(cls, event: ClassroomEvent) -> ClassroomEventModel:
        return cls(
            actionType=event.event_type,
            teacherId=event.teacher_id,
            classId=event.class_id,
            studentId=event.student_id,
            actionValue=event.action_value,
            text=event.transcript,
            asrConfidence=event.confidence,
            visibilityScope=event.visibility_scope,
            createdAt=event.created_at.isoformat(),
            startIndex=event.start_index,
            endIndex=event.end_index,
            startMs=event.start_ms,
            endMs=event.end_ms,
            audioRef=event.audio_reference,
            metadata=event.metadata,
        )


class EventIngestSummary(BaseModel):
    total: int
    accepted: int
    rejected: int
    acceptance_rate: float = Field(..., alias="acceptanceRate")

    @classmethod
    def from_result(cls, result: EventIngestResult) -> EventIngestSummary:
        return cls(
            total=result.total,
            accepted=result.accepted,
            rejected=result.rejected,
            acceptanceRate=result.acceptance_rate,
        )

    model_config = ConfigDict(populate_by_name=True, extra="ignore")


class EventIngestResponse(BaseModel):
    session_id: str = Field(..., alias="sessionId")
    summary: EventIngestSummary
    events: list[ClassroomEventModel]
    storage_ids: list[str] = Field(default_factory=list, alias="storageIds")

    model_config = ConfigDict(populate_by_name=True, extra="ignore")


@app.get("/health", response_model=HealthResponse, tags=["meta"])
def read_health() -> HealthResponse:
    """Expose a lightweight readiness check for orchestration and CI."""

    return HealthResponse(environment=settings.environment, revision="local")


@app.get("/config", tags=["meta"])
def read_config() -> dict[str, str | int | bool]:
    """Temporary endpoint to observe runtime configuration during development."""

    return {
        "environment": settings.environment,
        "debug": settings.debug,
        "api_host": settings.api_host,
        "api_port": settings.api_port,
    }


@app.post("/events", response_model=EventIngestResponse, tags=["events"])
async def ingest_events(
    payload: EventIngestRequest,
    service: Annotated[EventIngestService, Depends(get_event_ingest_service)],
) -> EventIngestResponse:
    """Accept detection payloads, persist events, and return canonical response."""

    detections = [entry.to_detection() for entry in payload.detections]
    events = [ClassroomEvent.from_detection(detection) for detection in detections]
    result, storage_ids = await service.ingest(payload.session_id, events)
    return EventIngestResponse(
        sessionId=payload.session_id,
        summary=EventIngestSummary.from_result(result),
        events=[ClassroomEventModel.from_dataclass(event) for event in events],
        storageIds=storage_ids,
    )


