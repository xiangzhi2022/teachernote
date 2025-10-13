"""API endpoint tests for FastAPI app."""
from __future__ import annotations

from importlib import reload

import pytest
from fastapi.testclient import TestClient

from src.common.config import reset_settings_cache
from src.services.events.models import ActionType


def _build_client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.delenv("EVENTS_USE_DATABASE", raising=False)
    reset_settings_cache()
    import src.services.api.app as app_module

    reload(app_module)
    return TestClient(app_module.app)


def test_ingest_events_returns_summary_and_events(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _build_client(monkeypatch)
    payload = {
        "sessionId": "session-123",
        "detections": [
            {
                "teacherId": "teacher-123",
                "classId": "class-9",
                "studentId": "student-1",
                "actionType": ActionType.SPEECH.value,
                "actionValue": "answer",
                "text": "hello class",
                "asrConfidence": 0.91,
                "startIndex": 10,
                "endIndex": 11,
                "startMs": 200,
                "endMs": 220,
                "audioRef": "session-123-000010",
                "visibilityScope": "teacher_only",
                "metadata": {"energy": 0.8},
            }
        ],
    }
    response = client.post("/events", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["sessionId"] == "session-123"
    assert body["summary"]["total"] == 1
    assert body["summary"]["acceptanceRate"] == 1.0
    assert len(body["events"]) == 1
    assert len(body["storageIds"]) == 1
    event = body["events"][0]
    assert event["actionType"] == ActionType.SPEECH.value
    assert event["teacherId"] == "teacher-123"
    assert event["visibilityScope"] == "teacher_only"
    assert event["startMs"] == 200
    assert event["metadata"]["energy"] == 0.8


def test_ingest_events_rejects_invalid_payload(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _build_client(monkeypatch)
    payload = {
        "sessionId": "session-xyz",
        "detections": [
            {
                "teacherId": "",
                "classId": "class-1",
                "actionType": "invalid",
                "text": "",
                "asrConfidence": 1.2,
            }
        ],
    }
    response = client.post("/events", json=payload)
    assert response.status_code == 422
    body = response.json()
    detail = body.get("detail")
    assert isinstance(detail, list)
    error_fields = {item.get("loc", [None])[-1] for item in detail}
    assert {"teacherId", "actionType", "text", "asrConfidence"} <= error_fields


def test_ingest_events_applies_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _build_client(monkeypatch)
    payload = {
        "sessionId": "session-defaults",
        "detections": [
            {
                "teacherId": "teacher-456",
                "classId": "class-88",
                "actionType": ActionType.REMINDER.value,
                "text": "请注意课堂秩序",
                "asrConfidence": 0.64,
            }
        ],
    }
    response = client.post("/events", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["sessionId"] == "session-defaults"
    event = body["events"][0]
    assert event["teacherId"] == "teacher-456"
    assert event["classId"] == "class-88"
    assert event["visibilityScope"] == "teacher_only"
    assert event["studentId"] is None
    assert "audioRef" in event and event["audioRef"] is None
    assert body["storageIds"] and body["storageIds"][0]


def test_metrics_endpoint_returns_prometheus_format(monkeypatch: pytest.MonkeyPatch) -> None:
    client = _build_client(monkeypatch)
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "techerai_event_ingested_total" in response.text
