"""Rolling audio buffer utilities to provide pre-roll context."""
from __future__ import annotations

from collections import deque
from collections.abc import Iterable
from typing import Generic, Protocol, TypeVar


class SupportsIndex(Protocol):
    """Protocol representing objects that expose an integer index."""

    index: int


T = TypeVar("T", bound=SupportsIndex)


class RollingAudioBuffer(Generic[T]):
    """Maintain a rolling window of audio frames for contextual retrieval."""

    def __init__(self, frame_duration_ms: int, max_duration_ms: int) -> None:
        if frame_duration_ms <= 0:
            raise ValueError("frame_duration_ms must be positive")
        if max_duration_ms <= 0:
            raise ValueError("max_duration_ms must be positive")

        self._frame_duration_ms = frame_duration_ms
        self._max_duration_ms = max_duration_ms

        frames_capacity = max_duration_ms // frame_duration_ms
        if frames_capacity <= 0:
            frames_capacity = 1
        self._frames: deque[T] = deque(maxlen=frames_capacity)

    def append(self, frame: T) -> None:
        """Add a frame to the buffer, evicting the oldest if necessary."""

        self._frames.append(frame)

    def extend(self, frames: Iterable[T]) -> None:
        """Add multiple frames to the buffer."""

        for frame in frames:
            self.append(frame)

    def clear(self) -> None:
        """Remove all frames from the buffer."""

        self._frames.clear()

    @property
    def frame_duration_ms(self) -> int:
        return self._frame_duration_ms

    @property
    def max_duration_ms(self) -> int:
        return self._max_duration_ms

    @property
    def frame_count(self) -> int:
        return len(self._frames)

    @property
    def total_duration_ms(self) -> int:
        return self.frame_count * self._frame_duration_ms

    @property
    def oldest_index(self) -> int | None:
        return self._frames[0].index if self._frames else None

    @property
    def newest_index(self) -> int | None:
        return self._frames[-1].index if self._frames else None

    def snapshot(self) -> list[T]:
        """Return a copy of the frames currently cached."""

        return list(self._frames)

    def context_window(self, end_index: int, duration_ms: int | None = None) -> list[T]:
        """Return frames preceding a target index within the requested duration."""

        if not self._frames:
            return []

        if duration_ms is None:
            max_frames = self._frames.maxlen or len(self._frames)
        else:
            if duration_ms <= 0:
                return []
            max_frames = duration_ms // self._frame_duration_ms
            if max_frames <= 0:
                max_frames = 1

        selected: list[T] = []
        for frame in reversed(self._frames):
            if frame.index > end_index:
                continue
            selected.append(frame)
            if len(selected) >= max_frames:
                break
        return list(reversed(selected))
