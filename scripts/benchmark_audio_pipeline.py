"""Utility script to benchmark the audio pipeline with optional integrations."""
from __future__ import annotations

import argparse
import audioop
import math
import statistics
import sys
import wave
from collections.abc import Iterable
from pathlib import Path

from src.pipelines.audio.integrations import (
    PorcupineBackend,
    RNNoiseBackend,
    SileroVADBackend,
)
from src.pipelines.audio.pipeline import AudioPipeline, PipelineConfig

_DEFAULT_FRAMES = [
    b"\x80" * 320,
    b"hello class",
    b"wake techerai",
    b"\x81" * 320,
]

_STAGE_LABELS = {
    "ingest_ms": "Ingest",
    "noise_reduction_ms": "Noise Reduction",
    "vad_ms": "VAD",
    "wake_word_ms": "Wake Word",
    "transcription_ms": "Transcription",
    "postprocess_ms": "Post-process",
    "total_ms": "Total",
}


def chunk_bytes(data: bytes, chunk_size: int) -> list[bytes]:
    """Split raw bytes into fixed-size chunks."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    chunks: list[bytes] = []
    for index in range(0, len(data), chunk_size):
        chunk = data[index : index + chunk_size]
        if chunk:
            chunks.append(chunk)
    return chunks


def load_frames_from_path(path: Path, chunk_size: int = 320) -> list[bytes]:
    """Load an audio file and chunk it for benchmarking."""

    if not path.exists():
        raise FileNotFoundError(path)

    suffix = path.suffix.lower()
    if suffix in {".wav", ".wave"}:
        with wave.open(str(path), "rb") as source:
            channels = source.getnchannels()
            sample_width = source.getsampwidth()
            sample_rate = source.getframerate()
            frames = source.readframes(source.getnframes())

        if channels > 1:
            frames = audioop.tomono(frames, sample_width, 0.5, 0.5)
            channels = 1

        if sample_width != 1:
            frames = audioop.lin2lin(frames, sample_width, 1)
            sample_width = 1

        if sample_rate != 16000:
            frames, _ = audioop.ratecv(frames, sample_width, channels, sample_rate, 16000, None)
            sample_rate = 16000

        return chunk_bytes(frames, chunk_size)

    data = path.read_bytes()
    return chunk_bytes(data, chunk_size)


def percentile(values: list[float], ratio: float) -> float:
    """Compute a percentile using nearest-rank interpolation."""

    if not values:
        return 0.0
    bounded = max(0.0, min(1.0, ratio))
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(bounded * len(ordered)) - 1))
    return ordered[index]


def _detect_backends() -> dict[str, bool]:
    """Return availability flags for optional third-party backends."""

    rnnoise = RNNoiseBackend()
    silero = SileroVADBackend()
    porcupine = PorcupineBackend()
    return {
        "rnnoise": rnnoise.available,
        "silero": silero.available,
        "porcupine": porcupine.available,
    }


def run_benchmark(frames: Iterable[bytes] | None = None, repetitions: int = 5) -> dict[str, object]:
    """Execute the pipeline multiple times and collect timing statistics."""

    frames = list(frames or _DEFAULT_FRAMES)
    availability = _detect_backends()
    config = PipelineConfig(
        wake_word="wake",
        silence_threshold=0.05,
        frame_duration_ms=20,
        use_rnnoise=availability["rnnoise"],
        use_silero_vad=availability["silero"],
        use_porcupine=availability["porcupine"],
        collect_metrics=True,
    )
    pipeline = AudioPipeline(config)

    timings: list[float] = []
    detections_count: list[int] = []
    stage_metrics: list[dict[str, float]] = []
    for _ in range(repetitions):
        detections = pipeline.run(iter(frames))
        detections_count.append(len(detections))
        metrics = pipeline.last_metrics
        if metrics:
            timings.append(float(metrics.get("total_ms", 0.0)))
            stage_metrics.append(
                {key: float(metrics.get(key, 0.0)) for key in _STAGE_LABELS}
            )
        else:
            timings.append(0.0)
            stage_metrics.append({key: 0.0 for key in _STAGE_LABELS})

    p95 = timings[0]
    if len(timings) >= 2:
        p95 = percentile(timings, 0.95)

    stage_summary: dict[str, dict[str, float]] = {}
    for key in _STAGE_LABELS:
        values = [metrics[key] for metrics in stage_metrics if metrics.get(key, 0.0) > 0.0]
        if not values:
            continue
        stage_summary[key] = {
            "avg": statistics.mean(values),
            "p95": percentile(values, 0.95),
        }

    return {
        "frames": len(frames),
        "repetitions": repetitions,
        "detections": detections_count,
        "timings_ms": timings,
        "timings_ms_avg": statistics.mean(timings),
        "timings_ms_p95": p95,
        "backends": availability,
        "stage_metrics": stage_summary,
    }


def format_report(result: dict[str, object]) -> str:
    """Produce a human-readable benchmark summary."""

    availability = result["backends"]
    timing_avg = result["timings_ms_avg"]
    timing_p95 = result["timings_ms_p95"]
    detections = result["detections"]
    stage_metrics = result.get("stage_metrics", {})
    report = [
        "TecherAI Audio Pipeline Benchmark",
        "==================================",
        f"Frames processed     : {result['frames']}",
        f"Repetitions          : {result['repetitions']}",
        f"Detections (per run) : {detections}",
        f"Average latency (ms) : {timing_avg:.2f}",
        f"P95 latency (ms)     : {timing_p95:.2f}",
        "",
    ]
    if stage_metrics:
        report.extend(["Stage latency (ms)", "------------------"])
        for key, label in _STAGE_LABELS.items():
            metrics = stage_metrics.get(key)
            if not metrics:
                continue
            report.append(
                f"{label:<17}: avg {metrics['avg']:.2f} | p95 {metrics['p95']:.2f}"
            )
        report.append("")
    report.extend(
        [
            "Optional backends",
            "------------------",
            f"RNNoise   : {'enabled' if availability['rnnoise'] else 'fallback'}",
            f"Silero VAD: {'enabled' if availability['silero'] else 'fallback'}",
            f"Porcupine : {'enabled' if availability['porcupine'] else 'fallback'}",
        ]
    )
    return "\n".join(report)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark the TecherAI audio pipeline")
    parser.add_argument("repetitions", nargs="?", type=int, default=5, help="number of runs")
    parser.add_argument(
        "--file",
        type=Path,
        help="optional raw/wav file to use instead of built-in frames",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=320,
        help="chunk size in bytes when slicing custom audio input",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry-point used by `python -m scripts.benchmark_audio_pipeline`."""

    args = parse_args(argv[1:] if argv else None)
    frames = None
    if args.file:
        frames = load_frames_from_path(args.file, args.chunk_size)
    result = run_benchmark(frames=frames, repetitions=args.repetitions)
    print(format_report(result))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main(sys.argv))
