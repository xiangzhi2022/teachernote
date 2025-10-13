"""Lightweight models for speech-to-text operations."""
from __future__ import annotations

from dataclasses import dataclass, field

Metadata = dict[str, float | int | str]


@dataclass(slots=True)
class TranscriptionRequest:
    """Input payload for STT engines."""

    audio: bytes
    sample_rate: int
    language: str | None = None
    prompt: str | None = None
    encoding: str = "pcm_s16le"


@dataclass(slots=True)
class TranscriptionResult:
    """Result returned by STT engines."""

    text: str
    confidence: float | None = None
    duration_ms: int | None = None
    language: str | None = None
    metadata: Metadata = field(default_factory=dict)
