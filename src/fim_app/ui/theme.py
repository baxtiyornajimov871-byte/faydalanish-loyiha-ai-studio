"""Integrex (FIM) Tkinter/ttk yagona premium to‘q rangli dizayn mavzusi."""
from __future__ import annotations

import ctypes
import os
import tkinter as tk
from tkinter import ttk


class Palette:
    BG = "#090d16"
    SIDEBAR = "#0c1220"
    PANEL = "#11192b"
    PANEL_ALT = "#182338"
    CARD = "#152033"
    BORDER = "#22314a"
    TEXT = "#eef3fb"
    MUTED = "#94a7c4"
    DIM = "#5f7290"
    ACCENT = "#2dd4bf"
    BLUE = "#60a5fa"
    YELLOW = "#fbbf24"
    RED = "#fb7185"
    PURPLE = "#a78bfa"


def enable_windows_dpi_awareness() -> None:
    """Windows 10/11 da yuqori DPI masshtabini imkon qadar jarayon darajasida yoqadi."""
    if os.name != "nt":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
        return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


def configure_styles(root: tk.Tk) -> None:
    """Barcha sahifalar uchun yagona, Windows ttk bilan mos dark style'larni sozlaydi."""
    style = ttk.Style(root)
    # 'clam' rang va holat xaritalarini Windows native theme'dan ko'ra izchilroq qo‘llaydi.
    style.theme_use("clam")
    style.configure(
        ".",
        font=("Segoe UI", 10),
        background=Palette.BG,
        foreground=Palette.TEXT,
    )

    style.configure(
        "Treeview",
        background=Palette.CARD,
        fieldbackground=Palette.CARD,
        foreground=Palette.TEXT,
        rowheight=36,
        borderwidth=0,
        relief="flat",
        font=("Segoe UI", 9),
        padding=(4, 3),
    )
    style.map(
        "Treeview",
        background=[("selected", "#1e3a5f")],
        foreground=[("selected", "#ffffff")],
    )
    style.configure(
        "Treeview.Heading",
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        font=("Segoe UI Semibold", 9),
        relief="flat",
        borderwidth=0,
        padding=(12, 10),
    )
    style.map(
        "Treeview.Heading",
        background=[("pressed", Palette.PANEL), ("active", "#20304a")],
        foreground=[("disabled", Palette.DIM), ("!disabled", Palette.TEXT)],
    )

    button_font = ("Segoe UI Semibold", 9)
    style.configure(
        "TButton",
        padding=(14, 9),
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        borderwidth=1,
        relief="flat",
        focusthickness=1,
        focuscolor=Palette.BLUE,
        font=button_font,
    )
    style.map(
        "TButton",
        background=[
            ("disabled", "#151e2e"),
            ("pressed", "#0d1728"),
            ("active", "#22324b"),
        ],
        foreground=[
            ("disabled", Palette.DIM),
            ("!disabled", Palette.TEXT),
        ],
        bordercolor=[
            ("disabled", "#1b2638"),
            ("focus", Palette.BLUE),
            ("!focus", Palette.BORDER),
        ],
        relief=[("pressed", "sunken"), ("!pressed", "flat")],
    )

    style.configure(
        "Accent.TButton",
        padding=(14, 9),
        background=Palette.ACCENT,
        foreground="#06201d",
        borderwidth=1,
        relief="flat",
        focusthickness=1,
        focuscolor=Palette.TEXT,
        font=button_font,
    )
    style.map(
        "Accent.TButton",
        background=[
            ("disabled", "#24423f"),
            ("pressed", "#16a895"),
            ("active", "#5ee6d3"),
        ],
        foreground=[("disabled", "#718f8b"), ("!disabled", "#06201d")],
        bordercolor=[("focus", Palette.TEXT), ("!focus", Palette.ACCENT)],
        relief=[("pressed", "sunken"), ("!pressed", "flat")],
    )

    style.configure(
        "Primary.TButton",
        padding=(14, 9),
        background=Palette.BLUE,
        foreground="#07182b",
        borderwidth=1,
        relief="flat",
        focusthickness=1,
        focuscolor=Palette.TEXT,
        font=button_font,
    )
    style.map(
        "Primary.TButton",
        background=[
            ("disabled", "#26364b"),
            ("pressed", "#347bc8"),
            ("active", "#83b9ff"),
        ],
        foreground=[("disabled", "#8192a8"), ("!disabled", "#07182b")],
        bordercolor=[("focus", Palette.TEXT), ("!focus", Palette.BLUE)],
        relief=[("pressed", "sunken"), ("!pressed", "flat")],
    )

    style.configure(
        "Danger.TButton",
        padding=(14, 9),
        background="#542638",
        foreground="#ffdce3",
        borderwidth=1,
        relief="flat",
        focusthickness=1,
        focuscolor=Palette.RED,
        font=button_font,
    )
    style.map(
        "Danger.TButton",
        background=[
            ("disabled", "#2b202b"),
            ("pressed", "#7b3047"),
            ("active", "#713047"),
        ],
        foreground=[("disabled", "#8a6b77"), ("!disabled", "#ffdce3")],
        bordercolor=[("focus", Palette.RED), ("!focus", "#713047")],
        relief=[("pressed", "sunken"), ("!pressed", "flat")],
    )

    style.configure(
        "TEntry",
        fieldbackground=Palette.PANEL_ALT,
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        insertcolor=Palette.TEXT,
        padding=(10, 8),
        borderwidth=1,
        relief="flat",
        lightcolor=Palette.BORDER,
        darkcolor=Palette.BORDER,
    )
    style.map(
        "TEntry",
        fieldbackground=[
            ("disabled", "#111a29"),
            ("readonly", Palette.PANEL),
            ("focus", "#1b2940"),
            ("!focus", Palette.PANEL_ALT),
        ],
        foreground=[
            ("disabled", Palette.DIM),
            ("readonly", Palette.TEXT),
            ("!disabled", Palette.TEXT),
        ],
        bordercolor=[("focus", Palette.ACCENT), ("!focus", Palette.BORDER)],
        lightcolor=[("focus", Palette.ACCENT), ("!focus", Palette.BORDER)],
        darkcolor=[("focus", Palette.ACCENT), ("!focus", Palette.BORDER)],
    )

    style.configure(
        "TCombobox",
        fieldbackground=Palette.PANEL_ALT,
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        arrowcolor=Palette.MUTED,
        padding=(10, 8),
        borderwidth=1,
        relief="flat",
        lightcolor=Palette.BORDER,
        darkcolor=Palette.BORDER,
    )
    style.map(
        "TCombobox",
        fieldbackground=[
            ("disabled", "#111a29"),
            ("readonly", Palette.PANEL_ALT),
            ("focus", "#1b2940"),
            ("!focus", Palette.PANEL_ALT),
        ],
        background=[
            ("disabled", "#111a29"),
            ("pressed", Palette.PANEL),
            ("active", "#22324b"),
        ],
        foreground=[
            ("disabled", Palette.DIM),
            ("readonly", Palette.TEXT),
            ("!disabled", Palette.TEXT),
        ],
        arrowcolor=[
            ("disabled", Palette.DIM),
            ("pressed", Palette.ACCENT),
            ("active", Palette.TEXT),
        ],
        bordercolor=[("focus", Palette.ACCENT), ("!focus", Palette.BORDER)],
        lightcolor=[("focus", Palette.ACCENT), ("!focus", Palette.BORDER)],
        darkcolor=[("focus", Palette.ACCENT), ("!focus", Palette.BORDER)],
    )
    style.map(
        "TCombobox",
        selectbackground=[("readonly", "#1e3a5f")],
        selectforeground=[("readonly", "#ffffff")],
    )

    style.configure(
        "TCheckbutton",
        background=Palette.PANEL,
        foreground=Palette.TEXT,
        font=("Segoe UI", 10),
        padding=(3, 3),
    )
    style.map(
        "TCheckbutton",
        background=[("active", Palette.PANEL)],
        foreground=[("disabled", Palette.DIM), ("!disabled", Palette.TEXT)],
    )
    style.configure(
        "TSpinbox",
        fieldbackground=Palette.PANEL_ALT,
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        arrowcolor=Palette.MUTED,
        padding=(10, 8),
    )
    for scrollbar_style in ("Vertical.TScrollbar", "Horizontal.TScrollbar"):
        style.configure(
            scrollbar_style,
            background=Palette.PANEL_ALT,
            troughcolor=Palette.BG,
            bordercolor=Palette.BG,
            arrowcolor=Palette.MUTED,
            darkcolor=Palette.PANEL_ALT,
            lightcolor=Palette.PANEL_ALT,
            relief="flat",
            width=12,
        )
        style.map(
            scrollbar_style,
            background=[
                ("disabled", Palette.PANEL),
                ("pressed", Palette.ACCENT),
                ("active", "#314663"),
            ],
            arrowcolor=[("disabled", Palette.DIM), ("active", Palette.TEXT)],
        )

    style.configure("TNotebook", background=Palette.BG, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=Palette.PANEL_ALT,
        foreground=Palette.MUTED,
        padding=(13, 9),
        font=("Segoe UI Semibold", 9),
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[
            ("selected", Palette.PANEL),
            ("active", "#20334c"),
        ],
        foreground=[
            ("selected", Palette.ACCENT),
            ("active", Palette.TEXT),
        ],
    )


