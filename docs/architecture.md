# BinerEx 2.0.0 architecture

## Package layout

- Web frontend: 50 UI, HTML, CSS, forms, template, accessibility, and client utility modules.
- Web backend: 50 server, HTTP, routing, request, response, persistence, security, and operations modules.
- Mathematics: 30 numerical and mathematical modules, alongside the original geometry API.
- Data: 20 serialization, structure, query, and transformation modules.
- Security: 15 security-focused modules.
- Networking: 15 networking modules.
- Developer tools: 20 development and diagnostics modules.

## Import policy

Feature modules are imported on demand. BinerEx.module_registry is the source of truth for the 200 feature modules and can import each one for an installation check.

## Web runtime

The backend uses WSGI-compatible callables. Application dispatches Request objects through named routes and a middleware chain, then converts results to Response objects. HTML rendering and templates escape text values, while raw nested markup remains the caller's responsibility.

## Compatibility

The 1.x root helper functions and original utility modules remain available. The math package retains the original shapes and utility exports.
