"""Collection helpers with predictable, dependency-free behavior."""
from __future__ import annotations
from collections.abc import Iterable, Mapping
from typing import Any, Callable, TypeVar

T = TypeVar("T")

def chunk(iterable: Iterable[T], size: int) -> list[list[T]]:
    """Split an iterable into lists containing at most size items."""
    if size < 1:
        raise ValueError("size must be >= 1")
    result: list[list[T]] = []
    current: list[T] = []
    for item in iterable:
        current.append(item)
        if len(current) == size:
            result.append(current)
            current = []
    if current:
        result.append(current)
    return result

def flatten(items: Iterable[Any], *, depth: int | None = None) -> list[Any]:
    """Flatten nested lists/tuples. None means unlimited depth; 0 means no flattening."""
    if depth is not None and depth < 0:
        raise ValueError("depth must be >= 0 or None")
    result: list[Any] = []
    for item in items:
        if isinstance(item, (list, tuple)) and (depth is None or depth > 0):
            next_depth = None if depth is None else depth - 1
            result.extend(flatten(item, depth=next_depth))
        else:
            result.append(item)
    return result

def unique(iterable: Iterable[T], *, key: Callable[[T], Any] | None = None) -> list[T]:
    """Keep the first item for each key, also supporting unhashable values."""
    result: list[T] = []
    seen: set[Any] = set()
    unhashable: list[Any] = []
    for item in iterable:
        marker = key(item) if key else item
        try:
            if marker in seen:
                continue
            seen.add(marker)
        except TypeError:
            if any(marker == old for old in unhashable):
                continue
            unhashable.append(marker)
        result.append(item)
    return result

def group_by(iterable: Iterable[T], key: Callable[[T], Any] | str) -> dict[Any, list[T]]:
    getter = (lambda item: item.get(key)) if isinstance(key, str) else key
    groups: dict[Any, list[T]] = {}
    for item in iterable:
        marker = getter(item)
        groups.setdefault(marker, []).append(item)
    return groups

def partition(iterable: Iterable[T], predicate: Callable[[T], bool]) -> tuple[list[T], list[T]]:
    matched: list[T] = []
    unmatched: list[T] = []
    for item in iterable:
        (matched if predicate(item) else unmatched).append(item)
    return matched, unmatched

def pluck(iterable: Iterable[Any], key: str, default: Any = None) -> list[Any]:
    result = []
    for item in iterable:
        if isinstance(item, Mapping):
            result.append(item.get(key, default))
        else:
            result.append(getattr(item, key, default))
    return result

def compact(iterable: Iterable[T]) -> list[T]:
    return [item for item in iterable if item]

def frequencies(iterable: Iterable[T]) -> dict[T, int]:
    counts: dict[T, int] = {}
    for item in iterable:
        counts[item] = counts.get(item, 0) + 1
    return counts

def pick(mapping: Mapping[str, T], *keys: str) -> dict[str, T]:
    return {key: mapping[key] for key in keys if key in mapping}

def omit(mapping: Mapping[str, T], *keys: str) -> dict[str, T]:
    excluded = set(keys)
    return {key: value for key, value in mapping.items() if key not in excluded}

def deep_merge(*mappings: Mapping[str, Any]) -> dict[str, Any]:
    """Recursively merge dictionaries; values from later mappings take priority."""
    result: dict[str, Any] = {}
    for mapping in mappings:
        for key, value in mapping.items():
            if isinstance(result.get(key), dict) and isinstance(value, Mapping):
                result[key] = deep_merge(result[key], value)
            elif isinstance(value, Mapping):
                result[key] = deep_merge(value)
            else:
                result[key] = value
    return result

def first(iterable: Iterable[T], default: Any = None) -> Any:
    return next(iter(iterable), default)

def last(iterable: Iterable[T], default: Any = None) -> Any:
    found = default
    for found in iterable:
        pass
    return found