def _find_scroll_target(widget: tk.Misc | None) -> tk.Canvas | None:
    """Kursor ostidagi vidjetdan yuqoriga yurib, mos skroll Canvas'ini topadi."""
    curr = widget
    while curr is not None:
        if isinstance(curr, (ttk.Treeview, tk.Text, tk.Listbox, ttk.Combobox)):
            return None
        candidate = getattr(curr, "_integrex_scroll_canvas", None)
        if candidate is not None:
            return candidate
        curr = getattr(curr, "master", None)
    return None


def _scroll_canvas_for_event(canvas: tk.Canvas, event) -> bool:
    """Windows (<MouseWheel>) va Linux (<Button-4>/<Button-5>) g‘ildiragini aylantiradi."""
    try:
        if not canvas.winfo_exists() or not canvas.winfo_ismapped():
            return False
        inner = getattr(canvas, "_integrex_scroll_inner", None)
        if inner is not None and inner.winfo_reqheight() <= canvas.winfo_height() + 2:
            return False
    except tk.TclError:
        return False

    num = getattr(event, "num", None)
    delta = getattr(event, "delta", 0)
    if num == 4:
        canvas.yview_scroll(-2, "units")
        return True
    if num == 5:
        canvas.yview_scroll(2, "units")
        return True
    if delta:
        steps = -int(delta / 120) * 2 if abs(delta) >= 120 else (-1 if delta > 0 else 1)
        if steps != 0:
            canvas.yview_scroll(steps, "units")
            return True
    return False


