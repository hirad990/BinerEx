"""Small mathematical helpers."""
from __future__ import annotations
import math as _math
import statistics
from collections.abc import Iterable

def clamp(value: float, minimum: float, maximum: float) -> float:
    if minimum > maximum:
        raise ValueError("minimum cannot be greater than maximum")
    return max(minimum, min(value, maximum))

def lerp(start: float, end: float, amount: float) -> float:
    return start + (end - start) * amount

def remap(value: float, old_min: float, old_max: float, new_min: float, new_max: float, *, clamp_value: bool = False) -> float:
    if old_min == old_max:
        raise ValueError("old range cannot have zero length")
    ratio = (value - old_min) / (old_max - old_min)
    if clamp_value:
        ratio = clamp(ratio, 0.0, 1.0)
    return lerp(new_min, new_max, ratio)

def average(values: Iterable[float]) -> float:
    data = list(values)
    if not data:
        raise ValueError("average requires at least one value")
    return statistics.fmean(data)

def median(values: Iterable[float]) -> float:
    data = list(values)
    if not data:
        raise ValueError("median requires at least one value")
    return float(statistics.median(data))

def percentage(part: float, whole: float, *, precision: int | None = None) -> float:
    if whole == 0:
        raise ZeroDivisionError("whole cannot be zero")
    result = (part / whole) * 100
    return round(result, precision) if precision is not None else result

def distance(x1: float, y1: float, x2: float, y2: float) -> float:
    return _math.hypot(x2 - x1, y2 - y1)

def factorial(value: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError("factorial requires a non-negative integer")
    return _math.factorial(value)

def is_prime(value: int) -> bool:
    if not isinstance(value, int) or isinstance(value, bool) or value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    limit = _math.isqrt(value)
    return all(value % divisor for divisor in range(3, limit + 1, 2))

def fibonacci(count: int) -> list[int]:
    if count < 0:
        raise ValueError("count must be >= 0")
    result: list[int] = []
    a, b = 0, 1
    for _ in range(count):
        result.append(a)
        a, b = b, a + b
    return result
