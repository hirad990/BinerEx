"""Reusable decorators for retrying, timing, caching and deprecation."""
from __future__ import annotations
import functools
import random
import time
import warnings
from collections.abc import Callable
from typing import Any, TypeVar, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")

def retry(*, attempts: int = 3, delay: float = 0.25, backoff: float = 2.0,
          max_delay: float = 5.0, jitter: float = 0.0,
          exceptions: tuple[type[BaseException], ...] = (Exception,)):
    """Retry a callable on selected exceptions with bounded exponential backoff."""
    if attempts < 1 or delay < 0 or backoff < 1 or max_delay < 0 or jitter < 0:
        raise ValueError("invalid retry configuration")
    def decorate(function: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            wait = delay
            for attempt in range(attempts):
                try:
                    return function(*args, **kwargs)
                except exceptions:
                    if attempt + 1 >= attempts:
                        raise
                    pause = min(wait, max_delay)
                    if jitter:
                        pause += random.uniform(0, jitter)
                    time.sleep(pause)
                    wait *= backoff
            raise RuntimeError("unreachable retry state")
        return wrapper
    return decorate

def deprecated(message: str = "This callable is deprecated"):
    def decorate(function: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            warnings.warn(f"{function.__qualname__}: {message}", DeprecationWarning, stacklevel=2)
            return function(*args, **kwargs)
        return wrapper
    return decorate

def memoize(maxsize: int = 256):
    if maxsize < 1:
        raise ValueError("maxsize must be >= 1")
    return functools.lru_cache(maxsize=maxsize)

def count_calls(function: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        wrapper.call_count += 1
        return function(*args, **kwargs)
    wrapper.call_count = 0
    wrapper.reset_call_count = lambda: setattr(wrapper, "call_count", 0)
    return wrapper

def timed(callback: Callable[[float], Any] | None = None):
    """Measure a call and optionally pass elapsed seconds to callback."""
    def decorate(function: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            started = time.perf_counter()
            try:
                return function(*args, **kwargs)
            finally:
                elapsed = time.perf_counter() - started
                if callback is not None:
                    callback(elapsed)
        return wrapper
    return decorate
