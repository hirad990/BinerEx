"""Monotonic timers and duration formatting."""
from __future__ import annotations
import time
from typing import Callable, Any

class Stopwatch:
    """A small monotonic stopwatch with lap support."""
    def __init__(self, *, autostart: bool = True) -> None:
        self._started_at: float | None = None
        self._elapsed = 0.0
        self._last_lap = 0.0
        if autostart:
            self.start()

    @property
    def running(self) -> bool:
        return self._started_at is not None

    @property
    def elapsed(self) -> float:
        if self._started_at is None:
            return self._elapsed
        return self._elapsed + (time.perf_counter() - self._started_at)

    def start(self) -> "Stopwatch":
        if self._started_at is None:
            self._started_at = time.perf_counter()
        return self

    def stop(self) -> float:
        if self._started_at is not None:
            self._elapsed += time.perf_counter() - self._started_at
            self._started_at = None
        return self._elapsed

    def reset(self, *, start: bool = False) -> "Stopwatch":
        self._started_at = None
        self._elapsed = 0.0
        self._last_lap = 0.0
        if start:
            self.start()
        return self

    def lap(self) -> float:
        current = self.elapsed
        lap_time = current - self._last_lap
        self._last_lap = current
        return lap_time

    def __enter__(self) -> "Stopwatch":
        return self.start()

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.stop()
        return False

def format_duration(seconds: float, *, precision: int = 2) -> str:
    if precision < 0:
        raise ValueError("precision must be >= 0")
    sign = "-" if seconds < 0 else ""
    seconds = abs(float(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours >= 1:
        return f"{sign}{int(hours)}h {int(minutes)}m {secs:.{precision}f}s"
    if minutes >= 1:
        return f"{sign}{int(minutes)}m {secs:.{precision}f}s"
    return f"{sign}{secs:.{precision}f}s"

def timeit(function: Callable[..., Any], *args: Any, **kwargs: Any) -> tuple[Any, float]:
    """Run a callable and return (result, elapsed_seconds). Exceptions propagate."""
    watch = Stopwatch()
    try:
        result = function(*args, **kwargs)
    finally:
        elapsed = watch.stop()
    return result, elapsed
