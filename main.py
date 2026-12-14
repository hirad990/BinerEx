# examples/notes_app.py
"""
نمونه کامل و شکیل از ترکیب همه ماژول‌های BinerEx.

یک دفترچه یادداشت کوچک با:
  • تم تاریک/روشن قابل تغییر
  • تبدیل زنده متن به فونت‌های یونیکد
  • کپی در کلیپ‌بورد، ذخیره/بازکردن فایل
  • نوار وضعیت، منو، میان‌بر کیبورد
  • رویدادگردانی با system.EventBus
"""

from BinerEx import parse, color, font, graphic, system, __version__


# ============================================================
#  تنظیمات اولیه
# ============================================================

APP_TITLE = "📝 دفترچه یادداشت BinerEx"
APP_SIZE  = (780, 560)

sysm = system.System()          # لایه سیستم (کلیپ‌بورد، فایل، رویدادها)
bus  = sysm.bus                  # EventBus مشترک


# ============================================================
#  ساخت پنجره
# ============================================================

app = graphic.Window(APP_TITLE, width=APP_SIZE[0], height=APP_SIZE[1], theme="dark")
sysm.attach_graphic(app).attach_font(font)


# ============================================================
#  منو
# ============================================================

menu = app.menubar()

m_file = menu.add("فایل")
m_file.item("باز کردن…",  command=lambda: _open_file())
m_file.item("ذخیره",       command=lambda: _save_file())
m_file.item("ذخیره به‌عنوان…", command=lambda: _save_file(force_dialog=True))
m_file.separator()
m_file.item("خروج",        command=app.quit)

m_edit = menu.add("ویرایش")
m_edit.item("کپی متن",     command=lambda: _copy_text())
m_edit.item("کپی خروجی فونت", command=lambda: _copy_fancy())
m_edit.item("پاک کردن",    command=lambda: _clear_all())

m_theme = menu.add("تم")
m_theme.item("تاریک",  command=lambda: _switch_theme("dark"))
m_theme.item("روشن",  command=lambda: _switch_theme("light"))


# ============================================================
#  چیدمان اصلی
# ============================================================

# --- فریم بالا: ورودی متن ---
top = app.frame().pack(fill="x", padx=12, pady=(12, 6))

app.label("متن شما:", bold=True).pack(in_=top._tk, anchor="w")

entry = app.entry(
    placeholder="اینجا بنویسید…",
    on_change=lambda v: _update_preview(),
)
entry.pack(in_=top._tk, fill="x", pady=4)

# --- فریم وسط: انتخاب سبک فونت ---
mid = app.frame().pack(fill="x", padx=12, pady=6)

app.label("سبک فونت:", bold=True).pack(in_=mid._tk, anchor="w")

style_var = app.dropdown(
    options=font.list_styles(),
    value="gothic",
    command=lambda v: _update_preview(),
)
style_var.pack(in_=mid._tk, fill="x", pady=4)

# --- فریم پیش‌نمایش ---
preview_frame = app.frame().pack(fill="both", expand=True, padx=12, pady=6)

app.label("پیش‌نمایش:", bold=True).pack(in_=preview_frame._tk, anchor="w")

preview = app.label("", bold=False)
preview.config(wraplength=APP_SIZE[0] - 60, justify="right")
preview.pack(in_=preview_frame._tk, fill="both", expand=True, pady=4)

# --- نوار دکمه‌ها ---
btn_bar = app.frame().pack(fill="x", padx=12, pady=(6, 4))

app.button("📋 کپی خروجی",  command=lambda: _copy_fancy()).pack(in_=btn_bar._tk, side="left", padx=4)
app.button("💾 ذخیره",       command=lambda: _save_file()).pack(in_=btn_bar._tk, side="left", padx=4)
app.button("📂 باز کردن",    command=lambda: _open_file()).pack(in_=btn_bar._tk, side="left", padx=4)
app.button("🧹 پاک کردن",    command=lambda: _clear_all()).pack(in_=btn_bar._tk, side="left", padx=4)

# --- نوار وضعیت ---
status = app.label("آماده", bold=False)
status.config(anchor="w")
status.pack(fill="x", padx=12, pady=(0, 10))


# ============================================================
#  میان‌برها
# ============================================================

