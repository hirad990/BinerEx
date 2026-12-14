# system.py
"""
system.py — لایه ارتباط با سیستم‌عامل و ارتباط بین ماژول‌ها.

قابلیت‌ها:
  • عملیات فایل و پوشه (ساخت، حذف، کپی، انتقال، تغییر نام، لیست، جستجو)
  • کلیپ‌بورد (متن و فایل)
  • اطلاعات سیستم (OS، پلتفرم، مسیرها، کاربر، متغیرهای محیطی)
  • اجرای دستور، باز کردن فایل/پوشه/URL
  • Event Bus ساده برای ارتباط بین ماژول‌ها
  • Bridge برای اتصال به graphic.py و font.py

سازگار با Windows / Linux / macOS — Python 3.8+
"""

from __future__ import annotations

import os
import sys
import shutil
import platform
import subprocess
import webbrowser
import json
import time
import threading
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterable, Optional, Union

# --- کلیپ‌بورد: تلاش برای استفاده از کتابخانه‌های موجود ---
try:
    import pyperclip  # اختیاری
    _HAS_PYPERCLIP = True
except ImportError:
    _HAS_PYPERCLIP = False

try:
    import tkinter as _tk
    _HAS_TK = True
except ImportError:
    _HAS_TK = False


# ============================================================
#  اطلاعات پلتفرم
# ============================================================

def is_windows() -> bool:
    return platform.system() == "Windows"

def is_linux() -> bool:
    return platform.system() == "Linux"

def is_macos() -> bool:
    return platform.system() == "Darwin"

def platform_name() -> str:
    """نام خوانا برای پلتفرم."""
    return {
        "Windows": "Windows",
        "Linux": "Linux",
        "Darwin": "macOS",
    }.get(platform.system(), platform.system())

def python_version() -> str:
    return platform.python_version()

def system_info() -> dict:
    """اطلاعات کلی سیستم."""
    return {
        "platform": platform_name(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python": python_version(),
        "user": getpass_user(),
        "home": str(Path.home()),
        "cwd": os.getcwd(),
        "executable": sys.executable,
        "pid": os.getpid(),
    }

def getpass_user() -> str:
    try:
        import getpass
        return getpass.getuser()
    except Exception:
        return os.environ.get("USER") or os.environ.get("USERNAME") or "unknown"

def env(name: str, default: Optional[str] = None) -> Optional[str]:
    """خواندن متغیر محیطی."""
    return os.environ.get(name, default)

def set_env(name: str, value: str) -> None:
    """تنظیم متغیر محیطی برای همین پروسه."""
    os.environ[name] = value


# ============================================================
#  عملیات فایل و دایرکتوری
# ============================================================

def exists(path: Union[str, Path]) -> bool:
    return Path(path).exists()

def is_file(path: Union[str, Path]) -> bool:
    return Path(path).is_file()

def is_dir(path: Union[str, Path]) -> bool:
    return Path(path).is_dir()

def mkdir(path: Union[str, Path], parents: bool = True, exist_ok: bool = True) -> Path:
    """ساخت پوشه (به‌صورت بازگشتی)."""
    p = Path(path)
    p.mkdir(parents=parents, exist_ok=exist_ok)
    return p

def touch(path: Union[str, Path]) -> Path:
    """ساخت فایل خالی یا به‌روزرسانی زمان."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.touch(exist_ok=True)
    return p

def remove(path: Union[str, Path], missing_ok: bool = True) -> None:
    """حذف فایل یا پوشه (پوشه به‌صورت بازگشتی)."""
    p = Path(path)
    if not p.exists():
        if missing_ok:
            return
        raise FileNotFoundError(p)
    if p.is_dir():
        shutil.rmtree(p)
    else:
        p.unlink()

def copy(src: Union[str, Path], dst: Union[str, Path], overwrite: bool = True) -> Path:
    """کپی فایل یا پوشه. اگر dst پوشه باشد، داخل آن کپی می‌شود."""
    s, d = Path(src), Path(dst)
    if not s.exists():
        raise FileNotFoundError(s)
    if d.is_dir():
        d = d / s.name
    if d.exists() and not overwrite:
        raise FileExistsError(d)
    if s.is_dir():
        if d.exists():
            shutil.rmtree(d)
        shutil.copytree(s, d)
    else:
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
    return d

def move(src: Union[str, Path], dst: Union[str, Path], overwrite: bool = True) -> Path:
    """انتقال فایل یا پوشه."""
    s, d = Path(src), Path(dst)
    if not s.exists():
        raise FileNotFoundError(s)
    if d.is_dir():
        d = d / s.name
    if d.exists() and not overwrite:
        raise FileExistsError(d)
    if d.exists():
        remove(d)
    shutil.move(str(s), str(d))
    return d

def rename(path: Union[str, Path], new_name: str) -> Path:
    """تغییر نام در همان پوشه."""
    p = Path(path)
    target = p.with_name(new_name)
    return move(p, target)

def list_dir(path: Union[str, Path] = ".", pattern: str = "*",
             files_only: bool = False, dirs_only: bool = False) -> list[Path]:
    """لیست محتویات یک پوشه."""
    p = Path(path)
    if not p.is_dir():
        raise NotADirectoryError(p)
    items = list(p.glob(pattern))
    if files_only:
        items = [x for x in items if x.is_file()]
    if dirs_only:
        items = [x for x in items if x.is_dir()]
    return sorted(items, key=lambda x: (not x.is_dir(), x.name.lower()))

def walk(path: Union[str, Path] = ".", pattern: str = "*") -> Iterable[Path]:
    """پیمایش بازگشتی یک پوشه."""
    yield from Path(path).rglob(pattern)

def search(root: Union[str, Path], name: str, recursive: bool = True) -> list[Path]:
    """جستجوی فایل/پوشه با نام (پشتیبانی از wildcard)."""
    r = Path(root)
    gen = r.rglob(name) if recursive else r.glob(name)
    return sorted(gen)

def file_size(path: Union[str, Path]) -> int:
    return Path(path).stat().st_size

def human_size(num: int) -> str:
    """تبدیل بایت به رشته خوانا."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num < 1024:
            return f"{num:.1f} {unit}" if unit != "B" else f"{num} B"
        num /= 1024
    return f"{num:.1f} PB"

def read_text(path: Union[str, Path], encoding: str = "utf-8") -> str:
    return Path(path).read_text(encoding=encoding)

def write_text(path: Union[str, Path], text: str, encoding: str = "utf-8") -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding=encoding)
    return p

