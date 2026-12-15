"""Lightweight terminal styling and layout helpers."""
from __future__ import annotations
import os
import re
import sys
from typing import TextIO

_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_CODES = {
    "black": 30, "red": 31, "green": 32, "yellow": 33, "blue": 34,
    "magenta": 35, "cyan": 36, "white": 37, "bright_black": 90,
    "bright_red": 91, "bright_green": 92, "bright_yellow": 93,
    "bright_blue": 94, "bright_magenta": 95, "bright_cyan": 96, "bright_white": 97,
}

def supports_color(stream: TextIO | None = None) -> bool:
    stream = stream or sys.stdout
    if os.environ.get("NO_COLOR") is not None or os.environ.get("TERM") == "dumb":
        return False
    return bool(getattr(stream, "isatty", lambda: False)())

def strip_ansi(value: str) -> str:
    return _ANSI_RE.sub("", str(value))

def colorize(value: object, color: str, *, bold: bool = False, enabled: bool | None = None) -> str:
    if color not in _CODES:
        raise ValueError(f"unknown color: {color}")
    if enabled is None:
        enabled = supports_color()
    text = str(value)
    if not enabled:
        return text
    code = f"{1 if bold else 0};{_CODES[color]}"
    return f"\033[{code}m{text}\033[0m"

def rgb(value: object, red: int, green: int, blue: int, *, enabled: bool | None = None) -> str:
    channels = (red, green, blue)
    if any(not isinstance(channel, int) or not 0 <= channel <= 255 for channel in channels):
        raise ValueError("RGB channels must be integers between 0 and 255")
    if enabled is None:
        enabled = supports_color()
    text = str(value)
    return f"\033[38;2;{red};{green};{blue}m{text}\033[0m" if enabled else text

def gradient(value: str, start: tuple[int, int, int] = (0, 200, 255),
             end: tuple[int, int, int] = (160, 80, 255), *, enabled: bool | None = None) -> str:
    """Apply a per-character RGB gradient (ANSI-capable terminals only)."""
    if enabled is None:
        enabled = supports_color()
    if not enabled or not value:
        return str(value)
    for channel in (*start, *end):
        if not isinstance(channel, int) or not 0 <= channel <= 255:
            raise ValueError("gradient colors must be RGB integer triples")
    chars = list(str(value))
    last = max(1, len(chars) - 1)
    output = []
    for index, char in enumerate(chars):
        ratio = index / last
        rgb_value = tuple(round(a + (b - a) * ratio) for a, b in zip(start, end))
        output.append(f"\033[38;2;{rgb_value[0]};{rgb_value[1]};{rgb_value[2]}m{char}")
    return "".join(output) + "\033[0m"

def box(value: str, *, title: str | None = None, padding: int = 1) -> str:
    if padding < 0:
        raise ValueError("padding must be >= 0")
    lines = str(value).splitlines() or [""]
    if title:
        lines = [str(title), *lines]
    width = max(len(strip_ansi(line)) for line in lines)
    inner = width + padding * 2
    top = "┌" + "─" * inner + "┐"
    body = ["│" + (" " * padding) + line + (" " * (width - len(strip_ansi(line)) + padding)) + "│" for line in lines]
    bottom = "└" + "─" * inner + "┘"
    return "\n".join([top, *body, bottom])

def progress_bar(current: int, total: int, *, width: int = 24, fill: str = "█", empty: str = "░") -> str:
    if total <= 0 or width < 1 or len(fill) != 1 or len(empty) != 1:
        raise ValueError("total and width must be positive; fill/empty must be one character")
    ratio = min(1.0, max(0.0, current / total))
    complete = round(width * ratio)
    return fill * complete + empty * (width - complete)

class Console:
    def __init__(self, stream: TextIO | None = None, *, color: bool | None = None):
        self.stream = stream or sys.stdout
        self.color = supports_color(self.stream) if color is None else color

    def print(self, *values: object, sep: str = " ", end: str = "\n") -> None:
        print(*values, sep=sep, end=end, file=self.stream)

    def _write(self, value: object, color: str) -> None:
        print(colorize(value, color, enabled=self.color), file=self.stream)

    def info(self, value: object) -> None:
        self._write(f"ℹ {value}", "cyan")

    def success(self, value: object) -> None:
        self._write(f"✓ {value}", "green")

    def warning(self, value: object) -> None:
        self._write(f"⚠ {value}", "yellow")

    def error(self, value: object) -> None:
        self._write(f"✕ {value}", "red")

    def rule(self, title: str = "", *, width: int = 60, char: str = "─") -> None:
        if width < 1 or len(char) != 1:
            raise ValueError("width must be >= 1 and char must be one character")
        if not title:
            self.print(char * width)
            return
        label = f" {title} "
        remaining = max(0, width - len(label))
        left = remaining // 2
        self.print(char * left + label + char * (remaining - left))
