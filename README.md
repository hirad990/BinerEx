<div align="center">

<img src="image.png" width="180" alt="BinerEx logo">

# ⚡ BinerEx 2.0.0

### HERE'S THE FUTURE.

**A modular Python development framework — 200 importable feature modules, one consistent toolkit.**

[![PyPI](https://img.shields.io/pypi/v/binerex?style=for-the-badge&color=805AD5)](https://pypi.org/project/binerex/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Modules](https://img.shields.io/badge/modules-200-0EA5E9?style=for-the-badge)](https://github.com/hirad990/BinerEx)
[![Tests](https://img.shields.io/github/actions/workflow/status/hirad990/BinerEx/test.yml?branch=master&style=for-the-badge&logo=github-actions&label=tests)](https://github.com/hirad990/BinerEx/actions)

[Documentation website](https://hirad990.github.io/BinerEx/) · [Try BinerEx online](https://hirad990.github.io/BinerEx/playground.html) · [AI-friendly guide](https://hirad990.github.io/BinerEx/ai-guide.html) · [مستندات فارسی](https://hirad990.github.io/BinerEx/fa/index.html) · [Quick start](#quick-start) · [Web development](#web-development) · [Mathematics](#mathematics) · [Module catalogue](#module-catalogue)

</div>

---

## What is BinerEx?

BinerEx is a dependency-free Python development framework. Version 2.0 expands the original utility toolkit into frontend and backend web development, mathematics, data processing, security, networking, and developer tooling while preserving the original 1.x helper APIs.

- **200 new importable feature modules:** exactly 50 frontend, 50 backend, and 100 cross-discipline modules.
- **Web foundation:** HTML/CSS helpers, templates, route matching, WSGI application, request/response primitives, middleware, HMAC-signed tokens, sessions, CSRF, CORS, SQLite transactions, and rate limiting.
- **Expanded mathematics:** algebra, calculus, numerical integration, linear algebra, matrices, statistics, probability, finance, geometry, vectors, and more.
- **No mandatory third-party runtime dependencies:** based on the Python standard library.
- **Lazy imports:** optional desktop modules remain unloaded unless requested.
- **Python 3.10+:** cross-platform package with typed-package marker.

## Installation

~~~bash
python -m pip install --upgrade binerex
~~~

## Quick start

~~~python
from BinerEx import text, collections, crypto
from BinerEx.module_registry import verify_modules

print(text.slugify("Build the future with BinerEx"))
print(collections.chunk([1, 2, 3, 4, 5], 2))

stored = crypto.hash_password("a long unique passphrase")
assert crypto.verify_password("a long unique passphrase", stored)

print(verify_modules())
~~~

## Web development

### Backend: WSGI application

~~~python
from BinerEx.web.backend.app import Application
from BinerEx.web.backend.responses import Response

app = Application()

@app.get("/hello/{name}")
def hello(request, name):
    return Response.json({"message": f"Hello, {name}!"})
~~~

Run it with a WSGI server:

~~~python
from wsgiref.simple_server import make_server
from myapp import app

with make_server("127.0.0.1", 8000, app) as server:
    server.serve_forever()
~~~

The backend foundation includes named route parameters, WSGI request parsing, response helpers, middleware composition, signed session serialization, CSRF helpers, CORS headers, SQLite transaction helpers, and a sliding-window in-memory rate limiter. The included app is deliberately small: deploy behind a production-grade WSGI server and add app-specific authentication, authorization, logging, observability, and operational safeguards.

### Frontend: HTML, CSS and templates

~~~python
from BinerEx.web.frontend.html import document, element, text_element
from BinerEx.web.frontend.css import rule
from BinerEx.web.frontend.templates import render

page = document("Hello", element("main", text_element("h1", "BinerEx")))
card_css = rule(".card", {"padding": "1rem", "border_radius": "12px"})
html_page = render("<h1>$title</h1>", {"title": "Hello, web"})
~~~

Text and template values are escaped. Raw HTML passed as an element's content is intentionally treated as markup to support nested elements; escape untrusted content with text_element or escape. Validate user-provided CSS selectors, URLs, and JavaScript according to your application's security policy.

## Mathematics

~~~python
from BinerEx.math.algebra import solve_quadratic
from BinerEx.math.calculus import derivative, integrate
from BinerEx.math.matrix import multiply, transpose
from BinerEx.math.statistics import describe

print(solve_quadratic(1, -3, 2))
print(derivative(lambda x: x*x, 3))
print(integrate(lambda x: x*x, 0, 1))
print(multiply([[1, 2]], [[3], [4]]))
print(describe([2, 4, 4, 8]))
~~~

## Module catalogue

| Area | Module families | Count |
|---|---|---:|
| Web frontend | accessibility, animations, assets, CSS, forms, HTML, routing, SEO, templates, state, SVG, themes, and more | 50 |
| Web backend | WSGI app, API, auth, routing, requests, responses, middleware, database, sessions, CORS, CSRF, jobs, and more | 50 |
| Mathematics | arithmetic, algebra, calculus, combinatorics, complex numbers, geometry, integration, matrices, probability, statistics, vectors, and more | 30 |
| Data | JSON, CSV, XML, TOML, schemas, tables, queries, pipelines, graphs, compression, encoding, and more | 20 |
| Security | audit, certificates, hashing, HMAC, password tooling, policies, sanitization, signatures, tokens, and more | 15 |
| Networking | HTTP, URL, DNS, sockets, multipart, retries, proxies, WebSocket helpers, and more | 15 |
| Developer tools | benchmarks, profiling, testing, fixtures, plugins, introspection, typing, metadata, packaging, diagnostics, scaffolding, and more | 20 |

Discover and load modules programmatically:

~~~python
from BinerEx.module_registry import list_modules, load_module, verify_modules

print(len(list_modules()))  # 200
html_tools = load_module("BinerEx.web.frontend.html")
print(verify_modules())
~~~

Every feature module exposes a common API (describe, normalize, validate, build). Modules with deeper domain behavior additionally expose focused APIs documented in their module source and examples. The catalogue can be imported and verified with binerex check.

## CLI

~~~bash
binerex --version
binerex info
binerex modules
binerex check
binerex slugify "A Beautiful Project"
~~~

## Security notes

- BinerEx.crypto password hashing uses salted scrypt. Do not replace password hashing with a fast digest.
- The web token and session helpers use HMAC signatures, not encryption. Keep high-entropy secrets outside source control and enforce your own expiry/rotation policy.
- CSRF, CORS, rate limiting, and sanitization helpers are building blocks, not a complete security audit.
- The legacy BinerEx.db.Database XOR storage format is obfuscation, not encryption. Never store secrets in it.
- BinerEx.system.run executes operating-system commands; only run commands your application intentionally trusts.
- The WSGI app and in-memory rate limiter are lightweight foundations, not substitutes for hardened production infrastructure.

## Development

~~~bash
git clone https://github.com/hirad990/BinerEx.git
cd BinerEx
python -m pip install -e ".[dev]"
python -m compileall -q BinerEx
python -m pytest
python -m build
python -m twine check dist/*
~~~

## Project

- Repository: https://github.com/hirad990/BinerEx
- PyPI: https://pypi.org/project/binerex/
- Issues: https://github.com/hirad990/BinerEx/issues

<div align="center">

**THE FUTURE ISN'T WAITING. WE'RE BUILDING IT.**

© BINEREX — ENGINEERED FOR WHAT'S NEXT.

</div>