def read_json(path: Union[str, Path]) -> Any:
    return json.loads(read_text(path))

def write_json(path: Union[str, Path], data: Any, indent: int = 2) -> Path:
    return write_text(path, json.dumps(data, ensure_ascii=False, indent=indent))

def open_folder(path: Union[str, Path] = ".") -> None:
    """باز کردن پوشه در فایل‌منیجر سیستم."""
    p = Path(path).resolve()
    if not p.exists():
        raise FileNotFoundError(p)
    if is_windows():
        os.startfile(str(p))  # type: ignore[attr-defined]
    elif is_macos():
        subprocess.Popen(["open", str(p)])
    else:
        subprocess.Popen(["xdg-open", str(p)])

def open_file(path: Union[str, Path]) -> None:
    """باز کردن فایل با برنامه پیش‌فرض سیستم."""
    p = Path(path).resolve()
    if not p.exists():
        raise FileNotFoundError(p)
    if is_windows():
        os.startfile(str(p))  # type: ignore[attr-defined]
    elif is_macos():
        subprocess.Popen(["open", str(p)])
    else:
        subprocess.Popen(["xdg-open", str(p)])

def open_url(url: str) -> bool:
    """باز کردن URL در مرورگر پیش‌فرض."""
    return webbrowser.open(url)

def run(cmd: Union[str, list[str]], shell: bool = False,
        cwd: Optional[Union[str, Path]] = None,
        capture: bool = True, timeout: Optional[float] = None) -> subprocess.CompletedProcess:
    """
    اجرای دستور سیستم.

    مثال:
        run("ls -la", shell=True)
        run(["git", "status"], cwd=".")
    """
    kwargs = dict(cwd=str(cwd) if cwd else None, timeout=timeout)
    if capture:
        kwargs.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return subprocess.run(cmd, shell=shell, **kwargs)

def temp_file(suffix: str = "", prefix: str = "sys_") -> Path:
    """ساخت فایل موقت و برگرداندن مسیر."""
    fd, path = tempfile.mkstemp(suffix=suffix, prefix=prefix)
    os.close(fd)
    return Path(path)

def temp_dir(prefix: str = "sys_") -> Path:
    """ساخت پوشه موقت."""
    return Path(tempfile.mkdtemp(prefix=prefix))


# ============================================================
#  کلیپ‌بورد
# ============================================================

