from __future__ import annotations

import io
import os
import pytest

import BinerEx
from BinerEx import collections as bx_collections
from BinerEx import console, config, crypto, decorators, filesystem, text, timing
from BinerEx.math import Circle, Rectangle, Triangle, clamp, fibonacci, is_prime


def test_version_and_lazy_modules():
    assert BinerEx.__version__ == "2.0.0"
    assert BinerEx.__version_info__ == (2, 0, 0)
    assert text.slugify("BinerEx Is Great") == "binerex-is-great"


def test_core_reduce_and_foreach():
    assert BinerEx.reduce_([1, 2, 3], lambda a, b: a + b) == 6
    assert BinerEx.reduce_([1, 2], lambda a, b: (a, b), None) == ((None, 1), 2)
    seen = []
    BinerEx.foreach(["a", "b"], lambda item, index: seen.append((item, index)))
    assert seen == [("a", 0), ("b", 1)]

    def broken(item, index):
        raise TypeError("raised inside callback")
    with pytest.raises(TypeError, match="inside callback"):
        BinerEx.foreach(["x"], broken)


def test_classmaker_copies_mutable_defaults():
    Model = BinerEx.ClassMaker(name="Model", fields={"items": []})
    first = Model()
    second = Model()
    first.items.append("value")
    assert second.items == []


def test_text_helpers():
    assert text.word_count("one two three") == 3
    assert text.snake_case("HTTPServer") == "http_server"
    assert text.camel_case("hello_world") == "helloWorld"
    assert text.kebab_case("Hello World") == "hello-world"
    assert text.slugify("سلام دنیا") == "سلام-دنیا"
    assert text.truncate("abcdefgh", 5) == "abcd…"
    assert text.mask("123456", visible_start=2, visible_end=2) == "12**56"
    assert text.is_palindrome("Never odd or even")
    assert text.normalize_whitespace(" a  b \n c ") == "a b c"


def test_collection_helpers():
    assert bx_collections.chunk(range(5), 2) == [[0, 1], [2, 3], [4]]
    assert bx_collections.flatten([1, [2, [3]]]) == [1, 2, 3]
    assert bx_collections.flatten([1, [2, [3]]], depth=1) == [1, 2, [3]]
    assert bx_collections.unique([1, 1, 2]) == [1, 2]
    assert bx_collections.unique([[1], [1], [2]]) == [[1], [2]]
    assert bx_collections.group_by([{"kind": "a"}, {"kind": "b"}, {"kind": "a"}], "kind") == {
        "a": [{"kind": "a"}, {"kind": "a"}], "b": [{"kind": "b"}]
    }
    assert bx_collections.deep_merge({"a": {"x": 1}}, {"a": {"y": 2}}) == {"a": {"x": 1, "y": 2}}


def test_validators():
    from BinerEx import validators
    assert validators.is_email("dev@example.com")
    assert not validators.is_email("not-an-email")
    assert validators.is_url("https://example.com/path")
    assert not validators.is_url("javascript:alert(1)")
    assert validators.is_ipv4("127.0.0.1")
    assert validators.is_ipv6("::1")
    assert validators.is_uuid("12345678-1234-5678-1234-567812345678")
    assert validators.is_hex_color("#aabbcc")
    assert validators.is_port("65535")
    assert not validators.is_port("70000")


def test_scrypt_hashing():
    encoded = crypto.hash_password("long passphrase for tests", n=2**12)
    assert crypto.verify_password("long passphrase for tests", encoded)
    assert not crypto.verify_password("wrong passphrase", encoded)
    assert not crypto.verify_password("x", "malformed")
    assert len(crypto.sha256("abc")) == 64
    assert len(crypto.secure_token()) > 20


def test_filesystem_atomic_json_and_safe_join(tmp_path):
    target = tmp_path / "nested" / "data.json"
    filesystem.write_json(target, {"ok": True})
    assert filesystem.read_json(target) == {"ok": True}
    assert filesystem.file_size(target) > 0
    assert filesystem.safe_join(tmp_path, "nested", "data.json") == target.resolve()
    with pytest.raises(ValueError):
        filesystem.safe_join(tmp_path, "..", "outside.txt")
    assert filesystem.human_size(1024) == "1.0 KiB"
    assert filesystem.safe_filename("a/b:c.txt") == "a_b_c.txt"


def test_timing_helpers():
    watch = timing.Stopwatch()
    assert watch.running
    watch.stop()
    assert not watch.running
    assert watch.elapsed >= 0
    assert timing.format_duration(3661) == "1h 1m 1.00s"
    result, elapsed = timing.timeit(lambda: 42)
    assert result == 42
    assert elapsed >= 0


def test_decorators_retry_and_count_calls():
    attempts = {"count": 0}

    @decorators.retry(attempts=3, delay=0, backoff=1)
    def flaky():
        attempts["count"] += 1
        if attempts["count"] < 2:
            raise RuntimeError("try again")
        return "done"

    assert flaky() == "done"
    assert attempts["count"] == 2

    @decorators.count_calls
    def add(a, b):
        return a + b

    assert add(2, 3) == 5
    assert add.call_count == 1
    add.reset_call_count()
    assert add.call_count == 0


def test_config_loader_and_casts(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("APP_DEBUG=true\nAPP_PORT=9000\n", encoding="utf-8")
    monkeypatch.delenv("APP_DEBUG", raising=False)
    monkeypatch.delenv("APP_PORT", raising=False)
    assert config.load_env(env_file) == {"APP_DEBUG": "true", "APP_PORT": "9000"}
    settings = config.Config(prefix="APP_")
    assert settings.get_bool("DEBUG") is True
    assert settings.get_int("PORT") == 9000


def test_console_output():
    assert console.colorize("hello", "red", enabled=False) == "hello"
    assert console.strip_ansi(console.colorize("hello", "red", enabled=True)) == "hello"
    assert console.progress_bar(5, 10, width=10) == "█████░░░░░"
    assert "hello" in console.box("hello")
    stream = io.StringIO()
    ui = console.Console(stream=stream, color=False)
    ui.success("done")
    assert "done" in stream.getvalue()


def test_math_and_shapes():
    assert clamp(12, 0, 10) == 10
    assert fibonacci(6) == [0, 1, 1, 2, 3, 5]
    assert is_prime(97)
    assert not is_prime(1)
    assert Circle(2).area() == pytest.approx(12.5663706)
    assert Rectangle(4, 3).area() == 12
    assert Triangle(3, 4, 5).area() == pytest.approx(6)
    with pytest.raises(ValueError):
        Triangle(1, 2, 5)
    with pytest.raises(ValueError):
        Circle(0)
