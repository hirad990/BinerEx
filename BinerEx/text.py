"""Practical Unicode-friendly text helpers for BinerEx."""
from __future__ import annotations
import re
import textwrap
import unicodedata
from typing import Iterable

_WORD_RE = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")

def normalize_whitespace(value: str) -> str:
    """Collapse all whitespace runs into one space and trim the result."""
    return " ".join(str(value).split())

def words(value: str) -> list[str]:
    """Return Unicode-aware words, preserving internal apostrophes."""
    return _WORD_RE.findall(str(value))

def word_count(value: str) -> int:
    return len(words(value))

def truncate(value: str, max_length: int, suffix: str = "…") -> str:
    """Truncate to at most max_length characters, including the suffix."""
    if max_length < 0:
        raise ValueError("max_length must be >= 0")
    value = str(value)
    if len(value) <= max_length:
        return value
    if max_length == 0:
        return ""
    suffix = str(suffix)[:max_length]
    return value[: max_length - len(suffix)] + suffix

def _word_separators(value: str) -> str:
    value = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", value)
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value)
    return re.sub(r"[^\w]+", "_", value, flags=re.UNICODE).strip("_")

def snake_case(value: str) -> str:
    return _word_separators(str(value)).lower()

def kebab_case(value: str) -> str:
    return snake_case(value).replace("_", "-")

def pascal_case(value: str) -> str:
    return "".join(part[:1].upper() + part[1:] for part in snake_case(value).split("_") if part)

def camel_case(value: str) -> str:
    parts = [part for part in snake_case(value).split("_") if part]
    return (parts[0] if parts else "") + "".join(p[:1].upper() + p[1:] for p in parts[1:])

def slugify(value: str, *, allow_unicode: bool = True, separator: str = "-") -> str:
    """Create a URL-friendly slug; Unicode letters are retained by default."""
    value = str(value).strip().lower()
    if not allow_unicode:
        value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^\w]+", separator, value, flags=re.UNICODE)
    return value.strip(separator)

def remove_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", str(value))
    return "".join(char for char in normalized if not unicodedata.combining(char))

def reverse_words(value: str) -> str:
    return " ".join(reversed(str(value).split()))

def is_palindrome(value: str, *, ignore_case: bool = True) -> bool:
    cleaned = "".join(ch for ch in str(value) if ch.isalnum())
    if ignore_case:
        cleaned = cleaned.casefold()
    return cleaned == cleaned[::-1]

def mask(value: str, *, visible_start: int = 0, visible_end: int = 0, mask_char: str = "*") -> str:
    """Mask the middle of a string (for display, not data protection)."""
    value = str(value)
    if visible_start < 0 or visible_end < 0:
        raise ValueError("visible lengths must be >= 0")
    if len(mask_char) != 1:
        raise ValueError("mask_char must be exactly one character")
    left = min(visible_start, len(value))
    right = min(visible_end, len(value) - left)
    hidden = max(0, len(value) - left - right)
    return value[:left] + mask_char * hidden + (value[len(value)-right:] if right else "")

def strip_ansi(value: str) -> str:
    return _ANSI_RE.sub("", str(value))

def wrap(value: str, width: int = 80, *, break_long_words: bool = False) -> str:
    if width < 1:
        raise ValueError("width must be >= 1")
    return textwrap.fill(str(value), width=width, break_long_words=break_long_words)

def contains_any(value: str, candidates: Iterable[str], *, case_sensitive: bool = True) -> bool:
    haystack = str(value) if case_sensitive else str(value).casefold()
    for candidate in candidates:
        needle = str(candidate) if case_sensitive else str(candidate).casefold()
        if needle in haystack:
            return True
    return False

to_snake_case = snake_case
to_camel_case = camel_case
to_pascal_case = pascal_case
to_kebab_case = kebab_case
