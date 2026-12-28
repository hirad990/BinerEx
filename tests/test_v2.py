from __future__ import annotations
import io
import pytest
from BinerEx import __version__
from BinerEx.module_registry import MODULES, WEB_FRONTEND_MODULES, WEB_BACKEND_MODULES, verify_modules, module_report
from BinerEx.web.frontend.html import document, element, text_element
from BinerEx.web.frontend.css import rule, minify
from BinerEx.web.frontend.templates import render
from BinerEx.web.backend.app import Application
from BinerEx.web.backend.responses import Response
from BinerEx.web.backend.rate_limit import RateLimiter
from BinerEx.web.backend.csrf import generate, verify
from BinerEx.web.backend.sessions import dumps, loads
from BinerEx.web.backend.auth import sign, verify as verify_token
from BinerEx.math.algebra import solve_quadratic
from BinerEx.math.calculus import derivative, integrate
from BinerEx.math.matrix import multiply
from BinerEx.math.statistics import describe
from BinerEx.data.json import dumps as json_dumps, loads as json_loads
from BinerEx.network.http import validate as validate_url


def test_version_and_catalogue():
    assert __version__ == "2.1.0"
    assert len(MODULES) == 200
    assert len(WEB_FRONTEND_MODULES) == 50
    assert len(WEB_BACKEND_MODULES) == 50
    assert verify_modules() == {"total": 200, "frontend": 50, "backend": 50, "core": 100, "loaded": 200}\n    report = module_report()\n    assert report["total"] == 200\n    assert report["generic_adapters"] > 0\n    assert report["module_specific"] + report["generic_adapters"] == 200


def test_frontend_escapes_text_and_attributes():
    assert text_element("p", "<safe>") == "<p>&lt;safe&gt;</p>"
    assert "onclick" not in element("div", "ok", attrs={"onclick": "alert(1)"})
    assert "BinerEx" in document("BinerEx", "<main></main>")
    assert rule(".card", {"padding": "1rem"}) == ".card{padding:1rem}"
    assert minify(".x { color: red; }") == ".x{color:red;}"
    assert render("<h1>$title</h1>", {"title": "<x>"}) == "<h1>&lt;x&gt;</h1>"


def test_backend_wsgi_app():
    app = Application()

    @app.get("/users/{user_id}")
    def user(request, user_id):
        return Response.json({"id": user_id})

    captured = {}

    def start(status, headers):
        captured.update(status=status, headers=dict(headers))

    body = b"".join(app({
        "REQUEST_METHOD": "GET",
        "PATH_INFO": "/users/42",
        "QUERY_STRING": "",
        "CONTENT_LENGTH": "0",
        "wsgi.input": io.BytesIO(),
    }, start))
    assert captured["status"].startswith("200")
    assert b'"id":"42"' in body


def test_math_modules():
    assert solve_quadratic(1, -3, 2) == [1.0, 2.0]
    assert derivative(lambda x: x*x, 3) == pytest.approx(6, abs=1e-4)
    assert integrate(lambda x: x, 0, 1) == pytest.approx(.5, abs=1e-4)
    assert multiply([[1, 2]], [[3], [4]]) == [[11]]
    assert describe([1, 2, 3])["mean"] == 2


def test_security_and_backend_helpers():
    token = generate("secret")
    assert verify(token, "secret")
    assert not verify(token, "wrong")
    session = dumps({"user_id": 7}, "secret")
    assert loads(session, "secret") == {"user_id": 7}
    assert loads(session, "wrong") is None
    limiter = RateLimiter(2, 10)
    assert limiter.allow("u", now=0)
    assert limiter.allow("u", now=1)
    assert not limiter.allow("u", now=2)
    assert limiter.allow("u", now=11)


def test_hmac_token_validation_and_expiry():
    token = sign({"sub": "user-1", "exp": 100}, "test-secret")
    assert verify_token(token, "test-secret", now=99) == {"sub": "user-1", "exp": 100}
    assert verify_token(token, "test-secret", now=100) is None
    assert verify_token(token, "wrong-secret", now=99) is None
    assert verify_token("not-a-token", "test-secret") is None
    with pytest.raises(ValueError):
        sign({"sub": "x"}, "")
    with pytest.raises(TypeError):
        sign(["not", "an", "object"], "test-secret")


def test_json_helpers_reject_duplicate_keys_and_nonstandard_numbers():
    assert json_dumps({"ok": True}) == '{"ok":true}'
    assert json_loads('{"ok":true}') == {"ok": True}
    with pytest.raises(ValueError, match="duplicate JSON key"):
        json_loads('{"role":"user","role":"admin"}')
    with pytest.raises(ValueError):
        json_dumps({"not_a_number": float("nan")})
    with pytest.raises(ValueError, match="non-standard JSON constant"):
        json_loads('{"value":NaN}')


def test_network_http_url_validation():
    assert validate_url("https://example.com/path")
    assert validate_url("http://localhost:8000")
    assert not validate_url("file:///etc/passwd")


def test_optional_authenticated_encryption():
    pytest.importorskip("cryptography")
    from cryptography.fernet import InvalidToken
    from BinerEx.security.encryption import decrypt, encrypt, generate_key
    key = generate_key()
    token = encrypt("BinerEx", key)
    assert decrypt(token, key) == "BinerEx"
    with pytest.raises(InvalidToken):
        decrypt(token, generate_key())


def test_feature_module_contracts():
    from BinerEx.web.frontend.accessibility import describe as describe_a11y, validate as validate_a11y
    from BinerEx.web.backend.jobs import build as build_job
    assert describe_a11y()["qualified_name"] == "web/frontend.accessibility"\n    assert describe_a11y()["implementation"] == "generic-adapter"
    assert validate_a11y({"aria-label": "Save"})
    assert build_job({"task": "index"})["status"] == "queued"
