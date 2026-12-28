# Changelog

## Unreleased — 2.1.0

- Corrected the project description: importable module paths are not automatically equivalent to distinct, fully implemented features.
- Replaced the generic JSON adapter with strict JSON serialization and parsing helpers, including duplicate-key rejection.
- Implemented authenticated Fernet encryption as an explicit optional extra; no insecure fallback is provided.
- Implemented a bounded synchronous HTTP client using the Python standard library.
- Hardened HMAC token input validation and expiration handling.
- Expanded tests for real module behavior and security edge cases.
- Release remains gated on the complete CI matrix and review of remaining generic feature adapters.

## 2.0.0

- Expanded BinerEx into a modular Python development framework.
- Added 200 importable module paths across web frontend, web backend, mathematics, data, security, networking, and developer tooling. Some paths use shared generic adapters and should not be interpreted as 200 independent implementations.
- Added WSGI application, route matching, request/response types, middleware, HTML/CSS helpers, templates, and state store.
- Added signed-token, signed-session, CSRF, CORS, SQLite transaction, and in-memory rate-limit helpers.
- Added mathematics modules for algebra, calculus, integration, matrices, statistics, probability, finance, geometry, and more.
- Added module registry, CLI self-check, docs, examples, and v2 test coverage.
- Preserved the original 1.x helper API and utility modules.
