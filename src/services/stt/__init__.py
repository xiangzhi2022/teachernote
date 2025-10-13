"""Speech-to-text service interfaces and shared models."""

from .client import SpeechToTextClient
from .models import TranscriptionRequest, TranscriptionResult

__all__ = [
    "SpeechToTextClient",
    "TranscriptionRequest",
    "TranscriptionResult",
]
