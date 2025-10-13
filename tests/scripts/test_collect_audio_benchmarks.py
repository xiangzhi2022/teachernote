"""Tests for the audio benchmark aggregation script."""
from __future__ import annotations

import csv
import wave
from pathlib import Path

from scripts.collect_audio_benchmarks import (
    ScenarioResult,
    benchmark_scenarios,
    discover_scenarios,
    format_summary,
    write_csv,
)


def _create_sample_wav(path: Path, *, frames: int = 100) -> None:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(b"\x00\x01\x02\x03" * frames)


def test_discover_scenarios_returns_wav(tmp_path: Path) -> None:
    scenario_dir = tmp_path / "teacher_monologue"
    scenario_dir.mkdir()
    wav_path = scenario_dir / "sample.wav"
    _create_sample_wav(wav_path)

    scenarios = discover_scenarios(tmp_path)
    assert scenarios == [("teacher_monologue", wav_path)]


def test_benchmark_scenarios_uses_stubbed_results(monkeypatch, tmp_path: Path) -> None:
    scenario_dir = tmp_path / "group_discussion"
    scenario_dir.mkdir()
    wav_path = scenario_dir / "sample.wav"
    _create_sample_wav(wav_path)

    def fake_run_benchmark(*, frames, repetitions):  # type: ignore[override]
        return {
            "frames": len(frames),
            "repetitions": repetitions,
            "timings_ms_avg": 12.34,
            "timings_ms_p95": 23.45,
            "stage_metrics": {
                "ingest_ms": {"avg": 1.0, "p95": 2.0},
            },
        }

    monkeypatch.setattr("scripts.collect_audio_benchmarks.run_benchmark", fake_run_benchmark)

    scenarios = discover_scenarios(tmp_path)
    results = benchmark_scenarios(scenarios, repetitions=3, chunk_size=64)
    assert len(results) == 1
    result = results[0]
    assert result.scenario == "group_discussion"
    assert result.repetitions == 3
    assert result.avg_latency_ms == 12.34
    assert "ingest_ms" in result.stage_metrics


def test_write_csv_outputs_stage_columns(tmp_path: Path) -> None:
    output = tmp_path / "metrics.csv"
    results = [
        ScenarioResult(
            scenario="classroom_silence",
            file=Path("silence.wav"),
            frames=50,
            repetitions=2,
            avg_latency_ms=1.23,
            p95_latency_ms=2.34,
            stage_metrics={
                "ingest_ms": {"avg": 0.1, "p95": 0.2},
            },
        )
    ]
    write_csv(results, output)

    with output.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        row = next(reader)

    assert header[0:6] == [
        "scenario",
        "file",
        "frames",
        "repetitions",
        "latency_avg_ms",
        "latency_p95_ms",
    ]
    assert row[0] == "classroom_silence"


def test_format_summary_returns_human_readable() -> None:
    results = [
        ScenarioResult(
            scenario="teacher_monologue",
            file=Path("sample.wav"),
            frames=10,
            repetitions=5,
            avg_latency_ms=5.0,
            p95_latency_ms=6.0,
            stage_metrics={},
        )
    ]
    summary = format_summary(results)
    assert "teacher_monologue" in summary
    assert "avg 5.00 ms" in summary
