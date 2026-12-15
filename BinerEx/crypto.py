"""Cryptographic primitives built on Python's standard library.

This module deliberately does not implement custom encryption algorithms.
"""
from __future__ import annotations
import hashlib
import hmac
import secrets
import string
from pathlib import Path
from typing import Union

def sha256(value: Union[str, bytes]) -> str:
    data = value.encode("utf-8") if isinstance(value, str) else bytes(value)
    return hashlib.sha256(data).hexdigest()

def sha512(value: Union[str, bytes]) -> str:
    data = value.encode("utf-8") if isinstance(value, str) else bytes(value)
    return hashlib.sha512(data).hexdigest()

def file_sha256(path: Union[str, Path], *, chunk_size: int = 1024 * 1024) -> str:
    if chunk_size < 1:
        raise ValueError("chunk_size must be >= 1")
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(chunk_size), b""):
            digest.update(block)
    return digest.hexdigest()

def secure_token(nbytes: int = 32) -> str:
    if nbytes < 1:
        raise ValueError("nbytes must be >= 1")
    return secrets.token_urlsafe(nbytes)

def random_string(length: int = 24, *, alphabet: str | None = None) -> str:
    if length < 0:
        raise ValueError("length must be >= 0")
    if alphabet is None:
        alphabet = string.ascii_letters + string.digits
    if not alphabet:
        raise ValueError("alphabet cannot be empty")
    return "".join(secrets.choice(alphabet) for _ in range(length))

def compare_digest(left: str | bytes, right: str | bytes) -> bool:
    if isinstance(left, str) != isinstance(right, str):
        return False
    return hmac.compare_digest(left.encode("utf-8") if isinstance(left, str) else left,
                                right.encode("utf-8") if isinstance(right, str) else right)

def hash_password(password: str, *, n: int = 2**14, r: int = 8, p: int = 1,
                  salt_bytes: int = 16, dklen: int = 64) -> str:
    """Hash a password with scrypt and a random salt; returns a versioned string."""
    if not isinstance(password, str) or not password:
        raise ValueError("password must be a non-empty string")
    if n < 2**12 or n > 2**16 or n & (n - 1):
        raise ValueError("n must be a power of two between 2**12 and 2**16")
    if not 1 <= r <= 8 or not 1 <= p <= 4:
        raise ValueError("r must be 1..16 and p must be 1..4")
    if not 16 <= salt_bytes <= 64 or not 16 <= dklen <= 128:
        raise ValueError("salt_bytes and dklen are outside the supported range")
    salt = secrets.token_bytes(salt_bytes)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=dklen)
    return "$".join(("scrypt", str(n), str(r), str(p), salt.hex(), digest.hex()))

def verify_password(password: str, encoded: str) -> bool:
    """Verify a value produced by hash_password; malformed values return False."""
    try:
        algorithm, n_s, r_s, p_s, salt_hex, digest_hex = encoded.split("$")
        if algorithm != "scrypt":
            return False
        n, r, p = int(n_s), int(r_s), int(p_s)
        salt, expected = bytes.fromhex(salt_hex), bytes.fromhex(digest_hex)
        if not (2**12 <= n <= 2**16 and n & (n - 1) == 0):
            return False
        if not (1 <= r <= 8 and 1 <= p <= 4 and 16 <= len(salt) <= 64 and 16 <= len(expected) <= 128):
            return False
        actual = hashlib.scrypt(str(password).encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=len(expected))
        return hmac.compare_digest(actual, expected)
    except (AttributeError, TypeError, ValueError, MemoryError):
        return False
