"""Observability helpers for event ingestion."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

from prometheus_client import Counter, Gauge, Histogram

_INGEST_COUNTER = Counter(
    "techerai_event_ingested_total",
    "Total number of ingested events",
    labelnames=("backend",),
)
_FAILURE_COUNTER = Counter(
    "techerai_event_ingest_failures_total",
    "Total number of failed ingestions",
    labelnames=("backend",),
)
_LATENCY_HISTOGRAM = Histogram(
    "techerai_event_ingest_latency_ms",
    "Latency of event ingestion in milliseconds",
    labelnames=("backend",),
)
_LAST_LATENCY_GAUGE = Gauge(
    "techerai_event_last_latency_ms",
    "Last observed ingestion latency in milliseconds",
    labelnames=("backend",),
)


@dataclass
class EventMetrics:
    """Simple in-process metrics collector for event ingestion."""

    total_ingested: int = 0
    total_failures: int = 0
    last_latency_ms: float = 0.0
    backend_counts: dict[str, int] = field(default_factory=dict)

    def record_success(self, count: int, latency_ms: float, backend: str) -> None:
        self.total_ingested += count
        self.last_latency_ms = latency_ms
        self.backend_counts[backend] = self.backend_counts.get(backend, 0) + count
        _INGEST_COUNTER.labels(backend=backend).inc(count)
        _LATENCY_HISTOGRAM.labels(backend=backend).observe(latency_ms)
        _LAST_LATENCY_GAUGE.labels(backend=backend).set(latency_ms)

    def record_failure(self, count: int, backend: str) -> None:
        self.total_failures += count
        self.backend_counts.setdefault(backend, 0)
        _FAILURE_COUNTER.labels(backend=backend).inc(count)


@lru_cache
def get_event_metrics() -> EventMetrics:
    """Return a singleton metrics collector."""

    return EventMetrics()


def reset_event_metrics() -> None:
    """Reset metrics singleton (useful for tests)."""

    get_event_metrics.cache_clear()
