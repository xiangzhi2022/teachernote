"""Optional integrations with third-party audio libraries."""
from __future__ import annotations

from collections.abc import Iterable
from os import getenv
from pathlib import Path

from src.common.logging import get_logger

try:  # pragma: no cover - optional dependency
    import rnnoise
except ImportError:  # pragma: no cover - optional dependency
    rnnoise = None  # type: ignore[assignment]

try:  # pragma: no cover - optional dependency
    import torch
    from silero_vad import get_speech_timestamps
except ImportError:  # pragma: no cover - optional dependency
    torch = None  # type: ignore[assignment]
    get_speech_timestamps = None  # type: ignore[assignment]

try:  # pragma: no cover - optional dependency
    import pvporcupine
except ImportError:  # pragma: no cover - optional dependency
    pvporcupine = None  # type: ignore[assignment]


class RNNoiseBackend:
    """Thin wrapper around RNNoise, falling back to pass-through."""

    def __init__(self) -> None:
        self._logger = get_logger(__name__)
        self._available = rnnoise is not None
        self._model_path = getenv("RNNOISE_MODEL_PATH")
        if self._available:
            extra = {"model_path": self._model_path} if self._model_path else {}
            self._logger.info("RNNoise backend detected", extra=extra)

    @property
    def available(self) -> bool:
        return self._available

    def reduce(self, payload: bytes) -> bytes:
        """Attempt to denoise the payload if RNNoise is present."""

        if not self._available:
            return payload
        try:
            if self._model_path and Path(self._model_path).is_file():
                denoiser = rnnoise.Denoise(self._model_path)  # type: ignore[attr-defined]
            else:
                denoiser = rnnoise.Denoise()  # type: ignore[attr-defined]
            return denoiser.process_frame(payload)
        except Exception:  # pragma: no cover - best-effort integration
            self._logger.exception("RNNoise processing failed; returning original payload")
            return payload


class SileroVADBackend:
    """Silero-based voice activity detection wrapper."""

    def __init__(self, sample_rate: int = 16000) -> None:
        self._logger = get_logger(__name__)
        self._sample_rate = sample_rate
        self._available = torch is not None and get_speech_timestamps is not None
        self._model_path = getenv("SILERO_VAD_MODEL_PATH")
        if self._available:
            extra = {"model_path": self._model_path} if self._model_path else {}
            self._logger.info("Silero VAD backend detected", extra=extra)

    @property
    def available(self) -> bool:
        return self._available

    def voiced_mask(self, waveform: bytes) -> bool:
        """Return True when speech is detected within the given waveform."""

        if not self._available:
            return False
        try:  # pragma: no cover - heavy dependency
            tensor = torch.FloatTensor(list(waveform))  # type: ignore[operator]  # noqa: F821
            timestamps = get_speech_timestamps(  # type: ignore[misc]  # noqa: F821
                tensor,
                torch.device("cpu"),
                sampling_rate=self._sample_rate,
                model_path=self._model_path,
            )
            return bool(timestamps)
        except TypeError:
            # Older silero_vad versions do not accept model_path argument.
            try:  # pragma: no cover - heavy dependency
                tensor = torch.FloatTensor(list(waveform))  # type: ignore[operator]  # noqa: F821
                timestamps = get_speech_timestamps(  # type: ignore[misc]  # noqa: F821
                    tensor,
                    torch.device("cpu"),
                    sampling_rate=self._sample_rate,
                )
                return bool(timestamps)
            except Exception:
                self._logger.exception("Silero VAD processing failed; treating chunk as silence")
                return False
        except Exception:
            self._logger.exception("Silero VAD processing failed; treating chunk as silence")
            return False


class PorcupineBackend:
    """Porcupine wake-word detection wrapper."""

    def __init__(self, keyword_paths: Iterable[str] | None = None) -> None:
        self._logger = get_logger(__name__)
        self._available = pvporcupine is not None
        env_paths = getenv("PORCUPINE_KEYWORD_PATHS")
        env_keywords = env_paths.split(":") if env_paths else []
        self._keyword_paths = list(keyword_paths or env_keywords)
        self._porcupine = None
        if self._available:
            try:  # pragma: no cover - heavy dependency
                if self._keyword_paths:
                    self._porcupine = pvporcupine.create(keyword_file_paths=self._keyword_paths)
                else:
                    self._porcupine = pvporcupine.create(keywords=["porcupine"])
                self._logger.info("Porcupine backend initialised")
            except Exception:
                self._logger.exception("Porcupine initialisation failed; disabling backend")
                self._available = False

    @property
    def available(self) -> bool:
        return self._available and self._porcupine is not None

    def detect(self, pcm: bytes) -> bool:
        """Return True if Porcupine spots a wake-word in the PCM chunk."""

        if not self.available:
            return False
        try:  # pragma: no cover - heavy dependency
            # Porcupine expects 16-bit PCM; we assume the caller handles conversion.
            pcm16 = [
                int.from_bytes(pcm[i : i + 2], "little", signed=True)
                for i in range(0, len(pcm), 2)
            ]
            return self._porcupine.process(pcm16) >= 0
        except Exception:
            self._logger.exception("Porcupine detection failed; returning False")
            return False
