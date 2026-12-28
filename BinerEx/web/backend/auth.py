"""HMAC-SHA256 signed payloads with strict input and expiry validation.

These tokens are signed, not encrypted. Never put secrets in their payload.
"""
import base64
import hashlib
import hmac
import json
import math
import time


def _secret_bytes(secret):
    if isinstance(secret, str):
        secret = secret.encode("utf-8")
    if not isinstance(secret, bytes) or not secret:
        raise ValueError("secret must be a non-empty str or bytes value")
    return secret


def sign(payload, secret):
    """Sign a JSON object and return a compact URL-safe token."""
    if not isinstance(payload, dict):
        raise TypeError("payload must be a dictionary")
    key = _secret_bytes(secret)
    raw = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    body = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    signature = hmac.new(key, body.encode("ascii"), hashlib.sha256).hexdigest()
    return body + "." + signature


def verify(token, secret, *, now=None):
    """Return the verified payload, or None for invalid/expired tokens."""
    try:
        key = _secret_bytes(secret)
        if not isinstance(token, str):
            return None
        body, signature = token.rsplit(".", 1)
        if not body or len(signature) != 64:
            return None
        expected = hmac.new(
            key, body.encode("ascii"), hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(signature, expected):
            return None
        padded = body + "=" * ((4 - len(body) % 4) % 4)
        raw = base64.b64decode(
            padded.encode("ascii"), altchars=b"-_", validate=True
        )
        value = json.loads(raw.decode("utf-8"))
        if not isinstance(value, dict):
            return None
        if "exp" in value:
            expiry = float(value["exp"])
            if not math.isfinite(expiry) or expiry <= (time.time() if now is None else now):
                return None
        return value
    except (ValueError, TypeError, UnicodeError, json.JSONDecodeError, OverflowError):
        return None