def _dispatch_mousewheel(event) -> None:
    widget = getattr(event, "widget", None)
    if widget is None:
        return
    canvas = _find_scroll_target(widget)
    if canvas is None:
        return
    _scroll_canvas_for_event(canvas, event)


def install_scroll_router(root: tk.Misc) -> None:
    """Bitta global sichqoncha g‘ildiragi yo‘naltiruvchisini takrorlanmasdan o‘rnatadi."""
    toplevel = root.winfo_toplevel()
    if getattr(toplevel, "_integrex_scroll_router_installed", False):
        return
    toplevel._integrex_scroll_router_installed = True
    toplevel.bind_all("<MouseWheel>", _dispatch_mousewheel, add="+")
    toplevel.bind_all("<Button-4>", _dispatch_mousewheel, add="+")
    toplevel.bind_all("<Button-5>", _dispatch_mousewheel, add="+")


def register_scrollable_canvas(canvas: tk.Canvas, inner: tk.Frame) -> None:
    """Canvas va ichki konteynerni global skroll yo‘naltiruvchisiga bog‘laydi."""
    canvas._integrex_scroll_canvas = canvas
    canvas._integrex_scroll_inner = inner
    inner._integrex_scroll_canvas = canvas
    install_scroll_router(canvas)


def create_scrollable_page(parent: tk.Frame) -> tk.Frame:
    """Sahifani oynaga mos cho‘zadi va zarur bo‘lsa vertikal scroll beradi."""
    parent.grid_rowconfigure(0, weight=1)
    parent.grid_columnconfigure(0, weight=1)

    canvas = tk.Canvas(parent, bg=Palette.BG, highlightthickness=0, bd=0)
    vscroll = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=vscroll.set)
    canvas.grid(row=0, column=0, sticky="nsew")
    vscroll.grid(row=0, column=1, sticky="ns")
    vscroll.grid_remove()

    inner = tk.Frame(canvas, bg=Palette.BG)
    window_id = canvas.create_window((0, 0), window=inner, anchor="nw")

    def _sync_scroll(_event=None) -> None:
        if not canvas.winfo_exists() or not inner.winfo_exists():
            return
        c_w = canvas.winfo_width()
        c_h = canvas.winfo_height()
        if c_w <= 1 or c_h <= 1:
            return
        req_h = max(inner.winfo_reqheight(), 1)
        target_h = max(c_h, req_h)
        canvas.itemconfigure(window_id, width=c_w, height=target_h)
        canvas.configure(scrollregion=(0, 0, c_w, target_h))
        if req_h > c_h + 2:
            if not vscroll.winfo_manager():
                vscroll.grid()
        else:
            if vscroll.winfo_manager():
                vscroll.grid_remove()
            canvas.yview_moveto(0.0)

    canvas.bind("<Configure>", _sync_scroll, add="+")
    inner.bind("<Configure>", _sync_scroll, add="+")
    register_scrollable_canvas(canvas, inner)
    return inner


