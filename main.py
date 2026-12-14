# test_graphic.py
"""
test_graphic.py — نمایش کامل قابلیت‌های graphic.py

اجرا:  python test_graphic.py
"""

from BinerEx import graphic


def build_app():
    app = graphic.Window("✨ Graphic.py Demo", 720, 560, theme="dark")

    # ---------- منوی بالا ----------
    menu = app.menubar()
    file_menu = menu.add("فایل")
    file_menu.item("باز کردن...", lambda: app.dialogs.open_file())
    file_menu.item("ذخیره...", lambda: app.dialogs.save_file())
    file_menu.separator()
    file_menu.item("خروج", app.quit)

    view_menu = menu.add("نمایش")
    view_menu.item("تم روشن", lambda: switch_theme("light"))
    view_menu.item("تم تاریک", lambda: switch_theme("dark"))

    help_menu = menu.add("راهنما")
    help_menu.item("درباره", lambda: app.dialogs.alert(
        "درباره", "Graphic.py Demo\nنسخه ۱.۰\nساخته‌شده با Tkinter"
    ))

    # ---------- نوار وضعیت (پایین) ----------
    status = app.label("آماده", bold=False)
    status.pack(side="bottom", fill="x", padx=10, pady=5)

    # ---------- Notebook (تب‌ها) با ttk ----------
    import tkinter as tk
    from tkinter import ttk

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TNotebook", background=app.theme["bg"], borderwidth=0)
    style.configure("TNotebook.Tab",
                    background=app.theme["btn_bg"],
                    foreground=app.theme["btn_fg"],
                    padding=[14, 6],
                    font=app.theme["font"])
    style.map("TNotebook.Tab",
              background=[("selected", app.theme["accent"])],
              foreground=[("selected", "#ffffff")])

    notebook = ttk.Notebook(app._root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    # ============================================================
    #  تب ۱: فرم
    # ============================================================
    tab1 = tk.Frame(notebook, bg=app.theme["bg"])
    notebook.add(tab1, text="📝 فرم")

    # parent موقت برای ویجت‌ها داخل تب
    class _P:
        def __init__(self, root, theme):
            self._root = root
            self._theme = theme

    p1 = _P(tab1, app.theme)

    graphic.Label(p1, app.theme, text="فرم ثبت‌نام", bold=True).pack(pady=(10, 4))

    def only_letters(v):
        return all(c.isalpha() or c.isspace() for c in v)

    name = graphic.Entry(p1, app.theme, placeholder="نام و نام خانوادگی",
                         validate=only_letters)
    name.pack(fill="x", padx=30, pady=4)

    email = graphic.Entry(p1, app.theme, placeholder="ایمیل",
                          validate=lambda v: ("@" in v) or v == "")
    email.pack(fill="x", padx=30, pady=4)

    age = graphic.Entry(p1, app.theme, placeholder="سن",
                        validate=lambda v: v.isdigit() or v == "")
    age.pack(fill="x", padx=30, pady=4)

    gender = graphic.Radio(p1, app.theme, options=["مرد", "زن", "سایر"])
    gender.pack(anchor="w", padx=30, pady=6)

    agree = graphic.Checkbox(p1, app.theme, text="قوانین را می‌پذیرم")
    agree.pack(anchor="w", padx=30, pady=4)

    result_lbl = graphic.Label(p1, app.theme, text="")
    result_lbl.pack(pady=6)

    def submit_form():
        if not name.value or not email.value or not age.value:
            app.dialogs.error("ناقص", "لطفاً همه فیلدها را پر کن")
            return
        if not agree.value:
            app.dialogs.alert("توجه", "باید قوانین را بپذیری")
            return
        result_lbl.text = f"✅ خوش آمدی {name.value} ({age.value} ساله، {gender.value})"
        status.text = "فرم با موفقیت ثبت شد"

    graphic.Button(p1, app.theme, text="ثبت", command=submit_form).pack(pady=8)

    # ============================================================
    #  تب ۲: کنترل‌ها
    # ============================================================
    tab2 = tk.Frame(notebook, bg=app.theme["bg"])
    notebook.add(tab2, text="🎛 کنترل‌ها")
    p2 = _P(tab2, app.theme)

    graphic.Label(p2, app.theme, text="کنترل‌های تعاملی", bold=True).pack(pady=(10, 4))

    graphic.Label(p2, app.theme, text="حجم صدا:").pack(anchor="w", padx=30)
    prog = graphic.Progress(p2, app.theme, value=50)
    prog.pack(fill="x", padx=30, pady=4)

    slider = graphic.Slider(p2, app.theme, from_=0, to=100, value=50,
                            command=lambda v: prog.set(v))
    slider.pack(fill="x", padx=30, pady=4)

    slider_lbl = graphic.Label(p2, app.theme, text="مقدار: 50")
    slider_lbl.pack(pady=4)

    def on_slider(v):
        prog.set(v)
        slider_lbl.text = f"مقدار: {int(v)}"

    slider._cb = on_slider

    graphic.Label(p2, app.theme, text="رنگ موردعلاقه:").pack(anchor="w", padx=30, pady=(12, 0))
    dropdown = graphic.Dropdown(p2, app.theme,
                                options=["قرمز", "سبز", "آبی", "زرد", "بنفش"],
                                command=lambda v: status.config(text=f"رنگ: {v}"))
    dropdown.pack(anchor="w", padx=30, pady=4)

    graphic.Label(p2, app.theme, text="لیست آیتم‌ها:").pack(anchor="w", padx=30, pady=(12, 0))
    lb = graphic.Listbox(p2, app.theme,
                         items=["سیب", "موز", "پرتقال", "انگور", "هلو"],
                         command=lambda v: status.config(text=f"انتخاب: {v}"))
    lb.pack(fill="x", padx=30, pady=4)

    # ============================================================
    #  تب ۳: لاگ / متن
    # ============================================================
    tab3 = tk.Frame(notebook, bg=app.theme["bg"])
    notebook.add(tab3, text="📜 لاگ")
    p3 = _P(tab3, app.theme)

    graphic.Label(p3, app.theme, text="خروجی متن", bold=True).pack(pady=(10, 4))

    text = graphic.Text(p3, app.theme, value="سلام! این یک متن آزمایشی است.\n")
    text.pack(fill="both", expand=True, padx=30, pady=4)

    def append_log():
        text.value += "یک خط جدید اضافه شد ✨\n"
        status.text = "لاگ به‌روزرسانی شد"

    def clear_log():
        text.clear()
        status.text = "لاگ پاک شد"

    row = tk.Frame(tab3, bg=app.theme["bg"])
    row.pack(pady=8)
    graphic.Button(p3, app.theme, text="افزودن خط", command=append_log).pack()
    graphic.Button(p3, app.theme, text="پاک کردن", command=clear_log).pack()

    # ============================================================
    #  تغییر تم (ساده: پیام می‌دهد — اعمال کامل نیاز به بازسازی دارد)
    # ============================================================
    def switch_theme(name):
        app.dialogs.alert(
            "تم",
            f"تم {name} انتخاب شد.\nبرای اعمال کامل، برنامه را با theme='{name}' اجرا کن."
        )

    # ---------- میان‌بر کیبورد ----------
    app.bind_key("Escape", app.quit)

    # ---------- رویداد بستن ----------
    def on_close():
        if app.dialogs.confirm("خروج", "واقعاً می‌خواهی خارج شوی؟"):
            return True
        return False

    app.on_close(on_close)

    return app


if __name__ == "__main__":
    app = build_app()
    app.run()