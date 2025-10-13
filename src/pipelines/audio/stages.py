"""Reusable building blocks for the classroom audio pipeline."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from src.common.logging import get_logger
from src.pipelines.audio.integrations import (
    PorcupineBackend,
    RNNoiseBackend,
    SileroVADBackend,
)
from src.services.events.models import ActionType, AudioDetection, VisibilityScope
from src.services.stt import SpeechToTextClient, TranscriptionRequest, TranscriptionResult


@dataclass(slots=True)
class AudioChunk:
    """Lightweight container representing a short slice of audio."""

    payload: bytes
    index: int

    def with_payload(self, payload: bytes) -> AudioChunk:
        """Return a copy of this chunk with updated audio payload."""

        return AudioChunk(payload=payload, index=self.index)

    @property
    def text(self) -> str:
        """Decode payload into a UTF-8 string for heuristic processing."""

        decoded = self.payload.decode("utf-8", errors="ignore").strip()
        return decoded

    @property
    def energy(self) -> float:
        """Approximate loudness using mean absolute deviation from mid-scale."""

        if not self.payload:
            return 0.0
        midpoint = 128
        deviations = [abs(sample - midpoint) / midpoint for sample in self.payload]
        return sum(deviations) / len(deviations)


@dataclass(slots=True)
class DetectedSegment:
    """Result of wake-word detection to feed into transcription."""

    chunk: AudioChunk
    wake_word_detected: bool


class NoiseReducer:
    """Noise reducer that optionally leverages RNNoise if available."""

    def __init__(self, backend: RNNoiseBackend | None = None) -> None:
        self._logger = get_logger(__name__)
        self._backend = backend

    def process(self, chunks: Iterable[AudioChunk]) -> list[AudioChunk]:
        """Return denoised chunks when a backend is provided."""

        processed: list[AudioChunk] = []
        for chunk in chunks:
            payload = chunk.payload
            if self._backend and self._backend.available:
                payload = self._backend.reduce(payload)
            processed.append(chunk.with_payload(payload))
        self._logger.debug("NoiseReducer processed", extra={"frames": len(processed)})
        return processed


class VoiceActivityDetector:
    """Simple energy-based VAD with optional Silero integration."""

    def __init__(
        self,
        silence_threshold: float = 0.05,
        backend: SileroVADBackend | None = None,
    ) -> None:
        self._threshold = silence_threshold
        self._backend = backend
        self._logger = get_logger(__name__)

    def process(self, chunks: Iterable[AudioChunk]) -> list[AudioChunk]:
        """Filter out quiet chunks to approximate speech activity."""

        chunk_list = list(chunks)
        voiced: list[AudioChunk] = []
        for chunk in chunk_list:
            if self._backend and self._backend.available:
                if self._backend.voiced_mask(chunk.payload):
                    voiced.append(chunk)
                continue
            if chunk.energy >= self._threshold:
                voiced.append(chunk)
        self._logger.debug(
            "VoiceActivityDetector filtered",
            extra={"input": len(chunk_list), "voiced": len(voiced)},
        )
        return voiced


class WakeWordDetector:
    """Detect wake-word occurrences using heuristics or Porcupine."""

    def __init__(
        self,
        phrase: str = "wake",
        match_case: bool = False,
        backend: PorcupineBackend | None = None,
    ) -> None:
        self._phrase = phrase
        self._match_case = match_case
        self._backend = backend
        self._logger = get_logger(__name__)

    def process(self, chunks: Iterable[AudioChunk]) -> list[DetectedSegment]:
        """Mark chunks that contain the configured wake word phrase."""

        chunk_list = list(chunks)
        results: list[DetectedSegment] = []
        phrase = self._phrase if self._match_case else self._phrase.lower()
        for chunk in chunk_list:
            if self._backend and self._backend.available:
                detected = self._backend.detect(chunk.payload)
            else:
                candidate = chunk.text if self._match_case else chunk.text.lower()
                detected = bool(phrase and phrase in candidate)
            results.append(DetectedSegment(chunk=chunk, wake_word_detected=detected))
        self._logger.debug(
            "WakeWordDetector analysed",
            extra={
                "phrase": self._phrase,
                "matches": sum(1 for segment in results if segment.wake_word_detected),
            },
        )
        return results


class TranscriptionStage:
    """Convert detected segments into structured audio detections."""

    def __init__(
        self,
        base_confidence: float = 0.4,
        frame_duration_ms: int = 20,
        reference_prefix: str | None = None,
        *,
        stt_client: SpeechToTextClient | None = None,
        sample_rate: int = 16000,
        language: str | None = None,
    ) -> None:
        self._base_confidence = base_confidence
        self._frame_duration_ms = frame_duration_ms
        self._reference_prefix = reference_prefix
        self._logger = get_logger(__name__)
        self._stt_client = stt_client
        self._sample_rate = sample_rate
        self._language = language

    def process(
        self,
        segments: Iterable[DetectedSegment],
        *,
        context_provider: Callable[[DetectedSegment], list[AudioChunk]] | None = None,
    ) -> list[AudioDetection]:
        """Produce domain-level audio detections."""

        segment_list = list(segments)
        detections: list[AudioDetection] = []
        for segment in segment_list:
            chunk = segment.chunk
            energy = chunk.energy
            base_confidence = min(1.0, self._base_confidence + energy)
            frames = context_provider(segment) if context_provider else [chunk]
            if not frames:
                frames = [chunk]
            if frames[-1].index != chunk.index:
                frames.append(chunk)
            transcript, confidence, stt_metadata = self._transcribe(
                frames=frames,
                fallback_transcript=chunk.text or "<inaudible>",
                fallback_confidence=base_confidence,
            )
            event_type = ActionType.SPEECH
            if segment.wake_word_detected:
                confidence = min(1.0, confidence + 0.3)
                event_type = ActionType.WAKE_WORD
            start_ms = chunk.index * self._frame_duration_ms
            end_ms = start_ms + self._frame_duration_ms
            audio_reference = (
                f"{self._reference_prefix}{chunk.index:06d}"
                if self._reference_prefix is not None
                else None
            )
            metadata = {"energy": round(energy, 4)}
            if stt_metadata:
                metadata.update(stt_metadata)
            detections.append(
                AudioDetection(
                    event_type=event_type,
                    transcript=transcript,
                    confidence=round(confidence, 3),
                    start_index=chunk.index,
                    end_index=chunk.index,
                    start_ms=start_ms,
                    end_ms=end_ms,
                    audio_reference=audio_reference,
                    metadata=metadata,
                    visibility_scope=VisibilityScope.TEACHER_ONLY,
                )
            )
        self._logger.debug(
            "TranscriptionStage produced detections",
            extra={"count": len(detections)},
        )
        return detections

    def _transcribe(
        self,
        *,
        frames: list[AudioChunk],
        fallback_transcript: str,
        fallback_confidence: float,
    ) -> tuple[str, float, dict[str, float | int | str]]:
        transcript = fallback_transcript
        confidence = fallback_confidence
        metadata: dict[str, float | int | str] = {
            "stt_frame_count": len(frames),
            "stt_window_ms": len(frames) * self._frame_duration_ms,
        }

        if not self._stt_client:
            return transcript, confidence, metadata

        audio_payload = b"".join(frame.payload for frame in frames)
        request = TranscriptionRequest(
            audio=audio_payload,
            sample_rate=self._sample_rate,
            language=self._language,
        )
        try:
            result = self._stt_client.transcribe(request)
        except Exception:  # pragma: no cover - external integration
            self._logger.exception("STT client failed; using fallback transcript")
            return transcript, confidence, metadata

        transcript = result.text.strip() or transcript
        if result.confidence is not None:
            confidence = result.confidence
        metadata.update(self._result_metadata(result, len(audio_payload)))
        return transcript, confidence, metadata

    def _result_metadata(
        self,
        result: TranscriptionResult,
        audio_bytes: int,
    ) -> dict[str, float | int | str]:
        metadata: dict[str, float | int | str] = {
            "stt_audio_bytes": audio_bytes,
        }
        if result.duration_ms is not None:
            metadata["stt_duration_ms"] = result.duration_ms
        if result.language:
            metadata["stt_language"] = result.language
        for key, value in result.metadata.items():
            if isinstance(value, float | int | str):
                metadata[f"stt_{key}"] = value
            else:
                metadata[f"stt_{key}"] = str(value)
        return metadata
