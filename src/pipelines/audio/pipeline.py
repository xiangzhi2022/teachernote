"""Audio pipeline abstractions."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from os import getenv
from time import perf_counter
from typing import Any

from src.common.audio import RollingAudioBuffer
from src.common.logging import get_logger
from src.pipelines.audio import stages
from src.pipelines.audio.integrations import (
    PorcupineBackend,
    RNNoiseBackend,
    SileroVADBackend,
)
from src.services.events.models import AudioDetection
from src.services.stt import SpeechToTextClient


@dataclass(slots=True)
class PipelineConfig:
    """Configuration for audio pipeline stages and integrations."""

    enable_noise_reduction: bool = True
    enable_vad: bool = True
    enable_wake_word: bool = True
    silence_threshold: float = 0.05
    wake_word: str = "wake"
    wake_word_match_case: bool = False
    frame_duration_ms: int = 20
    audio_reference_prefix: str | None = None
    use_rnnoise: bool = False
    use_silero_vad: bool = False
    use_porcupine: bool = False
    silero_sample_rate: int = 16000
    porcupine_keyword_paths: tuple[str, ...] = ()
    pre_roll_duration_ms: int = 2000
    initial_frame_index: int = 0
    sample_rate: int = 16000
    language: str | None = None
    collect_metrics: bool = False


class AudioPipeline:
    """Composable implementation of the multi-stage audio pipeline."""

    def __init__(
        self,
        config: PipelineConfig | None = None,
        *,
        noise_reducer: stages.NoiseReducer | None = None,
        vad: stages.VoiceActivityDetector | None = None,
        wake_word_detector: stages.WakeWordDetector | None = None,
        transcriber: stages.TranscriptionStage | None = None,
        stt_client: SpeechToTextClient | None = None,
        buffer: RollingAudioBuffer[stages.AudioChunk] | None = None,
    ) -> None:
        self._config = config or PipelineConfig()
        self._logger = get_logger(__name__)
        self._frame_counter = self._config.initial_frame_index
        self._stt_client = stt_client
        self._collect_metrics = self._config.collect_metrics
        self._last_metrics: dict[str, Any] = {}

        def _env_flag(name: str, default: bool) -> bool:
            raw = getenv(name)
            if raw is None:
                return default
            return raw.lower() in {"1", "true", "yes", "on"}

        use_rnnoise = self._config.use_rnnoise or _env_flag("AUDIO_USE_RNNOISE", False)
        use_silero = self._config.use_silero_vad or _env_flag("AUDIO_USE_SILERO_VAD", False)
        use_porcupine = self._config.use_porcupine or _env_flag("AUDIO_USE_PORCUPINE", False)

        rnnoise_backend = RNNoiseBackend() if use_rnnoise else None
        silero_backend = (
            SileroVADBackend(sample_rate=self._config.silero_sample_rate)
            if use_silero
            else None
        )
        porcupine_backend = (
            PorcupineBackend(keyword_paths=self._config.porcupine_keyword_paths)
            if use_porcupine
            else None
        )

        self._noise_reducer = noise_reducer or stages.NoiseReducer(rnnoise_backend)
        self._vad = vad or stages.VoiceActivityDetector(
            silence_threshold=self._config.silence_threshold,
            backend=silero_backend,
        )
        self._wake_word_detector = wake_word_detector or stages.WakeWordDetector(
            phrase=self._config.wake_word,
            match_case=self._config.wake_word_match_case,
            backend=porcupine_backend,
        )
        self._transcriber = transcriber or stages.TranscriptionStage(
            frame_duration_ms=self._config.frame_duration_ms,
            reference_prefix=self._config.audio_reference_prefix,
            stt_client=stt_client,
            sample_rate=self._config.sample_rate,
            language=self._config.language,
        )
        self._buffer = None
        if self._config.pre_roll_duration_ms > 0:
            duration = max(self._config.pre_roll_duration_ms, self._config.frame_duration_ms)
            self._buffer = buffer or RollingAudioBuffer(
                frame_duration_ms=self._config.frame_duration_ms,
                max_duration_ms=duration,
            )

    def run(self, stream: Iterable[bytes]) -> list[AudioDetection]:
        """Process an audio stream and return structured detections."""

        metrics: dict[str, Any] | None = {} if self._collect_metrics else None
        overall_start = perf_counter()
        ingest_start = overall_start

        chunks: list[stages.AudioChunk] = []
        for frame in stream:
            chunk = stages.AudioChunk(payload=frame, index=self._frame_counter)
            if self._buffer is not None:
                self._buffer.append(chunk)
            chunks.append(chunk)
            self._frame_counter += 1
        self._logger.debug("AudioPipeline received stream", extra={"frames": len(chunks)})
        if metrics is not None:
            metrics["frames_input"] = len(chunks)
            metrics["ingest_ms"] = (perf_counter() - ingest_start) * 1000

        stage_start = perf_counter()
        if self._config.enable_noise_reduction:
            chunks = self._noise_reducer.process(chunks)
        noise_duration = (perf_counter() - stage_start) * 1000
        if metrics is not None:
            metrics["frames_after_noise"] = len(chunks)
            metrics["noise_reduction_ms"] = noise_duration

        stage_start = perf_counter()
        if self._config.enable_vad:
            chunks = self._vad.process(chunks)
        vad_duration = (perf_counter() - stage_start) * 1000
        if metrics is not None:
            metrics["frames_after_vad"] = len(chunks)
            metrics["vad_ms"] = vad_duration

        stage_start = perf_counter()
        segments = (
            self._wake_word_detector.process(chunks)
            if self._config.enable_wake_word
            else [stages.DetectedSegment(chunk=chunk, wake_word_detected=False) for chunk in chunks]
        )
        wake_duration = (perf_counter() - stage_start) * 1000
        context_provider = None
        if self._buffer is not None and self._config.pre_roll_duration_ms > 0:

            def context_provider(segment: stages.DetectedSegment) -> list[stages.AudioChunk]:
                frames = self._buffer.context_window(
                    segment.chunk.index,
                    duration_ms=self._config.pre_roll_duration_ms,
                )
                if not frames:
                    frames = [segment.chunk]
                elif frames[-1].index != segment.chunk.index:
                    frames.append(segment.chunk)
                return frames

        stage_start = perf_counter()
        detections = self._transcriber.process(
            segments,
            context_provider=context_provider,
        )
        transcription_duration = (perf_counter() - stage_start) * 1000

        post_start = perf_counter()
        if self._buffer is not None and self._config.pre_roll_duration_ms > 0:
            for detection in detections:
                context = self._buffer.context_window(
                    detection.end_index,
                    duration_ms=self._config.pre_roll_duration_ms,
                )
                if not context:
                    continue
                buffer_start = self._buffer.oldest_index
                buffer_start_index = (
                    buffer_start if buffer_start is not None else detection.start_index
                )
                detection.metadata["buffer_start_index"] = buffer_start_index
                detection.metadata["buffer_frame_count"] = self._buffer.frame_count
                detection.metadata["buffer_duration_ms"] = self._buffer.total_duration_ms
                detection.metadata["pre_roll_start_index"] = context[0].index
                detection.metadata["pre_roll_duration_ms"] = (
                    len(context) * self._config.frame_duration_ms
                )
        post_duration = (perf_counter() - post_start) * 1000

        if metrics is not None:
            metrics["segments"] = len(segments)
            metrics["wake_word_ms"] = wake_duration
            metrics["transcription_ms"] = transcription_duration
            metrics["postprocess_ms"] = post_duration
            metrics["detections"] = len(detections)
            metrics["total_ms"] = (perf_counter() - overall_start) * 1000
            self._last_metrics = metrics
        else:
            self._last_metrics = {}
        return detections

    @property
    def last_metrics(self) -> dict[str, Any]:
        """Return metrics captured during the most recent run."""

        return dict(self._last_metrics)