app.bind_key("Control-s", lambda: _save_file())
app.bind_key("Control-o", lambda: _open_file())
app.bind_key("Control-c", lambda: _copy_fancy())
app.bind_key("Escape",    app.quit)


# ============================================================
#  وضعیت داخلی
# ============================================================

_state = {
    "path": None,
    "theme": "dark",
}


# ============================================================
#  توابع کمکی
# ============================================================

def _set_status(text: str) -> None:
    status.text = text
    bus.emit("status", text)


def _update_preview(*_):
    raw = entry.value
    style = style_var.value
    if not raw:
        preview.text = "—"
        return
    try:
        fancy = font.convert(raw, style=style)
    except Exception as e:
        fancy = raw
        _set_status(f"خطای فونت: {e}")
    # چاپ رنگی در ترمینال برای دیباگ
    parse(color.cyan + f"[preview:{style}] " + color.reset + fancy)
    preview.text = fancy


def _copy_text() -> None:
    if not entry.value:
        app.dialogs.alert("کپی", "متنی برای کپی وجود ندارد.")
        return
    sysm.clipboard.copy(entry.value)
    _set_status("متن اصلی کپی شد.")
    bus.emit("copied", entry.value)


def _copy_fancy() -> None:
    text = preview.text if preview.text != "—" else ""
    if not text:
        app.dialogs.alert("کپی", "خروجی فونتی وجود ندارد.")
        return
    sysm.clipboard.copy(text)
    _set_status("خروجی فونت کپی شد.")
    bus.emit("copied", text)


def _save_file(force_dialog: bool = False) -> None:
    text = entry.value
    if not text and not force_dialog:
        app.dialogs.alert("ذخیره", "فایل خالی است.")
        return

    path = _state["path"]
    if force_dialog or not path:
        path = app.dialogs.save_file("ذخیره فایل متنی")
    if not path:
        return

    try:
        sysm.write_text(path, text)
        _state["path"] = path
        _set_status(f"ذخیره شد: {path}")
        bus.emit("file_saved", path)
    except Exception as e:
        app.dialogs.error("خطا", f"ذخیره نشد:\n{e}")


def _open_file() -> None:
    path = app.dialogs.open_file("باز کردن فایل متنی")
    if not path:
        return
    try:
        text = sysm.read_text(path)
        entry.value = text
        _state["path"] = path
        _update_preview()
        _set_status(f"باز شد: {path}")
        bus.emit("file_opened", path)
    except Exception as e:
        app.dialogs.error("خطا", f"باز نشد:\n{e}")


def _clear_all() -> None:
    if app.dialogs.confirm("پاک کردن", "همه متن‌ها پاک شوند؟"):
        entry.clear()
        preview.text = "—"
        _state["path"] = None
        _set_status("پاک شد.")


def _switch_theme(name: str) -> None:
    """تغییر تم به‌صورت زنده."""
    if name == _state["theme"]:
        return
    _state["theme"] = name
    new_theme = graphic.THEMES[name]
    app.theme = new_theme

    # به‌روزرسانی رنگ‌های پنجره و ویجت‌های اصلی
    app._root.configure(bg=new_theme["bg"])
    for w in (top, mid, preview_frame, btn_bar):
        w.config(bg=new_theme["bg"])
    for lbl in (preview, status):
        lbl.config(bg=new_theme["bg"], fg=new_theme["fg"])
    entry.config(
        bg=new_theme["entry_bg"],
        fg=new_theme["entry_fg"],
        insertbackground=new_theme["fg"],
    )
    _set_status(f"تم: {name}")


# ============================================================
#  شنونده‌های رویداد (ارتباط بین ماژول‌ها)
# ============================================================

bus.on("status",     lambda t: None)  # مثال: می‌توان لاگ کرد
bus.on("copied",     lambda t: print(color.green + "✔ کپی شد: " + color.reset + t[:40]))
bus.on("file_saved", lambda p: print(color.yellow + "💾 ذخیره شد: " + color.reset + str(p)))
bus.on("file_opened", lambda p: print(color.blue + "📂 باز شد: " + color.reset + str(p)))


# ============================================================
#  اجراz
# ============================================================

if __name__ == "__main__":
    print(font.bold_sans("BinerEx") + " v" + __version__)
    parse(color.magenta + "شروع برنامه…" + color.reset)
    _update_preview()
    app.run()