# BinerEx 2.1.0

> **Release status:** 2.1.0 is under review in a draft pull request and has not been published to PyPI. The current PyPI install may still provide 2.0.0. To test this branch before release, install it directly from GitHub:
>
> ```bash
> python -m pip install "git+https://github.com/hirad990/BinerEx.git@refactor/engineering-quality#egg=binerex[crypto]"
> ```

A Python toolkit that combines the original utility API with a lightweight WSGI foundation, mathematics helpers, and a growing set of domain modules.

[![PyPI](https://img.shields.io/pypi/v/binerex)](https://pypi.org/project/binerex/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](https://www.python.org/)
[![Tests](https://github.com/hirad990/BinerEx/actions/workflows/test.yml/badge.svg?branch=master)](https://github.com/hirad990/BinerEx/actions)

- Documentation: https://hirad990.github.io/BinerEx/
- Repository: https://github.com/hirad990/BinerEx
- PyPI: https://pypi.org/project/binerex/

## Important scope note

The package contains 200 importable module paths in its feature catalogue. **That number is a module count, not a claim that there are 200 independent, production-ready implementations.** Several catalogue entries still use shared generic adapters. Their presence and importability do not imply that they implement the full domain suggested by their names. The project is replacing those adapters with tested, purpose-built APIs over time. See the changelog and module source before relying on a module in production.

The APIs explicitly implemented and tested in this release line include the legacy utility toolkit, HTML/CSS/template helpers, a small WSGI application and router, HMAC-signed payloads, sessions/CSRF/rate-limit helpers, selected mathematics functions, strict JSON helpers, bounded synchronous HTTP requests, and optional Fernet authenticated encryption.

## Installation

```bash
python -m pip install --upgrade binerex
```

For authenticated encryption support:

```bash
python -m pip install "binerex[crypto]"
```

## Quick start

```python
from BinerEx import text, collections, crypto

print(text.slugify("Build the future with BinerEx"))
print(collections.chunk([1, 2, 3, 4, 5], 2))

stored = crypto.hash_password("a long unique passphrase")
assert crypto.verify_password("a long unique passphrase", stored)
```

## JSON

```python
from BinerEx.data.json import dumps, loads

encoded = dumps({"name": "BinerEx", "active": True}, pretty=True)
decoded = loads(encoded)
```

The parser rejects duplicate object keys by default. Serialization rejects non-standard NaN and Infinity values.

## Authenticated encryption

```python
from BinerEx.security.encryption import generate_key, encrypt, decrypt

key = generate_key()
token = encrypt("confidential application data", key)
plaintext = decrypt(token, key)
```

This API uses Fernet from the optional `cryptography` dependency. Keep keys outside source control, back them up securely, and plan key rotation. Losing the key means losing access to encrypted data. No custom or fallback cipher is used.

## HTTP client

```python
from BinerEx.network.http import get

response = get(
    "https://example.com/",
    timeout=5,
    max_bytes=500_000,
)
print(response["status"])
print(response["body"].decode("utf-8", errors="replace"))
```

The client uses Python's `urllib`, returns HTTP error responses as response objects, and enforces a response-size limit. Network and timeout failures raise exceptions. Do not send secrets to untrusted hosts.

## WSGI application

```python
from BinerEx.web.backend.app import Application
from BinerEx.web.backend.responses import Response

app = Application()

@app.get("/hello/{name}")
def hello(request, name):
    return Response.json({"message": f"Hello, {name}!"})
```

Run it with a WSGI server:

```python
from wsgiref.simple_server import make_server
from myapp import app

with make_server("127.0.0.1", 8000, app) as server:
    server.serve_forever()
```

This is a small WSGI foundation, not a complete production deployment stack. Add application-specific authorization, logging, observability, secure configuration, and operational safeguards.

## Mathematics

```python
from BinerEx.math.algebra import solve_quadratic
from BinerEx.math.calculus import derivative, integrate
from BinerEx.math.matrix import multiply
from BinerEx.math.statistics import describe

print(solve_quadratic(1, -3, 2))
print(derivative(lambda x: x * x, 3))
print(integrate(lambda x: x * x, 0, 1))
print(multiply([[1, 2]], [[3], [4]]))
print(describe([2, 4, 4, 8]))
```

## Module catalogue

Use the registry to inspect and import catalogue entries:

```python
from BinerEx.module_registry import list_modules, load_module, verify_modules, module_report

print(len(list_modules()))
module = load_module("BinerEx.web.frontend.html")
print(verify_modules())

# See which catalogue entries are generic adapters.
report = module_report()
print(report["generic_adapters"], report["module_specific"])
```

The registry verifies importability only. It is not a feature-completeness or production-readiness audit.

## Security notes

- HMAC tokens and signed sessions provide integrity, not confidentiality. Do not put secrets in their payloads.
- Fernet encryption is available only through the `crypto` extra. Protect and rotate keys appropriately.
- The legacy `BinerEx.db.Database` XOR storage format is obfuscation, not encryption. Never store secrets in it.
- CSRF, CORS, rate limiting, and sanitization helpers are building blocks, not a complete security audit.
- `BinerEx.system.run` executes operating-system commands. Only pass commands your application intentionally trusts.
- Review each module's implementation and limitations before using it with untrusted input or in production.

## Development

```bash
git clone https://github.com/hirad990/BinerEx.git
cd BinerEx
python -m pip install -e ".[dev,test]"
python -m compileall -q BinerEx
python -m pytest
python -m build
python -m twine check dist/*
```

## License

See the repository license file.
