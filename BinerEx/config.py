"""Environment-backed configuration helpers."""
from __future__ import annotations
import os
from collections.abc import Mapping, Iterator
from pathlib import Path
from typing import Any

def load_env(path: str | Path = ".env", *, override: bool = False, encoding: str = "utf-8") -> dict[str, str]:
    """Read a simple KEY=VALUE file without executing shell syntax."""
    file_path = Path(path)
    if not file_path.exists():
        return {}
    loaded: dict[str, str] = {}
    for raw_line in file_path.read_text(encoding=encoding).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key or not all(ch.isalnum() or ch == "_" for ch in key):
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        loaded[key] = value
        if override or key not in os.environ:
            os.environ[key] = value
    return loaded

class Config(Mapping[str, str]):
    """Read-only view over environment variables, optionally filtered by prefix."""
    def __init__(self, prefix: str = "", environ: Mapping[str, str] | None = None):
        self.prefix = prefix
        self._environ = environ if environ is not None else os.environ

    def _key(self, key: str) -> str:
        return f"{self.prefix}{key}"

    def __getitem__(self, key: str) -> str:
        return self._environ[self._key(key)]

    def __iter__(self) -> Iterator[str]:
        for key in self._environ:
            if key.startswith(self.prefix):
                yield key[len(self.prefix):]

    def __len__(self) -> int:
        return sum(1 for _ in self.__iter__())

    def get_bool(self, key: str, default: bool = False) -> bool:
        value = self.get(key)
        if value is None:
            return default
        normalized = value.strip().casefold()
        if normalized in {"1", "true", "yes", "on"}:
            return True
        if normalized in {"0", "false", "no", "off"}:
            return False
        raise ValueError(f"{key} is not a valid boolean")

    def get_int(self, key: str, default: int | None = None) -> int | None:
        value = self.get(key)
        return default if value is None else int(value)

    def get_float(self, key: str, default: float | None = None) -> float | None:
        value = self.get(key)
        return default if value is None else float(value)

    def require(self, key: str) -> str:
        value = self.get(key)
        if value is None or not value.strip():
            raise KeyError(f"required configuration value is missing: {self._key(key)}")
        return value

def get_env(name: str, default: Any = None, *, cast: Any = None) -> Any:
    value = os.environ.get(name)
    if value is None:
        return default
    return cast(value) if cast else value
