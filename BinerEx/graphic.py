# graphic.py
"""
graphic.py — یک کتابخانه گرافیکی مینیمال ولی قدرتمند روی Tkinter.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog


# ============================================================
#  تم‌ها
# ============================================================

THEMES = {
    "light": {
        "bg": "#f5f5f5", "fg": "#1a1a1a",
        "btn_bg": "#e0e0e0", "btn_fg": "#1a1a1a",
        "btn_active": "#cccccc",
        "entry_bg": "#ffffff", "entry_fg": "#1a1a1a",
        "accent": "#0066cc", "border": "#c0c0c0",
        "select_bg": "#cce4ff", "select_fg": "#000000",
        "font": ("Segoe UI", 10),
        "font_bold": ("Segoe UI", 10, "bold"),
        "pad": 8,
    },
    "dark": {
        "bg": "#1e1e1e", "fg": "#e8e8e8",
        "btn_bg": "#333333", "btn_fg": "#e8e8e8",
        "btn_active": "#444444",
        "entry_bg": "#2a2a2a", "entry_fg": "#e8e8e8",
        "accent": "#4da3ff", "border": "#444444",
        "select_bg": "#264f78", "select_fg": "#ffffff",
        "font": ("Segoe UI", 10),
        "font_bold": ("Segoe UI", 10, "bold"),
        "pad": 8,
    },
}


# ============================================================
#  پایه ویجت‌ها
# ============================================================

class Widget:
    """کلاس پایه همه ویجت‌ها. متدها زنجیره‌ای برمی‌گردند."""

    def __init__(self, parent, theme, **kwargs):
        self.parent = parent
        self.theme = theme          # FIX: همیشه ست شود
        self._tk = None
        self._build(**kwargs)

    def _build(self, **kwargs):
        raise NotImplementedError

    # --- چیدمان ---
    def pack(self, **kw):
        kw.setdefault("pady", self.theme["pad"] // 2)
        self._tk.pack(**kw)
        return self

    def grid(self, **kw):
        self._tk.grid(**kw)
        return self

    def place(self, **kw):
        self._tk.place(**kw)
        return self

    def fill(self, **kw):
        self._tk.pack(fill="both", expand=True, **kw)
        return self

    # --- تنظیمات ---
    def config(self, **kw):
        self._tk.config(**kw)
        return self

    def enable(self):
        self._tk.config(state="normal")
        return self

    def disable(self):
        self._tk.config(state="disabled")
        return self

    def visible(self, show=True):
        # FIX: پشتیبانی از pack / grid / place
        if show:
            if self._tk.winfo_manager() == "grid":
                self._tk.grid()
            elif self._tk.winfo_manager() == "place":
                self._tk.place()
            else:
                self._tk.pack()
        else:
            self._tk.pack_forget()
            self._tk.grid_forget()
            self._tk.place_forget()
        return self

    def destroy(self):
        self._tk.destroy()

    def tooltip(self, text):
        _Tooltip(self._tk, text, self.theme)
        return self

    def context_menu(self, items):
        """items: list of (label, callback) یا None برای جداکننده"""
        # FIX: ذخیره منو برای جلوگیری از ساخت مکرر
        if getattr(self, "_ctx_menu", None) is not None:
            self._ctx_menu.destroy()
        menu = tk.Menu(self._tk, tearoff=0)
        for item in items:
            if item is None:
                menu.add_separator()
            else:
                label, cb = item
                menu.add_command(label=label, command=cb)
        self._ctx_menu = menu
        self._tk.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))
        return self


# ============================================================
#  ویجت‌ها
# ============================================================

class Label(Widget):
    def _build(self, text="", bold=False, **kw):
        f = self.theme["font_bold"] if bold else self.theme["font"]
        self._tk = tk.Label(
            self.parent._root, text=text, font=f,
            bg=self.theme["bg"], fg=self.theme["fg"], **kw
        )

    @property
    def text(self):
        return self._tk.cget("text")

    @text.setter
    def text(self, v):
        self._tk.config(text=v)


class Button(Widget):
    def _build(self, text="", command=None, **kw):
        self._cb = command
        self._tk = tk.Button(
            self.parent._root, text=text,
            font=self.theme["font"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_active"],
            activeforeground=self.theme["btn_fg"],
            relief="flat", bd=0, padx=12, pady=6,
            cursor="hand2",
            command=self._invoke, **kw
        )
        self._tk.bind("<Enter>", self._on_enter)
        self._tk.bind("<Leave>", self._on_leave)

    def _on_enter(self, e=None):
        # FIX: وقتی disable است رنگ عوض نشود
        if str(self._tk.cget("state")) != "disabled":
            self._tk.config(bg=self.theme["btn_active"])

    def _on_leave(self, e=None):
        if str(self._tk.cget("state")) != "disabled":
            self._tk.config(bg=self.theme["btn_bg"])

    def _invoke(self):
        if self._cb:
            self._cb()

    @property
    def text(self):
        return self._tk.cget("text")

    @text.setter
    def text(self, v):
        self._tk.config(text=v)


class Entry(Widget):
    def _build(self, value="", placeholder="", validate=None, on_change=None, **kw):
        self._var = tk.StringVar(value=value)
        self._validate = validate
        self._on_change = on_change
        self._placeholder = placeholder
        self._placeholder_active = False   # FIX
        self._on_enter = None
        self._tk = tk.Entry(
            self.parent._root, textvariable=self._var,
            font=self.theme["font"],
            bg=self.theme["entry_bg"], fg=self.theme["entry_fg"],
            insertbackground=self.theme["fg"],
            relief="flat", bd=1, highlightthickness=1,
            highlightbackground=self.theme["border"],
            highlightcolor=self.theme["accent"], **kw
        )
        self._tk.bind("<KeyRelease>", self._on_key)
        self._tk.bind("<Return>", lambda e: self._fire_enter())
        self._tk.bind("<FocusIn>", self._clear_placeholder)   # FIX
        self._tk.bind("<FocusOut>", self._restore_placeholder)  # FIX

        if placeholder and not value:
            self._show_placeholder()

    def _show_placeholder(self):
        if not self._var.get():
            self._placeholder_active = True
            self._tk.config(fg=self.theme["border"])
            self._var.set(self._placeholder)

    def _restore_placeholder(self, e=None):
        # FIX: اگه خالی شد دوباره placeholder نشون بده
        if not self._var.get() and self._placeholder:
            self._show_placeholder()

    def _clear_placeholder(self, e=None):
        if self._placeholder_active:
            self._placeholder_active = False
            self._var.set("")
            self._tk.config(fg=self.theme["entry_fg"])

    def _on_key(self, e=None):
        if self._placeholder_active:
            # FIX: اولین تایپ placeholder را پاک کن
            self._clear_placeholder()
        v = self._var.get()
        if self._validate and not self._validate(v):
            self._tk.config(highlightbackground="red", highlightcolor="red")
        else:
            self._tk.config(highlightbackground=self.theme["border"],
                            highlightcolor=self.theme["accent"])
        if self._on_change:
            self._on_change(v)

    def _fire_enter(self):
        if self._on_enter:
            self._on_enter(self.value)

    def on_enter(self, cb):
        self._on_enter = cb
        return self

    def on_change(self, cb):
        self._on_change = cb
        return self

    @property
    def value(self):
        return "" if self._placeholder_active else self._var.get()

    @value.setter
    def value(self, v):
        self._clear_placeholder()
        self._var.set(v)
        if not v:
            self._restore_placeholder()

    def clear(self):
        self._var.set("")
        if self._placeholder:
            self._show_placeholder()
        return self


class Text(Widget):
    def _build(self, value="", **kw):
        self._tk = tk.Text(
            self.parent._root, font=self.theme["font"],
            bg=self.theme["entry_bg"], fg=self.theme["entry_fg"],
            insertbackground=self.theme["fg"],
            selectbackground=self.theme["select_bg"],   # FIX
            selectforeground=self.theme["select_fg"],   # FIX
            relief="flat", bd=1, highlightthickness=1,
            highlightbackground=self.theme["border"],
            highlightcolor=self.theme["accent"], **kw
        )
        if value:
            self._tk.insert("1.0", value)

    @property
    def value(self):
        return self._tk.get("1.0", "end-1c")

    @value.setter
    def value(self, v):
        self._tk.delete("1.0", "end")
        self._tk.insert("1.0", v)

    def clear(self):
        self._tk.delete("1.0", "end")
        return self


class Checkbox(Widget):
    def _build(self, text="", value=False, command=None, **kw):
        self._var = tk.BooleanVar(value=value)
        self._cb = command
        self._tk = tk.Checkbutton(
            self.parent._root, text=text, variable=self._var,
            font=self.theme["font"],
            bg=self.theme["bg"], fg=self.theme["fg"],
            activebackground=self.theme["bg"],
            selectcolor=self.theme["entry_bg"],
            command=self._invoke, **kw
        )

    def _invoke(self):
        if self._cb:
            self._cb(self._var.get())

    @property
    def value(self):
        return self._var.get()

    @value.setter
    def value(self, v):
        self._var.set(bool(v))


class Radio(Widget):
    def __init__(self, parent, theme, options=None, value=None, command=None, **kw):
        # FIX: نبود self.theme باعث خطا می‌شد
        self.parent = parent
        self.theme = theme
        self._options = options or []
        self._var = tk.StringVar(value=value or (self._options[0] if self._options else ""))
        self._cb = command
        self._group = tk.Frame(parent._root, bg=theme["bg"])
        self._tk = self._group
        self._build_buttons(**kw)

    def _build_buttons(self, **kw):
        for opt in self._options:
            rb = tk.Radiobutton(
                self._group, text=opt, value=opt, variable=self._var,
                font=self.theme["font"],
                bg=self.theme["bg"], fg=self.theme["fg"],
                activebackground=self.theme["bg"],
                selectcolor=self.theme["entry_bg"],
                command=self._invoke, **kw
            )
            rb.pack(anchor="w")

    def _invoke(self):
        if self._cb:
            self._cb(self._var.get())

    @property
    def value(self):
        return self._var.get()

    @value.setter
    def value(self, v):
        self._var.set(v)


class Slider(Widget):
    def _build(self, from_=0, to=100, value=0, command=None, **kw):
        self._var = tk.DoubleVar(value=value)
        self._cb = command
        self._tk = tk.Scale(
            self.parent._root, from_=from_, to=to, orient="horizontal",
            variable=self._var,
            font=self.theme["font"],
            bg=self.theme["bg"], fg=self.theme["fg"],
            troughcolor=self.theme["border"],
            highlightthickness=0,
            command=lambda v: self._cb(float(v)) if self._cb else None,
            **kw
        )

    @property
    def value(self):
        return self._var.get()

    @value.setter
    def value(self, v):
        self._var.set(v)


class Dropdown(Widget):
    def _build(self, options=None, value=None, command=None, **kw):
        self._options = options or []
        self._var = tk.StringVar(value=value or (self._options[0] if self._options else ""))
        self._cb = command
        self._tk = tk.OptionMenu(
            self.parent._root, self._var, *self._options,
            command=lambda v: self._cb(v) if self._cb else None
        )
        self._tk.config(
            font=self.theme["font"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_active"],
            relief="flat", bd=0, highlightthickness=0, **kw
        )
        self._tk["menu"].config(
            font=self.theme["font"],
            bg=self.theme["entry_bg"], fg=self.theme["entry_fg"]
        )

    @property
    def value(self):
        return self._var.get()

    @value.setter
    def value(self, v):
        self._var.set(v)


class Progress(Widget):
    def _build(self, value=0, **kw):
        # FIX: استایل تم dark
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Graphic.Horizontal.TProgressbar",
            troughcolor=self.theme["border"],
            background=self.theme["accent"],
            bordercolor=self.theme["border"],
        )
        self._tk = ttk.Progressbar(
            self.parent._root, maximum=100, value=value,
            style="Graphic.Horizontal.TProgressbar", **kw
        )

    @property
    def value(self):
        return self._tk["value"]

    @value.setter
    def value(self, v):
        self._tk["value"] = v

    def set(self, v):
        self._tk["value"] = v
        return self


class Separator(Widget):
    def _build(self, **kw):
        self._tk = tk.Frame(self.parent._root, height=1, bg=self.theme["border"], **kw)


class Listbox(Widget):
    def _build(self, items=None, command=None, **kw):
        self._cb = command
        self._tk = tk.Listbox(
            self.parent._root, font=self.theme["font"],
            bg=self.theme["entry_bg"], fg=self.theme["entry_fg"],
            selectbackground=self.theme["select_bg"],
            selectforeground=self.theme["select_fg"],
            relief="flat", bd=1, highlightthickness=1,
            highlightbackground=self.theme["border"],
            **kw
        )
        for it in (items or []):
            self._tk.insert("end", it)
        self._tk.bind("<<ListboxSelect>>", self._on_select)

    def _on_select(self, e=None):
        if self._cb:
            sel = self._tk.curselection()
            if sel:
                self._cb(self._tk.get(sel[0]))

    @property
    def value(self):
        sel = self._tk.curselection()
        return self._tk.get(sel[0]) if sel else None

    def add(self, item):
        self._tk.insert("end", item)
        return self

    def clear(self):
        self._tk.delete(0, "end")
        return self


class Frame(Widget):
    """FIX: حالا می‌تواند parent ویجت‌های فرزند باشد."""
    def _build(self, **kw):
        self._tk = tk.Frame(
            self.parent._root,
            bg=self.theme["bg"], **kw
        )
        # این فریم خودش به‌عنوان parent قابل استفاده است
        self._root = self._tk

    # متدهای ساخت ویجت داخل فریم
    def label(self, text="", bold=False, **kw):
        return Label(self, self.theme, text=text, bold=bold, **kw)

    def button(self, text="", command=None, **kw):
        return Button(self, self.theme, text=text, command=command, **kw)

    def entry(self, value="", placeholder="", validate=None, on_change=None, **kw):
        return Entry(self, self.theme, value=value, placeholder=placeholder,
                     validate=validate, on_change=on_change, **kw)

    def text(self, value="", **kw):
        return Text(self, self.theme, value=value, **kw)

    def checkbox(self, text="", value=False, command=None, **kw):
        return Checkbox(self, self.theme, text=text, value=value, command=command, **kw)

    def radio(self, options=None, value=None, command=None, **kw):
        return Radio(self, self.theme, options=options, value=value, command=command, **kw)

    def slider(self, from_=0, to=100, value=0, command=None, **kw):
        return Slider(self, self.theme, from_=from_, to=to, value=value, command=command, **kw)

    def dropdown(self, options=None, value=None, command=None, **kw):
        return Dropdown(self, self.theme, options=options, value=value, command=command, **kw)

    def progress(self, value=0, **kw):
        return Progress(self, self.theme, value=value, **kw)

    def separator(self, **kw):
        return Separator(self, self.theme, **kw)

    def listbox(self, items=None, command=None, **kw):
        return Listbox(self, self.theme, items=items, command=command, **kw)

    def frame(self, **kw):
        return Frame(self, self.theme, **kw)


# ============================================================
#  منوی بالا
# ============================================================

class MenuBar:
    def __init__(self, window):
        self._win = window
        self._menu = tk.Menu(window._root, font=window.theme["font"])
        window._root.config(menu=self._menu)

    def add(self, label):
        sub = tk.Menu(self._menu, tearoff=0, font=self._win.theme["font"])
        self._menu.add_cascade(label=label, menu=sub)
        return _SubMenu(sub, self._win)


class _SubMenu:
    def __init__(self, menu, window):
        self._menu = menu
        self._win = window

    def item(self, label, command=None):
        self._menu.add_command(label=label, command=command)
        return self

    def separator(self):
        self._menu.add_separator()
        return self

    def check(self, label, value=False, command=None):
        var = tk.BooleanVar(value=value)
        self._menu.add_checkbutton(
            label=label, variable=var,
            command=lambda: command(var.get()) if command else None
        )
        return var


# ============================================================
#  دیالوگ‌ها
# ============================================================

class Dialogs:
    def __init__(self, window):
        self._win = window

    def alert(self, title, message):
        messagebox.showinfo(title, message, parent=self._win._root)

    def error(self, title, message):
        messagebox.showerror(title, message, parent=self._win._root)

    def confirm(self, title, message):
        return messagebox.askyesno(title, message, parent=self._win._root)

    def prompt(self, title, message="", default=""):
        return simpledialog.askstring(
            title, message, initialvalue=default, parent=self._win._root
        )

    def choose(self, title, message, options):
        """یک انتخاب از لیست برمی‌گرداند."""
        choice = [None]
        dlg = tk.Toplevel(self._win._root)
        dlg.title(title)
        # FIX: ارتفاع پویا + غیرقابل‌تغییر
        dlg.geometry(f"320x{100 + 34 * len(options)}")
        dlg.resizable(False, False)
        dlg.configure(bg=self._win.theme["bg"])
        dlg.transient(self._win._root)
        dlg.grab_set()

        tk.Label(dlg, text=message, bg=self._win.theme["bg"],
                 fg=self._win.theme["fg"], font=self._win.theme["font"]).pack(pady=8)

        for opt in options:
            def _pick(o=opt):
                choice[0] = o
                dlg.destroy()
            tk.Button(
                dlg, text=opt, font=self._win.theme["font"],
                bg=self._win.theme["btn_bg"], fg=self._win.theme["btn_fg"],
                relief="flat", command=_pick
            ).pack(fill="x", padx=10, pady=2)

        dlg.wait_window()
        return choice[0]

    def open_file(self, title="انتخاب فایل"):
        return filedialog.askopenfilename(title=title, parent=self._win._root)

    def save_file(self, title="ذخیره فایل"):
        return filedialog.asksaveasfilename(title=title, parent=self._win._root)


# ============================================================
#  پنجره اصلی
# ============================================================

class Window:
    def __init__(self, title="Window", width=500, height=400, theme="light"):
        self.theme = THEMES[theme] if isinstance(theme, str) else theme
        self._root = tk.Tk()
        self._root.title(title)
        self._root.geometry(f"{width}x{height}")
        self._root.configure(bg=self.theme["bg"])
        self._root.option_add("*Font", self.theme["font"])
        self._root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._on_close_cb = None
        self.dialogs = Dialogs(self)
        self._current_parent = self

    # --- ساخت ویجت‌ها ---
    def label(self, text="", bold=False, **kw):
        return Label(self, self.theme, text=text, bold=bold, **kw)

    def button(self, text="", command=None, **kw):
        return Button(self, self.theme, text=text, command=command, **kw)

    def entry(self, value="", placeholder="", validate=None, on_change=None, **kw):
        return Entry(self, self.theme, value=value, placeholder=placeholder,
                     validate=validate, on_change=on_change, **kw)

    def text(self, value="", **kw):
        return Text(self, self.theme, value=value, **kw)

    def checkbox(self, text="", value=False, command=None, **kw):
        return Checkbox(self, self.theme, text=text, value=value, command=command, **kw)

    def radio(self, options=None, value=None, command=None, **kw):
        return Radio(self, self.theme, options=options, value=value, command=command, **kw)

    def slider(self, from_=0, to=100, value=0, command=None, **kw):
        return Slider(self, self.theme, from_=from_, to=to, value=value, command=command, **kw)

    def dropdown(self, options=None, value=None, command=None, **kw):
        return Dropdown(self, self.theme, options=options, value=value, command=command, **kw)

    def progress(self, value=0, **kw):
        return Progress(self, self.theme, value=value, **kw)

    def separator(self, **kw):
        return Separator(self, self.theme, **kw)

    def listbox(self, items=None, command=None, **kw):
        return Listbox(self, self.theme, items=items, command=command, **kw)

    def frame(self, **kw):
        return Frame(self, self.theme, **kw)

    def menubar(self):
        return MenuBar(self)

    # --- میان‌بر کیبورد ---
    def bind_key(self, key, callback):
        """مثال: bind_key('Escape', app.quit)"""
        self._root.bind(f"<{key}>", lambda e: callback())
        return self

    # --- بستن پنجره ---
    def _on_close(self):
        if self._on_close_cb:
            if self._on_close_cb() is False:
                return
        self._root.destroy()

    def on_close(self, cb):
        """cb اگر False برگرداند، بستن لغو می‌شود."""
        self._on_close_cb = cb
        return self

    # --- چرخه حیات ---
    def run(self):
        self._root.mainloop()

    def quit(self):
        self._root.quit()

    def destroy(self):
        self._root.destroy()


# ============================================================
#  Tooltip
# ============================================================

class _Tooltip:
    def __init__(self, widget, text, theme):
        self.widget = widget
        self.text = text
        self.theme = theme          # FIX: استفاده از تم
        self.tip = None
        widget.bind("<Enter>", self._show)
        widget.bind("<Leave>", self._hide)
        widget.bind("<ButtonPress>", self._hide)

    def _show(self, e=None):
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        # FIX: رنگ از تم
        tk.Label(
            self.tip, text=self.text,
            bg=self.theme["entry_bg"], fg=self.theme["entry_fg"],
            relief="solid", borderwidth=1,
            font=("Segoe UI", 9), padx=4, pady=2
        ).pack()

    def _hide(self, e=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None