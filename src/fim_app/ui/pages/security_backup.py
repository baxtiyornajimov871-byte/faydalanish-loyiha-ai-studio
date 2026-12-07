"""5-ekran (Xavfsizlik markazi) va 6-ekran (Zaxira nusxalari) sahifalari."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from fim_app.ui.theme import Palette, create_card_panel, create_metric_card, create_page_header


def build_security_page(app, parent: tk.Frame) -> None:
    create_page_header(
        parent,
        "05 / KRIPTOGRAFIK VA TIZIM HIMOYASI",
        "Xavfsizlik markazi",
        "Etalon HMAC-SHA256, jurnal HMAC zanjiri, fim.db.event.guard, Windows DPAPI kaliti va katalog ruxsatlarini haqiqiy vaqtda tekshirish markazi.",
        badge_text="DPAPI · HMAC · ACL",
    )

    cards = tk.Frame(parent, bg=Palette.BG)
    cards.pack(fill="x", pady=(0, 14))
    for col in range(4):
        cards.grid_columnconfigure(col, weight=1, uniform="sec_metric")
    app.sec_card_baseline = create_metric_card(cards, "ETALON IMZOSI", "Tekshirilmagan", "HMAC-SHA256", Palette.ACCENT, 0)
    app.sec_card_journal = create_metric_card(cards, "JURNAL ZANJIRI", "Tekshirilmagan", "Anchor va Event Guard", Palette.BLUE, 1)
    app.sec_card_key = create_metric_card(cards, "KALIT HIMOYASI", "Tekshirilmagan", "Windows DPAPI / ACL", Palette.YELLOW, 2)
    app.sec_card_path = create_metric_card(cards, "KATALOG XAVFSIZLIGI", "Tekshirilmagan", "Symlink va Reparse nazorati", Palette.PURPLE, 3)

    ctrl_outer, ctrl = create_card_panel(parent, padding_x=16, padding_y=12)
    ctrl_outer.pack(fill="x", pady=(0, 12))
    btn_row = tk.Frame(ctrl, bg=Palette.PANEL)
    btn_row.pack(fill="x")
    ttk.Button(
        btn_row, text="To‘liq yaxlitlikni tekshirish (F8)", style="Accent.TButton",
        command=app._verify_integrity,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        btn_row, text="Kriptografik diagnostikani ishga tushirish", style="Primary.TButton",
        command=app._run_security_diagnostics,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        btn_row, text="Tanlangan jild ruxsat va havola auditi",
        command=app._audit_selected_folder_security,
    ).pack(side="left")
    ttk.Button(btn_row, text="Yangilash", command=app._refresh_security_page).pack(side="right")

    diag_outer, diag = create_card_panel(parent, padding_x=14, padding_y=12)
    diag_outer.pack(fill="both", expand=True)
    tk.Label(
        diag, text="XAVFSIZLIK DIAGNOSTIKASI VA KRIPTOGRAFIK HISOBOT", bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(anchor="w", pady=(0, 8))

    wrap = tk.Frame(diag, bg=Palette.PANEL)
    wrap.pack(fill="both", expand=True)
    app.security_diag_text = tk.Text(
        wrap, wrap="word", bg=Palette.CARD, fg=Palette.TEXT,
        relief="flat", font=("Consolas", 10), padx=14, pady=12,
    )
    scroll = ttk.Scrollbar(wrap, orient="vertical", command=app.security_diag_text.yview)
    app.security_diag_text.configure(yscrollcommand=scroll.set, state="disabled")
    app.security_diag_text.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")


def build_backup_page(app, parent: tk.Frame) -> None:
    create_page_header(
        parent,
        "06 / ZAXIRA VA TIKLASH",
        "Zaxira nusxalari",
        "Etalon yaratilganda SHA-256 bo‘yicha saqlanadigan atomik fayl nusxalari hamda DPAPI bilan himoyalangan .fimbackup arxivlarini boshqarish.",
        badge_text="BACKUPSTORE · .FIMBACKUP",
    )

    cards = tk.Frame(parent, bg=Palette.BG)
    cards.pack(fill="x", pady=(0, 14))
    for col in range(3):
        cards.grid_columnconfigure(col, weight=1, uniform="bak_metric")
    app.bak_card_count = create_metric_card(cards, "FAYL NUSXALARI", "0", ".bin SHA-256 ombori", Palette.ACCENT, 0, total_columns=3)
    app.bak_card_size = create_metric_card(cards, "OMBOR HAJMI", "0 B", "%LOCALAPPDATA%\\Integrex\\backups", Palette.BLUE, 1, total_columns=3)
    app.bak_card_verified = create_metric_card(cards, "ARXIV VA TEKSHIRUV", "Tayyor", "SQLite + DPAPI + Guard", Palette.PURPLE, 2, total_columns=3)

    ctrl_outer, ctrl = create_card_panel(parent, padding_x=16, padding_y=12)
    ctrl_outer.pack(fill="x", pady=(0, 12))
    row1 = tk.Frame(ctrl, bg=Palette.PANEL)
    row1.pack(fill="x", pady=(0, 8))
    ttk.Button(
        row1, text="Himoyalangan baza nusxasini saqlash (Ctrl+Shift+B)", style="Accent.TButton",
        command=app._export_secure_backup,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        row1, text="Zaxira arxivini tekshirish (F9)", style="Primary.TButton",
        command=app._verify_secure_backup,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        row1, text="Barcha .bin nusxalarni tekshirish",
        command=app._verify_all_backup_snapshots,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        row1, text="Tanlangan nusxadan tiklash",
        command=app._restore_selected_backup_snapshot,
    ).pack(side="left")
    ttk.Button(row1, text="Yangilash", command=app._refresh_backup_page).pack(side="right")

    app.backup_path_label = tk.Label(
        ctrl, text="Zaxira jildi: —", bg=Palette.PANEL, fg=Palette.MUTED,
        font=("Segoe UI", 8), anchor="w",
    )
    app.backup_path_label.pack(fill="x")

    tbl_outer, tbl_inner = create_card_panel(parent, padding_x=12, padding_y=12)
    tbl_outer.pack(fill="both", expand=True)
    wrap = tk.Frame(tbl_inner, bg=Palette.PANEL)
    wrap.pack(fill="both", expand=True)
    cols = ("digest", "file", "size", "mtime", "status")
    app.backup_table = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="browse")
    for col, title, width in (
        ("digest", "SHA-256 NUSXA", 250),
        ("file", "BOG‘LANGAN ETALON FAYLI", 400),
        ("size", "HAJM", 95),
        ("mtime", "SAQLANGAN VAQT", 150),
        ("status", "HOLAT", 150),
    ):
        app.backup_table.heading(col, text=title)
        app.backup_table.column(col, width=width, minwidth=80, anchor="w", stretch=(col == "file"))
    y_scr = ttk.Scrollbar(wrap, orient="vertical", command=app.backup_table.yview)
    x_scr = ttk.Scrollbar(wrap, orient="horizontal", command=app.backup_table.xview)
    app.backup_table.configure(yscrollcommand=y_scr.set, xscrollcommand=x_scr.set)
    app.backup_table.grid(row=0, column=0, sticky="nsew")
    y_scr.grid(row=0, column=1, sticky="ns")
    x_scr.grid(row=1, column=0, sticky="ew")
    wrap.grid_rowconfigure(0, weight=1)
    wrap.grid_columnconfigure(0, weight=1)
    app.backup_table.tag_configure("ok", foreground=Palette.ACCENT)
    app.backup_table.tag_configure("bad", foreground=Palette.RED)
    app.backup_table.tag_configure("muted", foreground=Palette.MUTED)
