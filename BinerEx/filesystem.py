"""Safer, convenient filesystem helpers."""
from __future__ import annotations
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

def ensure_dir(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory

def atomic_write_text(path: str | Path, content: str, *, encoding: str = "utf-8") -> Path:
    """Write to a sibling temporary file and atomically replace the destination."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, target)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise
    return target

def read_json(path: str | Path, *, encoding: str = "utf-8") -> Any:
    return json.loads(Path(path).read_text(encoding=encoding))

def write_json(path: str | Path, data: Any, *, indent: int = 2,
               ensure_ascii: bool = False) -> Path:
    content = json.dumps(data, ensure_ascii=ensure_ascii, indent=indent)
    return atomic_write_text(path, content)

def file_size(path: str | Path) -> int:
    return Path(path).stat().st_size

def human_size(size: int, *, precision: int = 1, decimal: bool = False) -> str:
    if size < 0:
        raise ValueError("size must be >= 0")
    if precision < 0:
        raise ValueError("precision must be >= 0")
    base = 1000 if decimal else 1024
    units = ("B", "KB", "MB", "GB", "TB", "PB") if decimal else ("B", "KiB", "MiB", "GiB", "TiB", "PiB")
    value = float(size)
    for unit in units:
        if value < base or unit == units[-1]:
            return f"{value:.{precision}f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= base
    return f"{value:.{precision}f} {units[-1]}"

def find_files(root: str | Path, pattern: str = "**/*", *, files_only: bool = True) -> list[Path]:
    base = Path(root)
    if not base.is_dir():
        raise NotADirectoryError(base)
    items = list(base.glob(pattern))
    if files_only:
        items = [item for item in items if item.is_file()]
    return sorted(items)

def safe_filename(value: str, *, replacement: str = "_", max_length: int = 120) -> str:
    if len(replacement) != 1 or max_length < 1:
        raise ValueError("replacement must be one character and max_length >= 1")
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', replacement, str(value)).strip(" .")
    name = name[:max_length].rstrip(" .")
    return name or "untitled"

def safe_join(root: str | Path, *parts: str | Path) -> Path:
    """Join untrusted path fragments while preventing escape from root."""
    base = Path(root).resolve()
    target = base.joinpath(*map(str, parts)).resolve()
    try:
        target.relative_to(base)
    except ValueError as exc:
        raise ValueError("path escapes the allowed root") from exc
    return target

def sha256_file(path: str | Path, *, chunk_size: int = 1024 * 1024) -> str:
    if chunk_size < 1:
        raise ValueError("chunk_size must be >= 1")
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(chunk_size), b""):
            digest.update(block)
    return digest.hexdigest()
