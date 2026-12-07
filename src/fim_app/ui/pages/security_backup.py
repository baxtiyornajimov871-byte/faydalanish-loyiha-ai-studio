"""5-ekran (Xavfsizlik markazi) va 6-ekran (Zaxira nusxalari) sahifalari."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from fim_app.ui.theme import (
    Palette,
    create_card_panel,
    create_metric_card,
    create_page_header,
    create_scrollable_page,
)


def build_security_page(app, parent: tk.Frame) -> None:
    content = create_scrollable_page(parent)
    create_page_header(
        content,
        "05 / KRIPTOGRAFIK VA TIZIM HIMOYASI",
        "Xavfsizlik markazi",
        "Etalon HMAC-SHA256, jurnal HMAC zanjiri, fim.db.event.guard, Windows DPAPI kaliti va katalog ruxsatlarini haqiqiy vaqtda tekshirish markazi.",
        badge_text="DPAPI · HMAC · ACL",
    )

    cards = tk.Frame(content, bg=Palette.BG)
    cards.pack(fill="x", pady=(0, 12))
    for col in range(4):
        cards.grid_columnconfigure(col, weight=1, uniform="sec_metric")
    app.sec_card_baseline = create_metric_card(cards, "ETALON IMZOSI", "Tekshirilmagan", "HMAC-SHA256", Palette.ACCENT, 0)
    app.sec_card_journal = create_metric_card(cards, "JURNAL ZANJIRI", "Tekshirilmagan", "Anchor va Event Guard", Palette.BLUE, 1)
    app.sec_card_key = create_metric_card(cards, "KALIT HIMOYASI", "Tekshirilmagan", "Windows DPAPI / ACL", Palette.YELLOW, 2)
    app.sec_card_path = create_metric_card(cards, "KATALOG XAVFSIZLIGI", "Tekshirilmagan", "Symlink va Reparse nazorati", Palette.PURPLE, 3)

    ctrl_outer, ctrl = create_card_panel(content, padding_x=14, padding_y=12)
    ctrl_outer.pack(fill="x", pady=(0, 12))
    toolbar = tk.Frame(ctrl, bg=Palette.PANEL)
    toolbar.pack(fill="x")
    for col in range(4):
        toolbar.grid_columnconfigure(col, weight=1, uniform="security_actions")
    ttk.Button(
        toolbar, text="To‘liq yaxlitlikni tekshirish (F8)", style="Accent.TButton",
        command=app._verify_integrity,
    ).grid(row=0, column=0, sticky="ew", padx=(0, 6), pady=2)
    ttk.Button(
        toolbar, text="Kriptografik diagnostikani ishga tushirish", style="Primary.TButton",
        command=app._run_security_diagnostics,
    ).grid(row=0, column=1, sticky="ew", padx=3, pady=2)
    ttk.Button(
        toolbar, text="Tanlangan jild ruxsat va havola auditi",
        command=app._audit_selected_folder_security,
    ).grid(row=0, column=2, sticky="ew", padx=3, pady=2)
    ttk.Button(
        toolbar, text="Yangilash (F5)", command=app._refresh_security_page,
    ).grid(row=0, column=3, sticky="ew", padx=(6, 0), pady=2)

    diag_outer, diag = create_card_panel(content, padding_x=14, padding_y=12)
    diag_outer.pack(fill="both", expand=True)
    tk.Label(
        diag, text="XAVFSIZLIK DIAGNOSTIKASI VA KRIPTOGRAFIK HISOBOT",
        bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(anchor="w", pady=(0, 8))
    tk.Label(
        diag, text="HMAC-SHA256  /  EVENT GUARD  /  DPAPI  /  ACL",
        bg=Palette.PANEL, fg=Palette.MUTED,
        font=("Segoe UI", 8),
    ).pack(anchor="w", pady=(0, 8))

    wrap = tk.Frame(diag, bg=Palette.PANEL)
    wrap.pack(fill="both", expand=True)
    app.security_diag_text = tk.Text(
        wrap, height=11, wrap="word", bg=Palette.CARD, fg=Palette.TEXT,
        insertbackground=Palette.TEXT, selectbackground="#24476a",
        selectforeground="#ffffff", relief="flat",
        font=("Consolas", 9), padx=12, pady=10,
        spacing1=3, spacing3=3,
    )
    scroll = ttk.Scrollbar(wrap, orient="vertical", command=app.security_diag_text.yview)
    app.security_diag_text.configure(yscrollcommand=scroll.set, state="disabled")
    app.security_diag_text.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")


def build_backup_page(app, parent: tk.Frame) -> None:
    content = create_scrollable_page(parent)
    create_page_header(
        content,
        "06 / ZAXIRA VA TIKLASH",
        "Zaxira nusxalari",
        "Etalon yaratilganda SHA-256 bo‘yicha saqlanadigan atomik fayl nusxalari hamda DPAPI bilan himoyalangan .fimbackup arxivlarini boshqarish.",
        badge_text="BACKUPSTORE · .FIMBACKUP",
    )

    cards = tk.Frame(content, bg=Palette.BG)
    cards.pack(fill="x", pady=(0, 12))
    for col in range(3):
        cards.grid_columnconfigure(col, weight=1, uniform="bak_metric")
    app.bak_card_count = create_metric_card(cards, "FAYL NUSXALARI", "0", ".bin SHA-256 ombori", Palette.ACCENT, 0, total_columns=3)
    app.bak_card_size = create_metric_card(cards, "OMBOR HAJMI", "0 B", "%LOCALAPPDATA%\\Integrex\\backups", Palette.BLUE, 1, total_columns=3)
    app.bak_card_verified = create_metric_card(cards, "ARXIV VA TEKSHIRUV", "Tayyor", "SQLite + DPAPI + Guard", Palette.PURPLE, 2, total_columns=3)

    actions = tk.Frame(content, bg=Palette.BG)
    actions.pack(fill="x", pady=(0, 10))
    actions.grid_columnconfigure(0, weight=1, uniform="backup_groups")
    actions.grid_columnconfigure(1, weight=1, uniform="backup_groups")

    secure_outer, secure = create_card_panel(actions, padding_x=12, padding_y=10, apply_default_pack_padding=False)
    secure_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
    tk.Label(
        secure, text="HIMOYALANGAN ARXIV  ·  .FIMBACKUP",
        bg=Palette.PANEL, fg=Palette.ACCENT,
        font=("Segoe UI Semibold", 9),
    ).pack(anchor="w", pady=(0, 8))
    secure_buttons = tk.Frame(secure, bg=Palette.PANEL)
    secure_buttons.pack(fill="x")
    secure_buttons.grid_columnconfigure(0, weight=1, uniform="secure_backup_buttons")
    secure_buttons.grid_columnconfigure(1, weight=1, uniform="secure_backup_buttons")
    ttk.Button(
        secure_buttons, text="Himoyalangan baza nusxasini saqlash (Ctrl+Shift+B)",
        style="Accent.TButton", command=app._export_secure_backup,
    ).grid(row=0, column=0, sticky="ew", padx=(0, 4))
    ttk.Button(
        secure_buttons, text="Zaxira arxivini tekshirish (F9)",
        style="Primary.TButton", command=app._verify_secure_backup,
    ).grid(row=0, column=1, sticky="ew", padx=(4, 0))
    tk.Label(
        secure, text="Ma’lumotlar bazasi, DPAPI kaliti va jurnal himoya belgisi",
        bg=Palette.PANEL, fg=Palette.MUTED, font=("Segoe UI", 8),
        anchor="w", justify="left", wraplength=520,
    ).pack(fill="x", pady=(7, 0))

    snapshot_outer, snapshot = create_card_panel(actions, padding_x=12, padding_y=10, apply_default_pack_padding=False)
    snapshot_outer.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
    tk.Label(
        snapshot, text="FAYL NUSXALARI  ·  .BIN",
        bg=Palette.PANEL, fg=Palette.BLUE,
        font=("Segoe UI Semibold", 9),
    ).pack(anchor="w", pady=(0, 8))
    snapshot_buttons = tk.Frame(snapshot, bg=Palette.PANEL)
    snapshot_buttons.pack(fill="x")
    snapshot_buttons.grid_columnconfigure(0, weight=1, uniform="bin_backup_buttons")
    snapshot_buttons.grid_columnconfigure(1, weight=1, uniform="bin_backup_buttons")
    ttk.Button(
        snapshot_buttons, text="Barcha .bin nusxalarni tekshirish",
        command=app._verify_all_backup_snapshots,
    ).grid(row=0, column=0, sticky="ew", padx=(0, 4))
    ttk.Button(
        snapshot_buttons, text="Tanlangan nusxadan tiklash",
        command=app._restore_selected_backup_snapshot,
    ).grid(row=0, column=1, sticky="ew", padx=(4, 0))
    tk.Label(
        snapshot, text="SHA-256 xesh bo‘yicha saqlangan fayl nusxalari",
        bg=Palette.PANEL, fg=Palette.MUTED, font=("Segoe UI", 8),
        anchor="w", justify="left", wraplength=520,
    ).pack(fill="x", pady=(7, 0))

    path_outer, path_panel = create_card_panel(content, padding_x=14, padding_y=10)
    path_outer.pack(fill="x", pady=(0, 10))
    path_header = tk.Frame(path_panel, bg=Palette.PANEL)
    path_header.pack(fill="x", pady=(0, 5))
    tk.Label(
        path_header, text="ZAXIRA OMBORI MANZILI",
        bg=Palette.PANEL, fg=Palette.MUTED,
        font=("Segoe UI Semibold", 8),
    ).pack(side="left")
    tk.Label(
        path_header, text="LOCAL BACKUP STORE",
        bg=Palette.PANEL, fg=Palette.ACCENT,
        font=("Segoe UI Semibold", 8),
    ).pack(side="right")
    app.backup_path_label = tk.Label(
        path_panel, text="Zaxira ombori: —", bg=Palette.CARD, fg=Palette.TEXT,
        font=("Consolas", 9), anchor="w", justify="left",
        padx=10, pady=8, wraplength=900,
    )
    app.backup_path_label.pack(fill="x")
    path_panel.bind(
        "<Configure>",
        lambda e: app.backup_path_label.configure(wraplength=max(240, e.width - 32)),
    )

    refresh_row = tk.Frame(content, bg=Palette.BG)
    refresh_row.pack(fill="x", pady=(0, 8))
    ttk.Button(
        refresh_row, text="Zaxira ro‘yxatini yangilash (F5)",
        command=app._refresh_backup_page,
    ).pack(side="right")

    tbl_outer, tbl_inner = create_card_panel(content, padding_x=12, padding_y=12)
    tbl_outer.pack(fill="both", expand=True)
    table_header = tk.Frame(tbl_inner, bg=Palette.PANEL)
    table_header.pack(fill="x", pady=(0, 8))
    tk.Label(
        table_header, text="ZAXIRA NUSXALARI RO‘YXATI",
        bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(side="left")
    tk.Label(
        table_header, text=".BIN  /  SHA-256",
        bg=Palette.PANEL, fg=Palette.MUTED,
        font=("Segoe UI", 8),
    ).pack(side="right")

    wrap = tk.Frame(tbl_inner, bg=Palette.PANEL)
    wrap.pack(fill="both", expand=True)
    cols = ("digest", "file", "size", "mtime", "status")
    app.backup_table = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="browse", height=9)
    for col, title, width in (
        ("digest", "SHA-256 NUSXA", 215),
        ("file", "BOG‘LANGAN ETALON FAYLI", 330),
        ("size", "HAJM", 90),
        ("mtime", "SAQLANGAN VAQT", 145),
        ("status", "HOLAT", 150),
    ):
        app.backup_table.heading(col, text=title)
        app.backup_table.column(col, width=width, minwidth=75, anchor="w", stretch=(col == "file"))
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
