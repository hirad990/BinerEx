"""Small synchronous HTTP client built on Python's urllib standard library."""
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

NAME = "http"
CATEGORY = "network"
DEFAULT_TIMEOUT = 10
DEFAULT_MAX_BYTES = 2 * 1024 * 1024


def request(url, *, method="GET", headers=None, data=None,
            timeout=DEFAULT_TIMEOUT, max_bytes=DEFAULT_MAX_BYTES):
    """Perform an HTTP request and return status, headers and raw body bytes.

    HTTP error responses are returned normally. Network and timeout failures
    raise URLError/TimeoutError. Responses larger than max_bytes are rejected.
    """
    if not isinstance(url, str) or not url.startswith(("http://", "https://")):
        raise ValueError("url must be an absolute http:// or https:// URL")
    if timeout <= 0 or max_bytes < 1:
        raise ValueError("timeout and max_bytes must be positive")
    if isinstance(data, str):
        data = data.encode("utf-8")
    if data is not None and not isinstance(data, bytes):
        raise TypeError("data must be str, bytes, or None")
    req = Request(
        url,
        data=data,
        headers=dict(headers or {}),
        method=str(method).upper(),
    )
    try:
        response = urlopen(req, timeout=timeout)
    except HTTPError as exc:
        response = exc
    with response:
        body = response.read(max_bytes + 1)
        if len(body) > max_bytes:
            raise ValueError(f"response exceeds max_bytes ({max_bytes})")
        return {
            "status": response.status,
            "reason": response.reason,
            "headers": dict(response.headers.items()),
            "body": body,
            "url": response.geturl(),
        }


def get(url, **options):
    return request(url, method="GET", **options)


def post(url, data=None, **options):
    return request(url, method="POST", data=data, **options)


def describe():
    return {
        "category": CATEGORY,
        "module": NAME,
        "qualified_name": "network.http",
        "implementation": "urllib.request",
    }


def normalize(value):
    if not isinstance(value, str):
        raise TypeError("URL must be a string")
    return value.strip()


def validate(value):
    return isinstance(value, str) and value.startswith(("http://", "https://"))


def build(value=None, **options):
    if value is None:
        raise ValueError("an absolute URL is required")
    return request(value, **options)


__all__ = [
    "NAME", "CATEGORY", "DEFAULT_TIMEOUT", "DEFAULT_MAX_BYTES",
    "describe", "normalize", "validate", "request", "get", "post", "build",
]
