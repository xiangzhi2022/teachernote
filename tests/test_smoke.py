"""Basic smoke tests ensuring the skeleton is wired correctly."""
from __future__ import annotations

from fastapi.testclient import TestClient

from src.agents.orchestrator import AgentOrchestrator
from src.common.config import get_settings
from src.pipelines.audio.pipeline import AudioPipeline
from src.services.api.app import app
from src.services.events.models import ActionType, AudioDetection, VisibilityScope


def test_settings_are_cached() -> None:
    settings_a = get_settings()
    settings_b = get_settings()
    assert settings_a is settings_b
    assert settings_a.api_port == 8000


def test_audio_pipeline_stub_runs() -> None:
    pipeline = AudioPipeline()
    orchestrator = AgentOrchestrator(pipeline)
    artifacts = orchestrator.process_audio_stream(stream=[])
    assert artifacts.events == []
    assert artifacts.ingest_summary.total == 0


class _FakePipeline(AudioPipeline):
    def __init__(self) -> None:  # pragma: no cover - simple stub
        pass

    def run(self, stream):  # type: ignore[override]
        return [
            AudioDetection(
                event_type=ActionType.SPEECH,
                transcript="hello class",
                confidence=0.9,
                teacher_id="teacher-1",
                class_id="class-1",
                visibility_scope=VisibilityScope.TEACHER_ONLY,
                start_index=10,
                end_index=11,
                start_ms=200,
                end_ms=220,
                audio_reference="session-000010",
                metadata={"energy": 0.75},
            )
        ]


def test_orchestrator_maps_detection_context() -> None:
    orchestrator = AgentOrchestrator(_FakePipeline())
    artifacts = orchestrator.process_audio_stream(stream=[])
    assert len(artifacts.events) == 1
    event = artifacts.events[0]
    assert event.start_ms == 200
    assert event.end_ms == 220
    assert event.audio_reference == "session-000010"
    assert event.metadata and event.metadata["energy"] == 0.75


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
