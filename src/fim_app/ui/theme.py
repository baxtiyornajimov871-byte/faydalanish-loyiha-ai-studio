"""Integrex (FIM) Tkinter/ttk yagona to‘q rangli dizayn mavzusi va yordamchi komponentlar."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class Palette:
    BG = "#0a0f1c"
    SIDEBAR = "#0d1626"
    PANEL = "#111c2e"
    PANEL_ALT = "#16243a"
    CARD = "#142136"
    BORDER = "#26364d"
    TEXT = "#e8eff8"
    MUTED = "#8fa3bd"
    DIM = "#627692"
    ACCENT = "#36c7a0"
    BLUE = "#5b8def"
    YELLOW = "#e8bd62"
    RED = "#ff657a"
    PURPLE = "#9f8eff"


def configure_styles(root: tk.Tk) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=("Segoe UI", 10), background=Palette.BG, foreground=Palette.TEXT)
    style.configure(
        "Treeview",
        background=Palette.PANEL,
        fieldbackground=Palette.PANEL,
        foreground=Palette.TEXT,
        rowheight=34,
        borderwidth=0,
        font=("Segoe UI", 9),
    )
    style.configure(
        "Treeview.Heading",
        background=Palette.PANEL_ALT,
        foreground=Palette.MUTED,
        font=("Segoe UI Semibold", 9),
        relief="flat",
        padding=(10, 9),
    )
    style.map(
        "Treeview",
        background=[("selected", "#24476a")],
        foreground=[("selected", "#ffffff")],
    )
    style.configure(
        "TButton",
        padding=(13, 9),
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        borderwidth=0,
        focusthickness=0,
        font=("Segoe UI Semibold", 9),
    )
    style.map(
        "TButton",
        background=[("active", "#263b58"), ("disabled", "#172235")],
        foreground=[("disabled", "#64748b")],
    )
    style.configure(
        "Accent.TButton",
        background=Palette.ACCENT,
        foreground="#071711",
        font=("Segoe UI Semibold", 9),
        padding=(14, 9),
    )
    style.map("Accent.TButton", background=[("active", "#55d9b5")])
    style.configure(
        "Primary.TButton",
        background=Palette.BLUE,
        foreground="#ffffff",
        font=("Segoe UI Semibold", 9),
        padding=(14, 9),
    )
    style.map("Primary.TButton", background=[("active", "#739ff3")])
    style.configure(
        "Danger.TButton",
        background="#422333",
        foreground="#ff9aaa",
        font=("Segoe UI Semibold", 9),
        padding=(13, 9),
    )
    style.map("Danger.TButton", background=[("active", "#5a2b3e")])
    style.configure(
        "TEntry",
        fieldbackground=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        insertcolor=Palette.TEXT,
        padding=9,
        borderwidth=0,
    )
    style.configure(
        "TCombobox",
        fieldbackground=Palette.PANEL_ALT,
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        arrowcolor=Palette.MUTED,
        padding=7,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", Palette.PANEL_ALT)],
        foreground=[("readonly", Palette.TEXT)],
    )
    style.configure(
        "TCheckbutton",
        background=Palette.PANEL,
        foreground=Palette.TEXT,
        font=("Segoe UI", 10),
    )
    style.map("TCheckbutton", background=[("active", Palette.PANEL)])
    style.configure(
        "TSpinbox",
        fieldbackground=Palette.PANEL_ALT,
        background=Palette.PANEL_ALT,
        foreground=Palette.TEXT,
        arrowcolor=Palette.MUTED,
        padding=7,
    )
    style.configure(
        "Vertical.TScrollbar",
        background=Palette.PANEL_ALT,
        troughcolor=Palette.PANEL,
        bordercolor=Palette.PANEL,
        arrowcolor=Palette.MUTED,
    )
    style.configure(
        "Horizontal.TScrollbar",
        background=Palette.PANEL_ALT,
        troughcolor=Palette.PANEL,
        bordercolor=Palette.PANEL,
        arrowcolor=Palette.MUTED,
    )
    style.configure("TNotebook", background=Palette.BG, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=Palette.PANEL_ALT,
        foreground=Palette.MUTED,
        padding=(13, 9),
        font=("Segoe UI Semibold", 9),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", Palette.PANEL), ("active", "#20334c")],
        foreground=[("selected", Palette.ACCENT), ("active", Palette.TEXT)],
    )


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
        left, text=eyebrow, bg=Palette.BG, fg=Palette.ACCENT,
        font=("Segoe UI Semibold", 8),
    ).pack(anchor="w")
    tk.Label(
        left, text=title, bg=Palette.BG, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 18),
    ).pack(anchor="w", pady=(2, 2))
    tk.Label(
        left, text=subtitle, bg=Palette.BG, fg=Palette.MUTED,
        font=("Segoe UI", 9), justify="left", wraplength=880,
    ).pack(anchor="w")
    if badge_text:
        tk.Label(
            header, text=badge_text, bg=Palette.PANEL_ALT, fg=badge_fg,
            padx=12, pady=6, font=("Segoe UI Semibold", 8),
        ).pack(side="right", anchor="n", pady=(4, 0))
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
    font_size: int = 17,
) -> tk.Label:
    card = tk.Frame(
        parent,
        bg=Palette.PANEL,
        highlightbackground=Palette.BORDER,
        highlightthickness=1,
    )
    card.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=(0 if column == 0 else 6, 6 if column < total_columns - 1 else 0),
    )
    tk.Frame(card, bg=accent, height=3).pack(fill="x")
    tk.Label(
        card, text=title, bg=Palette.PANEL, fg=Palette.MUTED,
        font=("Segoe UI Semibold", 8),
    ).pack(anchor="w", padx=14, pady=(10, 4))
    label = tk.Label(
        card, text=value, bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", font_size),
    )
    label.pack(anchor="w", padx=14)
    tk.Label(
        card, text=subtitle, bg=Palette.PANEL, fg=Palette.DIM,
        font=("Segoe UI", 8),
    ).pack(anchor="w", padx=14, pady=(4, 10))
    return label


def create_card_panel(parent: tk.Widget, padding_x: int = 16, padding_y: int = 14) -> tuple[tk.Frame, tk.Frame]:
    outer = tk.Frame(
        parent,
        bg=Palette.PANEL,
        highlightbackground=Palette.BORDER,
        highlightthickness=1,
    )
    inner = tk.Frame(outer, bg=Palette.PANEL)
    inner.pack(fill="both", expand=True, padx=padding_x, pady=padding_y)
    return outer, inner
