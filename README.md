<div align="center">

<img src="image.png" width="180" alt="BinerEx logo">

# ⚡ BinerEx

### HERE'S THE FUTURE.

**A modular Python toolkit. Built to make everyday development cleaner, faster, and more expressive.**

[![PyPI version](https://img.shields.io/pypi/v/binerex?style=for-the-badge&color=805AD5)](https://pypi.org/project/binerex/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/github/actions/workflow/status/hirad990/BinerEx/test.yml?branch=master&style=for-the-badge&logo=github-actions&label=tests)](https://github.com/hirad990/BinerEx/actions)
[![License](https://img.shields.io/badge/license-not--specified-lightgrey?style=for-the-badge)](https://github.com/hirad990/BinerEx)

[Documentation](#-modules) · [Quick start](#-quick-start) · [Examples](#-examples) · [Report an issue](https://github.com/hirad990/BinerEx/issues)

</div>

---

## ✨ What is BinerEx?

BinerEx is a dependency-free Python utility toolkit that brings commonly needed helpers into one consistent package. It combines a compact functional core with dedicated modules for text processing, collections, validation, password hashing, filesystem operations, terminal output, configuration, timing, mathematics, geometry, and desktop interfaces.

- **Modular:** import only the tools your project needs.
- **Lightweight:** no mandatory third-party runtime dependencies.
- **Unicode-friendly:** practical text helpers work with non-ASCII text.
- **Cross-platform:** designed for Windows, Linux, and macOS.
- **Lazy imports:** desktop modules are not loaded when you only import the package core.

## 📦 Installation

\`\`\`bash
python -m pip install binerex
\`\`\`

Upgrade:

\`\`\`bash
python -m pip install --upgrade binerex
\`\`\`

BinerEx 1.0.0 requires **Python 3.10 or newer**.

## 🚀 Quick start

\`\`\`python
from BinerEx import text, collections, validators, crypto

# Unicode-friendly text tools
print(text.slugify("Hello, BinerEx World!"))
print(text.camel_case("hello_world"))
print(text.word_count("Build something remarkable."))

# Collection helpers
print(collections.chunk([1, 2, 3, 4, 5], 2))
print(collections.unique([1, 1, 2, 3, 3]))

# Validate common input
print(validators.is_email("developer@example.com"))
print(validators.is_url("https://example.com"))

# Hash and verify a password
stored_hash = crypto.hash_password("correct horse battery staple")
print(crypto.verify_password("correct horse battery staple", stored_hash))
\`\`\`

## 🧩 Modules

| Module | What it provides |
|---|---|
| \`BinerEx.text\` | Unicode-aware word tools, case conversion, slugify, truncation, masking, wrapping, palindrome checks |
| \`BinerEx.collections\` | Chunking, flattening, grouping, partitioning, unique values, deep merge, pick/omit |
| \`BinerEx.validators\` | Email, URL, IP, UUID, JSON, slug, color and port validation |
| \`BinerEx.crypto\` | SHA-256/SHA-512, file checksums, secure tokens, scrypt password hashing |
| \`BinerEx.timing\` | Stopwatch, laps, duration formatting and callable timing |
| \`BinerEx.decorators\` | Retry with backoff, memoization, deprecation warnings, call counting and timing |
| \`BinerEx.filesystem\` | Atomic text/JSON writes, safe paths, file discovery, size formatting and checksums |
| \`BinerEx.console\` | ANSI color, RGB and gradient text, boxes, progress bars and a small Console class |
| \`BinerEx.config\` | Simple .env loading and typed environment-backed configuration |
| \`BinerEx.math\` | Numeric helpers and geometric shapes |
| \`BinerEx.utils\` | Convenience facade for frequently used text, collection and filesystem methods |
| \`BinerEx.color\` | Legacy ANSI color constants |
| \`BinerEx.font\` | Unicode font-style transformations |
| \`BinerEx.db\` | Legacy JSON file database with a query-like API |
| \`BinerEx.system\` | Platform, file, clipboard and event-bus helpers |
| \`BinerEx.graphic\` | Tkinter-based desktop widgets and windows |

The package core also retains the original helpers: \`parse\`, \`foreach\`, \`do_while\`, \`map_\`, \`filter_\`, \`reduce_\`, \`find_\`, \`some_\`, \`every_\`, \`ClassMaker\`, and more.

## 💡 Examples

### Text transformations

\`\`\`python
from BinerEx import text

text.snake_case("BinerExPowerTools")  # "biner_ex_power_tools"
text.kebab_case("A Beautiful Project") # "a-beautiful-project"
text.truncate("A long description", 10) # "A long des…"
text.mask("1234567890", visible_start=2, visible_end=2) # "12******90"
text.is_palindrome("Never odd or even") # True
\`\`\`

### Password hashing

\`\`\`python
from BinerEx.crypto import hash_password, verify_password

encoded = hash_password("use-a-long-unique-password")
assert verify_password("use-a-long-unique-password", encoded)
assert not verify_password("another-password", encoded)
\`\`\`

BinerEx uses Python's built-in **scrypt** password-hashing implementation. Password hashes are salted and should be stored as returned; do not replace them with a fast hash such as plain SHA-256.

### Stopwatch

\`\`\`python
from BinerEx.timing import Stopwatch, format_duration

with Stopwatch() as watch:
    result = sum(range(1_000_000))

print(format_duration(watch.elapsed))
\`\`\`

### Environment configuration

\`\`\`python
from BinerEx.config import Config, load_env

load_env(".env")  # existing process variables are not overwritten by default
settings = Config(prefix="APP_")

debug = settings.get_bool("DEBUG", default=False)
port = settings.get_int("PORT", default=8000)
secret = settings.require("SECRET_KEY")
\`\`\`

### Safe path joining and atomic JSON writes

\`\`\`python
from BinerEx.filesystem import safe_join, write_json, read_json

destination = safe_join("data", "users", "settings.json")
write_json(destination, {"theme": "dark", "language": "en"})
settings = read_json(destination)
\`\`\`

### Terminal output

\`\`\`python
from BinerEx.console import Console, gradient, progress_bar

print(gradient("BINEREX", enabled=True))
print(progress_bar(7, 10))
console = Console()
console.success("Build completed")
console.info("Ready for the next task")
\`\`\`

### Geometry and math

\`\`\`python
from BinerEx.math import Circle, Rectangle, Triangle, clamp, lerp

print(Circle(5).area())
print(Rectangle(8, 3).perimeter())
print(Triangle(3, 4, 5).area())
print(clamp(120, 0, 100))
print(lerp(0, 100, 0.25))
\`\`\`

## 🖥️ Command line

After installation:

\`\`\`bash
binerex --version
binerex info
binerex slugify "A Beautiful Project"
\`\`\`

You can also run the package with:

\`\`\`bash
python -m BinerEx --version
\`\`\`

## 🔐 Security notes

- The new \`BinerEx.crypto\` password API uses salted scrypt hashes; it does **not** provide general-purpose file encryption.
- The legacy \`BinerEx.db.Database\` storage format uses a repeating XOR operation with Base64 encoding. That is **obfuscation, not secure encryption**. Do not store passwords, API keys, personal records, or other sensitive data in it.
- \`BinerEx.system.run\` executes operating-system commands. Only pass commands and arguments that your application intentionally trusts.
- \`BinerEx.filesystem.safe_join\` helps constrain paths beneath a chosen root, but applications should still apply their own permissions and access-control rules.

## 🧪 Development

\`\`\`bash
git clone https://github.com/hirad990/BinerEx.git
cd BinerEx
python -m pip install -e ".[test]"
python -m pytest
\`\`\`

The GitHub Actions test workflow checks Python 3.10, 3.11, 3.12 and 3.13.

## 📤 Publishing

Releases are built as a wheel and source distribution, tested, and checked with Twine before the PyPI publishing job. The publishing workflow uses **PyPI Trusted Publishing (OIDC)** rather than a long-lived API token.

To publish a first release, the maintainer must configure a pending GitHub Actions publisher in their PyPI account:

- PyPI project name: \`binerex\`
- GitHub owner: \`hirad990\`
- GitHub repository: \`BinerEx\`
- Workflow filename: \`release.yml\`
- GitHub environment: \`pypi\`

Then run the \`Release to PyPI\` workflow from GitHub Actions or push a version tag such as \`v1.0.0\`. PyPI creates the project on the first successful trusted publish. A pending publisher does not reserve the project name until that first publish.

## 🧭 Project

- **Repository:** https://github.com/hirad990/BinerEx
- **Issues:** https://github.com/hirad990/BinerEx/issues
- **Package:** https://pypi.org/project/binerex/

<div align="center">

**THE FUTURE ISN'T WAITING. WE'RE BUILDING IT.**

© BINEREX — ENGINEERED FOR WHAT'S NEXT.

</div>