class Clipboard:
    """
    مدیریت کلیپ‌بورد متن و فایل.

    اولویت: pyperclip → Tkinter → دستورات سیستم‌عامل
    """

    def __init__(self) -> None:
        self._tk = None

    # --- متن ---
    def copy(self, text: str) -> bool:
        if _HAS_PYPERCLIP:
            try:
                pyperclip.copy(text)
                return True
            except Exception:
                pass
        # تلاش با Tkinter
        try:
            self._tk_init()
            self._tk.clipboard_clear()
            self._tk.clipboard_append(text)
            self._tk.update()
            return True
        except Exception:
            pass
        # تلاش با دستورات سیستم
        return self._copy_cmd(text)

    def paste(self) -> str:
        if _HAS_PYPERCLIP:
            try:
                return pyperclip.paste()
            except Exception:
                pass
        try:
            self._tk_init()
            return self._tk.clipboard_get()
        except Exception:
            pass
        return self._paste_cmd()

    def _tk_init(self) -> None:
        if self._tk is None:
            if not _HAS_TK:
                raise RuntimeError("Tkinter در دسترس نیست")
            self._tk = _tk.Tk()
            self._tk.withdraw()

    def _copy_cmd(self, text: str) -> bool:
        try:
            if is_windows():
                subprocess.run(["clip"], input=text, text=True, check=True)
            elif is_macos():
                subprocess.run(["pbcopy"], input=text, text=True, check=True)
            else:
                subprocess.run(["xclip", "-selection", "clipboard"],
                               input=text, text=True, check=True)
            return True
        except Exception:
            return False

    def _paste_cmd(self) -> str:
        try:
            if is_windows():
                r = subprocess.run(["powershell", "-command", "Get-Clipboard"],
                                   capture_output=True, text=True)
                return r.stdout.rstrip("\n")
            elif is_macos():
                r = subprocess.run(["pbpaste"], capture_output=True, text=True)
                return r.stdout
            else:
                r = subprocess.run(["xclip", "-selection", "clipboard", "-o"],
                                   capture_output=True, text=True)
                return r.stdout
        except Exception:
            return ""

    # --- فایل ---
    def copy_files(self, paths: Iterable[Union[str, Path]]) -> bool:
        """کپی مسیر فایل‌ها به‌عنوان متن (برای پیست در فایل‌منیجر)."""
        text = "\n".join(str(Path(p).resolve()) for p in paths)
        return self.copy(text)

    def copy_path(self, path: Union[str, Path]) -> bool:
        return self.copy(str(Path(path).resolve()))


# ============================================================
#  Event Bus (ارتباط بین ماژول‌ها)
# ============================================================

class EventBus:
    """
    یک باس رویداد ساده و thread-safe.

    مثال:
        bus = EventBus()
        bus.on("file_saved", lambda p: print("saved:", p))
        bus.emit("file_saved", "/tmp/a.txt")
    """

    def __init__(self) -> None:
        self._handlers: dict[str, list[Callable[..., Any]]] = {}
        self._lock = threading.RLock()

    def on(self, event: str, handler: Callable[..., Any]) -> Callable[..., Any]:
        with self._lock:
            self._handlers.setdefault(event, []).append(handler)
        return handler

    def off(self, event: str, handler: Callable[..., Any]) -> None:
        with self._lock:
            if event in self._handlers:
                self._handlers[event] = [h for h in self._handlers[event] if h != handler]
                if not self._handlers[event]:
                    del self._handlers[event]

    def once(self, event: str, handler: Callable[..., Any]) -> Callable[..., Any]:
        def wrapper(*a, **kw):
            self.off(event, wrapper)
            return handler(*a, **kw)
        return self.on(event, wrapper)

    def emit(self, event: str, *args: Any, **kwargs: Any) -> None:
        with self._lock:
            handlers = list(self._handlers.get(event, []))
        for h in handlers:
            try:
                h(*args, **kwargs)
            except Exception as e:
                # خطا در یک شنونده نباید بقیه را خراب کند
                print(f"[EventBus] handler error in {event}: {e}", file=sys.stderr)

    def clear(self, event: Optional[str] = None) -> None:
        with self._lock:
            if event is None:
                self._handlers.clear()
            else:
                self._handlers.pop(event, None)

    def events(self) -> list[str]:
        with self._lock:
            return list(self._handlers.keys())


# ============================================================
#  Bridge برای اتصال به ماژول‌های graphic.py و font.py
# ============================================================