def create_page_header(
    parent: tk.Widget,
    eyebrow: str,
    title: str,
    subtitle: str,
    badge_text: str | None = None,
    badge_fg: str = Palette.ACCENT,
) -> tk.Frame:
    header = tk.Frame(parent, bg=Palette.BG)
    header.pack(fill="x", pady=(0, 14))

    left = tk.Frame(header, bg=Palette.BG)
    left.pack(side="left", fill="x", expand=True)

    tk.Label(
        left,
        text=eyebrow,
        bg=Palette.BG,
        fg=Palette.ACCENT,
        font=("Segoe UI Semibold", 8),
    ).pack(anchor="w")
    tk.Label(
        left,
        text=title,
        bg=Palette.BG,
        fg=Palette.TEXT,
        font=("Segoe UI Semibold", 19),
        justify="left",
        anchor="w",
    ).pack(anchor="w", pady=(3, 5))

    subtitle_label = tk.Label(
        left,
        text=subtitle,
        bg=Palette.BG,
        fg=Palette.MUTED,
        font=("Segoe UI", 9, "normal"),
        justify="left",
        anchor="w",
        wraplength=760,
    )
    subtitle_label.pack(anchor="w", fill="x")
    left.bind(
        "<Configure>",
        lambda event: subtitle_label.configure(wraplength=max(180, event.width - 12)),
        add="+",
    )

    if badge_text:
        badge = tk.Frame(
            header,
            bg=Palette.PANEL_ALT,
            highlightbackground=Palette.BORDER,
            highlightthickness=1,
        )
        badge.pack(side="right", anchor="n", padx=(10, 0), pady=(4, 0))
        tk.Label(
            badge,
            text=badge_text,
            bg=Palette.PANEL_ALT,
            fg=badge_fg or Palette.MUTED,
            padx=10,
            pady=5,
            font=("Segoe UI Semibold", 8),
        ).pack()
    return header


def create_metric_card(
    parent: tk.Widget,
    title: str,
    value: str,
    subtitle: str,
    accent: str,
    column: int,
    total_columns: int = 4,
    *,
    font_size: int = 20,
) -> tk.Label:
    card = tk.Frame(
        parent,
        bg=Palette.CARD,
        highlightbackground=Palette.BORDER,
        highlightthickness=1,
    )
    card.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=(0 if column == 0 else 5, 5 if column < total_columns - 1 else 0),
    )

    accent_bar = tk.Frame(card, bg=accent, width=4)
    accent_bar.pack(side="left", fill="y")
    content = tk.Frame(card, bg=Palette.CARD)
    content.pack(side="left", fill="both", expand=True, padx=16, pady=12)

    tk.Label(
        content,
        text=title,
        bg=Palette.CARD,
        fg=Palette.MUTED,
        font=("Segoe UI Semibold", 9),
        anchor="w",
        justify="left",
        wraplength=240,
    ).pack(anchor="w", fill="x", pady=(0, 3))

    value_label = tk.Label(
        content,
        text=value,
        bg=Palette.CARD,
        fg=Palette.TEXT,
        font=("Segoe UI Semibold", font_size),
        anchor="w",
        justify="left",
        wraplength=240,
    )
    value_label.pack(anchor="w", fill="x")

    subtitle_label = tk.Label(
        content,
        text=subtitle,
        bg=Palette.CARD,
        fg=Palette.DIM,
        font=("Segoe UI", 8),
        anchor="w",
        justify="left",
        wraplength=240,
    )
    subtitle_label.pack(anchor="w", fill="x", pady=(3, 0))

    def _fit_text(event) -> None:
        width = max(100, event.width - 2)
        for label in (value_label, subtitle_label):
            label.configure(wraplength=width)

    content.bind("<Configure>", _fit_text, add="+")
    return value_label


def create_card_panel(
    parent: tk.Widget,
    padding_x: int = 18,
    padding_y: int = 16,
    *,
    apply_default_pack_padding: bool = True,
) -> tuple[tk.Frame, tk.Frame]:
    outer = tk.Frame(
        parent,
        bg=Palette.PANEL,
        highlightbackground=Palette.BORDER,
        highlightthickness=1,
    )
    inner = tk.Frame(outer, bg=Palette.PANEL)
    inner.pack(fill="both", expand=True, padx=padding_x, pady=padding_y)

    # Tashqi panel uchun standart vertikal oraliq; chaqiruvdagi pady berilsa, u ustun qoladi.
    if apply_default_pack_padding:
        outer.pack_configure(pady=(0, 14))
    return outer, inner
