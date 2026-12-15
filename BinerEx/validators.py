"""Small, dependency-free validators for common application inputs."""
from __future__ import annotations
import ipaddress
import json
import re
import uuid
from urllib.parse import urlsplit

_EMAIL_RE = re.compile(r"^[A-Z0-9.!#$%&'*+/=?^_{|}~-]+@[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?(?:\.[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?)+$", re.I)
_HEX_RE = re.compile(r"^#?(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_SLUG_RE = re.compile(r"^[\w]+(?:[-_][\w]+)*$", re.UNICODE)

def is_email(value: str) -> bool:
    value = str(value).strip()
    return len(value) <= 254 and _EMAIL_RE.fullmatch(value) is not None

def is_url(value: str, *, schemes: tuple[str, ...] = ("http", "https")) -> bool:
    try:
        parsed = urlsplit(str(value).strip())
        return parsed.scheme.lower() in schemes and bool(parsed.hostname) and " " not in parsed.netloc
    except (TypeError, ValueError):
        return False

def is_ip(value: str) -> bool:
    try:
        ipaddress.ip_address(str(value).strip())
        return True
    except ValueError:
        return False

def is_ipv4(value: str) -> bool:
    try:
        return isinstance(ipaddress.ip_address(str(value).strip()), ipaddress.IPv4Address)
    except ValueError:
        return False

def is_ipv6(value: str) -> bool:
    try:
        return isinstance(ipaddress.ip_address(str(value).strip()), ipaddress.IPv6Address)
    except ValueError:
        return False

def is_uuid(value: str) -> bool:
    try:
        uuid.UUID(str(value).strip())
        return True
    except (ValueError, AttributeError, TypeError):
        return False

def is_json(value: str) -> bool:
    try:
        json.loads(value)
        return True
    except (TypeError, ValueError):
        return False

def is_slug(value: str) -> bool:
    return _SLUG_RE.fullmatch(str(value)) is not None

def is_hex_color(value: str) -> bool:
    return _HEX_RE.fullmatch(str(value).strip()) is not None

def is_port(value: int | str) -> bool:
    try:
        port = int(value)
        return 1 <= port <= 65535
    except (TypeError, ValueError):
        return False

def password_strength(value: str) -> dict[str, object]:
    """Return a simple local strength estimate; it is not a breach check."""
    password = str(value)
    checks = {
        "length": len(password) >= 12,
        "lowercase": any(ch.islower() for ch in password),
        "uppercase": any(ch.isupper() for ch in password),
        "digit": any(ch.isdigit() for ch in password),
        "symbol": any(not ch.isalnum() and not ch.isspace() for ch in password),
    }
    score = sum(checks.values())
    label = ("very weak", "weak", "fair", "good", "strong", "very strong")[score]
    return {"score": score, "label": label, "checks": checks}