class Bridge:
    """
    پل ارتباطی بین ماژول‌های پروژه.

    استفاده:
        bridge = Bridge()
        bridge.attach_graphic(app)          # app = Window از graphic.py
        bridge.attach_font(font_module)     # ماژول font.py
        bridge.attach_bus(bus)              # EventBus دلخواه
    """

    def __init__(self) -> None:
        self.graphic: Any = None
        self.font: Any = None
        self.bus: EventBus = EventBus()

    def attach_graphic(self, app: Any) -> "Bridge":
        """اتصال به نمونه Window از graphic.py."""
        self.graphic = app
        return self

    def attach_font(self, module: Any) -> "Bridge":
        """اتصال به ماژول font.py."""
        self.font = module
        return self

    def attach_bus(self, bus: EventBus) -> "Bridge":
        self.bus = bus
        return self

    # --- عملیات ترکیبی ---
    def alert(self, title: str, message: str) -> None:
        """نمایش دیالوگ با graphic.py یا fallback به چاپ."""
        if self.graphic and hasattr(self.graphic, "dialogs"):
            self.graphic.dialogs.alert(title, message)
        else:
            print(f"[{title}] {message}")

    def confirm(self, title: str, message: str) -> bool:
        if self.graphic and hasattr(self.graphic, "dialogs"):
            return self.graphic.dialogs.confirm(title, message)
        ans = input(f"[{title}] {message} (y/n): ").strip().lower()
        return ans.startswith("y")

    def prompt(self, title: str, message: str = "", default: str = "") -> Optional[str]:
        if self.graphic and hasattr(self.graphic, "dialogs"):
            return self.graphic.dialogs.prompt(title, message, default)
        try:
            return input(f"[{title}] {message} ({default}): ") or default
        except EOFError:
            return default

    def choose(self, title: str, message: str, options: list[str]) -> Optional[str]:
        if self.graphic and hasattr(self.graphic, "dialogs"):
            return self.graphic.dialogs.choose(title, message, options)
        print(f"[{title}] {message}")
        for i, opt in enumerate(options, 1):
            print(f"  {i}. {opt}")
        try:
            n = int(input("انتخاب: "))
            return options[n - 1]
        except (ValueError, IndexError, EOFError):
            return None

    def fancy(self, text: str, style: str = "sans") -> str:
        """تبدیل متن با font.py؛ اگر متصل نبود، متن اصلی برمی‌گردد."""
        if self.font and hasattr(self.font, "convert"):
            try:
                return self.font.convert(text, style)
            except Exception:
                return text
        return text

    def open_in_editor(self, path: Union[str, Path]) -> None:
        """باز کردن فایل در ویرایشگر پیش‌فرض."""
        try:
            open_file(path)
        except Exception as e:
            self.alert("خطا", f"نتوانستم فایل را باز کنم: {e}")


# ============================================================
#  نمونه سراسری (اختیاری)
# ============================================================

_clipboard: Optional[Clipboard] = None
_bus: Optional[EventBus] = None

def clipboard() -> Clipboard:
    global _clipboard
    if _clipboard is None:
        _clipboard = Clipboard()
    return _clipboard

def bus() -> EventBus:
    global _bus
    if _bus is None:
        _bus = EventBus()
    return _bus


# ============================================================
#  System — کلاس یکپارچه
# ============================================================

class System:
    """
    کلاس یکپارچه دسترسی به همه امکانات سیستم و ارتباط بین ماژول‌ها.

    مثال:
        sysm = System()
        sysm.mkdir("data")
        sysm.write_text("data/hello.txt", "سلام")
        sysm.clipboard.copy("متن کپی‌شده")
        sysm.bus.on("saved", lambda p: print("ذخیره شد:", p))
        sysm.bus.emit("saved", "data/hello.txt")
    """

    def __init__(self) -> None:
        self.clipboard = Clipboard()
        self.bus = EventBus()
        self.bridge = Bridge().attach_bus(self.bus)

    # --- دسترسی به توابع ماژول ---
    def __getattr__(self, name: str) -> Any:
        # اگر تابع/کلاس در سطح ماژول بود، برگردان
        if name in globals():
            return globals()[name]
        raise AttributeError(name)

    # --- اتصال به ماژول‌ها ---
    def attach_graphic(self, app: Any) -> "System":
        self.bridge.attach_graphic(app)
        return self

    def attach_font(self, module: Any) -> "System":
        self.bridge.attach_font(module)
        return self

    def info(self) -> dict:
        return system_info()

    def __repr__(self) -> str:
        return f"<System {platform_name()} user={getpass_user()}>"


# ============================================================
#  دمو
# ============================================================

if __name__ == "__main__":
    s = System()
    print("اطلاعات سیستم:")
    for k, v in s.info().items():
        print(f"  {k}: {v}")

    print("\nکلیپ‌بورد:")
    s.clipboard.copy("سلام از system.py")
    print("  paste →", s.clipboard.paste())

    print("\nEvent Bus:")
    s.bus.on("test", lambda msg: print("  رویداد دریافت شد:", msg))
    s.bus.emit("test", "Hello")