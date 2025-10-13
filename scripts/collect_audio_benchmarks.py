"""Aggregate audio benchmark results across scenario folders."""
from __future__ import annotations

import argparse
import csv
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from scripts.benchmark_audio_pipeline import (
    _STAGE_LABELS,
    load_frames_from_path,
    run_benchmark,
)


@dataclass(slots=True)
class ScenarioResult:
    """Container for aggregated benchmark information."""

    scenario: str
    file: Path
    frames: int
    repetitions: int
    avg_latency_ms: float
    p95_latency_ms: float
    stage_metrics: dict[str, dict[str, float]]

    def to_row(self) -> list[str | float | int]:
        """Flatten the result for CSV writing."""

        row: list[str | float | int] = [
            self.scenario,
            str(self.file),
            self.frames,
            self.repetitions,
            round(self.avg_latency_ms, 3),
            round(self.p95_latency_ms, 3),
        ]
        for key in _STAGE_LABELS:
            metrics = self.stage_metrics.get(key)
            if not metrics:
                row.extend(["", ""])
                continue
            row.extend([
                round(metrics["avg"], 3),
                round(metrics["p95"], 3),
            ])
        return row


def discover_scenarios(root: Path) -> list[tuple[str, Path]]:
    """Enumerate scenario directories containing WAV files."""

    scenarios: list[tuple[str, Path]] = []
    for directory in sorted(root.iterdir()):
        if not directory.is_dir():
            continue
        wav_files = sorted(directory.glob("*.wav"))
        if not wav_files:
            continue
        scenarios.append((directory.name, wav_files[0]))
    return scenarios


def benchmark_scenarios(
    scenarios: Iterable[tuple[str, Path]],
    *,
    repetitions: int = 5,
    chunk_size: int = 320,
) -> list[ScenarioResult]:
    """Run benchmarks for the given scenarios."""

    results: list[ScenarioResult] = []
    for scenario, file_path in scenarios:
        frames = load_frames_from_path(file_path, chunk_size=chunk_size)
        stats = run_benchmark(frames=frames, repetitions=repetitions)
        results.append(
            ScenarioResult(
                scenario=scenario,
                file=file_path,
                frames=stats["frames"],
                repetitions=stats["repetitions"],
                avg_latency_ms=stats["timings_ms_avg"],
                p95_latency_ms=stats["timings_ms_p95"],
                stage_metrics=stats.get("stage_metrics", {}),
            )
        )
    return results


def write_csv(results: Iterable[ScenarioResult], output_path: Path) -> None:
    """Persist benchmark results to CSV with stage metrics."""

    header = [
        "scenario",
        "file",
        "frames",
        "repetitions",
        "latency_avg_ms",
        "latency_p95_ms",
    ]
    for label in _STAGE_LABELS.values():
        header.extend([f"{label}_avg_ms", f"{label}_p95_ms"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        for result in results:
            writer.writerow(result.to_row())


def format_summary(results: Iterable[ScenarioResult]) -> str:
    """Render a concise human-readable summary."""

    lines = ["Scenario Benchmarks", "==================="]
    for result in results:
        lines.append(
            f"- {result.scenario}: avg {result.avg_latency_ms:.2f} ms,"
            f" p95 {result.p95_latency_ms:.2f} ms"
        )
    return "\n".join(lines)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Collect audio benchmarks for scenario directories",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("references/audio_samples"),
        help="Root directory containing scenario folders",
    )
    parser.add_argument(
        "--repetitions",
        type=int,
        default=5,
        help="Number of runs per scenario",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=320,
        help="Chunk size when slicing audio",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/perf/audio_metrics.csv"),
        help="CSV file to write aggregated results",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    scenarios = discover_scenarios(args.root)
    if not scenarios:
        raise SystemExit("No scenarios with WAV files found")

    results = benchmark_scenarios(
        scenarios,
        repetitions=args.repetitions,
        chunk_size=args.chunk_size,
    )
    write_csv(results, args.output)
    print(format_summary(results))
    print(f"\nCSV written to {args.output}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
