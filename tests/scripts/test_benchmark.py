"""Tests for the benchmark audio pipeline script."""
from __future__ import annotations

import wave
from pathlib import Path

import pytest

from scripts.benchmark_audio_pipeline import (
    chunk_bytes,
    format_report,
    load_frames_from_path,
    run_benchmark,
)


def test_run_benchmark_returns_expected_keys() -> None:
    result = run_benchmark(repetitions=2)
    assert result["frames"] > 0
    assert isinstance(result["detections"], list)
    assert set(result["backends"].keys()) == {"rnnoise", "silero", "porcupine"}
    assert "stage_metrics" in result


def test_format_report_contains_sections() -> None:
    result = run_benchmark(repetitions=1)
    report = format_report(result)
    assert "Audio Pipeline Benchmark" in report
    assert "Optional backends" in report
    if result["stage_metrics"]:
        assert "Stage latency" in report


def test_chunk_bytes_splits_into_equal_parts() -> None:
    chunks = chunk_bytes(b"abcdef", 2)
    assert chunks == [b"ab", b"cd", b"ef"]


def test_load_frames_from_path(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.raw"
    file_path.write_bytes(b"abcdef")
    frames = load_frames_from_path(file_path, chunk_size=3)
    assert frames == [b"abc", b"def"]


def test_load_frames_from_wav(tmp_path: Path) -> None:
    wav_path = tmp_path / "sample.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(b"\x00\x01\x02\x03" * 4410)

    frames = load_frames_from_path(wav_path)
    assert frames, "Expected frames after WAV conversion"


def test_chunk_bytes_invalid_chunk_size() -> None:
    with pytest.raises(ValueError):
        chunk_bytes(b"sample", 0)
