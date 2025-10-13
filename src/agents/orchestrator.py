"""Core agent orchestrator responsible for coordinating pipelines."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from src.pipelines.audio.pipeline import AudioPipeline
from src.services.events.models import ClassroomEvent, EventIngestResult


@dataclass
class SessionArtifacts:
    """Artifacts produced from a single classroom session run."""

    events: list[ClassroomEvent]
    ingest_summary: EventIngestResult


class AgentOrchestrator:
    """High-level orchestration of the classroom intelligence workflow."""

    def __init__(self, audio_pipeline: AudioPipeline) -> None:
        self._audio_pipeline = audio_pipeline

    def process_audio_stream(self, stream: Iterable[bytes]) -> SessionArtifacts:
        """Run the audio pipeline and translate detections into events."""

        detections = self._audio_pipeline.run(stream)
        events = [ClassroomEvent.from_detection(d) for d in detections]
        ingest_summary = EventIngestResult(total=len(events), accepted=len(events), rejected=0)
        return SessionArtifacts(events=events, ingest_summary=ingest_summary)
