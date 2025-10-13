"""Unit tests for the audio pipeline stages and composition."""
from __future__ import annotations

from collections.abc import Iterable

import pytest

from src.pipelines.audio.pipeline import AudioPipeline, PipelineConfig
from src.pipelines.audio.stages import AudioChunk, VoiceActivityDetector
from src.services.events.models import ActionType
from src.services.stt import (
    SpeechToTextClient,
    TranscriptionRequest,
    TranscriptionResult,
)


class StubSTTClient:
    """Simple STT stub that decodes bytes as UTF-8 for testing."""

    def __init__(self) -> None:
        self.requests: list[TranscriptionRequest] = []

    def transcribe(self, request: TranscriptionRequest) -> TranscriptionResult:
        self.requests.append(request)
        decoded = request.audio.decode("utf-8", errors="ignore")
        text = decoded or "<silence>"
        confidence = min(1.0, max(0.1, len(decoded) / 10))
        return TranscriptionResult(
            text=text,
            confidence=confidence,
            duration_ms=len(request.audio),
            metadata={"byte_length": len(request.audio)},
        )


def test_audio_chunk_energy_and_text_properties() -> None:
    chunk = AudioChunk(payload=b"hello", index=0)
    assert chunk.text == "hello"
    assert chunk.energy > 0
    updated = chunk.with_payload(b"world")
    assert updated.payload == b"world"
    assert updated.index == chunk.index


def test_voice_activity_detector_filters_silence() -> None:
    vad = VoiceActivityDetector(silence_threshold=0.05)
    noise = [AudioChunk(payload=b"\x80\x80\x80", index=0)]
    speech = [AudioChunk(payload=b"hello", index=1)]
    voiced = vad.process(noise + speech)
    assert len(voiced) == 1
    assert voiced[0].text == "hello"


def test_audio_pipeline_produces_detection_metadata_and_wake_word() -> None:
    stream = iter([b"\x80\x80\x80", b"hello class", b"wake techerai"])
    config = PipelineConfig(wake_word="wake", silence_threshold=0.05, frame_duration_ms=30)
    pipeline = AudioPipeline(config)
    detections = pipeline.run(stream)
    assert len(detections) == 2
    event_types = {d.event_type for d in detections}
    assert {ActionType.SPEECH, ActionType.WAKE_WORD} <= event_types
    for detection in detections:
        assert detection.start_index == detection.end_index
        assert detection.start_ms % config.frame_duration_ms == 0
        assert detection.end_ms == detection.start_ms + config.frame_duration_ms
        assert "energy" in detection.metadata


def test_audio_pipeline_buffers_pre_roll_across_runs() -> None:
    config = PipelineConfig(pre_roll_duration_ms=60, frame_duration_ms=20)
    pipeline = AudioPipeline(config)

    pipeline.run(iter([b"alpha", b"beta"]))
    detections = pipeline.run(iter([b"gamma", b"wake"]))

    assert detections, "Expected detections from second pipeline run"
    last_detection = detections[-1]

    assert "buffer_start_index" in last_detection.metadata
    assert "pre_roll_start_index" in last_detection.metadata
    assert (
        last_detection.metadata["buffer_start_index"]
        <= last_detection.metadata["pre_roll_start_index"]
    )
    assert last_detection.metadata["pre_roll_start_index"] <= last_detection.end_index
    assert last_detection.metadata["buffer_duration_ms"] <= config.pre_roll_duration_ms
    assert last_detection.metadata["pre_roll_duration_ms"] <= config.pre_roll_duration_ms


def test_audio_pipeline_uses_stt_client_with_context_window() -> None:
    stt_client: SpeechToTextClient = StubSTTClient()
    config = PipelineConfig(
        pre_roll_duration_ms=40,
        frame_duration_ms=20,
        wake_word="wake",
        sample_rate=16000,
    )
    pipeline = AudioPipeline(config, stt_client=stt_client)

    pipeline.run(iter([b"teacher", b"class"]))
    detections = pipeline.run(iter([b"discussion", b"wake lesson"]))

    assert detections
    assert isinstance(stt_client, StubSTTClient)
    assert stt_client.requests, "STT client should receive transcription requests"

    last_request = stt_client.requests[-1]
    assert last_request.sample_rate == config.sample_rate
    assert last_request.audio.endswith(b"wake lesson")

    last_detection = detections[-1]
    assert last_detection.event_type == ActionType.WAKE_WORD
    assert "stt_audio_bytes" in last_detection.metadata
    assert "stt_frame_count" in last_detection.metadata
    assert last_detection.metadata["stt_byte_length"] == len(last_request.audio)
    assert "stt_window_ms" in last_detection.metadata
    assert "pre_roll_start_index" in last_detection.metadata


def test_audio_pipeline_collects_metrics_when_enabled() -> None:
    config = PipelineConfig(
        collect_metrics=True,
        pre_roll_duration_ms=40,
        frame_duration_ms=20,
    )
    pipeline = AudioPipeline(config)

    pipeline.run(iter([b"alpha", b"beta", b"gamma"]))
    metrics = pipeline.last_metrics

    assert metrics
    assert metrics["frames_input"] == 3
    assert "total_ms" in metrics
    assert "transcription_ms" in metrics


def test_audio_pipeline_respects_backend_env_flags(monkeypatch: pytest.MonkeyPatch) -> None:
    observed = {"rnnoise": 0, "silero": 0, "porcupine": 0}

    class FakeRNNoise:
        available = True

        def __init__(self) -> None:  # type: ignore[override]
            observed["rnnoise"] += 1

        def reduce(self, payload: bytes) -> bytes:
            return payload

    class FakeSilero:
        available = True

        def __init__(self, sample_rate: int = 16000) -> None:  # type: ignore[override]
            observed["silero"] += 1

        def process(self, chunk: AudioChunk) -> bool:  # pragma: no cover - not used
            return True

        def voiced_mask(self, waveform: bytes) -> bool:
            return True

    class FakePorcupine:
        available = True

        def __init__(self, keyword_paths: Iterable[str] | None = None) -> None:  # type: ignore[override]
            observed["porcupine"] += 1

        def detect(self, pcm: bytes) -> bool:
            return True

    monkeypatch.setenv("AUDIO_USE_RNNOISE", "1")
    monkeypatch.setenv("AUDIO_USE_SILERO_VAD", "true")
    monkeypatch.setenv("AUDIO_USE_PORCUPINE", "yes")

    monkeypatch.setattr("src.pipelines.audio.pipeline.RNNoiseBackend", FakeRNNoise)
    monkeypatch.setattr("src.pipelines.audio.pipeline.SileroVADBackend", FakeSilero)
    monkeypatch.setattr("src.pipelines.audio.pipeline.PorcupineBackend", FakePorcupine)

    pipeline = AudioPipeline(PipelineConfig(pre_roll_duration_ms=0))
    _ = pipeline.run(iter([b"data"]))

    assert observed["rnnoise"] == 1
    assert observed["silero"] == 1
    assert observed["porcupine"] == 1
