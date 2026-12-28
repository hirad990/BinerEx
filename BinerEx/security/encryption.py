"""Authenticated symmetric encryption using Fernet.

Install the optional dependency with: pip install 'binerex[crypto]'.
Fernet provides authenticated encryption; this module deliberately does not
invent a cryptographic construction or silently fall back to obfuscation.
"""
NAME = "encryption"
CATEGORY = "security"


def _fernet(key):
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:
        raise ImportError(
            "Fernet support requires the optional dependency; install binerex[crypto]"
        ) from exc
    if isinstance(key, str):
        key = key.encode("ascii")
    if not isinstance(key, bytes):
        raise TypeError("key must be bytes or a URL-safe base64 string")
    return Fernet(key)


def generate_key():
    """Generate a new URL-safe Fernet key. Store it outside source control."""
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:
        raise ImportError(
            "Fernet support requires the optional dependency; install binerex[crypto]"
        ) from exc
    return Fernet.generate_key()


def encrypt(value, key):
    """Encrypt text or bytes and return a URL-safe authenticated token."""
    if isinstance(value, str):
        value = value.encode("utf-8")
    if not isinstance(value, bytes):
        raise TypeError("value must be str or bytes")
    return _fernet(key).encrypt(value)


def decrypt(token, key, *, decode=True):
    """Authenticate and decrypt a token; invalid tokens raise InvalidToken."""
    from cryptography.fernet import InvalidToken

    if isinstance(token, str):
        token = token.encode("ascii")
    if not isinstance(token, bytes):
        raise TypeError("token must be bytes or a URL-safe token string")
    plaintext = _fernet(key).decrypt(token)
    return plaintext.decode("utf-8") if decode else plaintext


def describe():
    return {
        "category": CATEGORY,
        "module": NAME,
        "qualified_name": "security.encryption",
        "algorithm": "Fernet (AES-128-CBC + HMAC-SHA256)",
        "dependency": "cryptography",
    }


def normalize(value):
    if not isinstance(value, (str, bytes)):
        raise TypeError("value must be str or bytes")
    return value


def validate(value):
    return isinstance(value, (str, bytes))


def build(value=None, *, key):
    return encrypt(value, key)


__all__ = [
    "NAME", "CATEGORY", "describe", "normalize", "validate",
    "generate_key", "encrypt", "decrypt", "build",
]
