"""Protocols for speech-to-text client implementations."""
from __future__ import annotations

from typing import Protocol

from src.services.stt.models import TranscriptionRequest, TranscriptionResult


class SpeechToTextClient(Protocol):
    """Contract for STT engines consumed by the audio pipeline."""

    def transcribe(self, request: TranscriptionRequest) -> TranscriptionResult:
        """Transcribe the given audio request into text."""

        ...
