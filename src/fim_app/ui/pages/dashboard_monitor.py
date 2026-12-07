"""1-ekran (Boshqaruv paneli) va 2-ekran (Real vaqt monitoringi) sahifalari."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from fim_app.ui.theme import Palette, create_card_panel, create_metric_card, create_page_header


def build_dashboard_page(app, parent: tk.Frame) -> None:
    create_page_header(
        parent,
        "01 / UMUMIY NAZORAT",
        "Boshqaruv paneli",
        "Kuzatilayotgan jildni tanlash, etalon yaratish, real vaqt va fon kuzatuvini boshqarish hamda tizim yaxlitligini tezkor ko‘rish oynasi.",
        badge_text="ASOSIY NAZORAT",
    )

    cards = tk.Frame(parent, bg=Palette.BG)
    cards.pack(fill="x", pady=(0, 14))
    for col in range(4):
        cards.grid_columnconfigure(col, weight=1, uniform="dash_metric")
    app.metric_files = create_metric_card(cards, "ETALON FAYLLAR", "0", "ETALON BAZASI", Palette.ACCENT, 0)
    app.metric_events = create_metric_card(cards, "JAMI HODISALAR", "0", "NAZORAT JURNALI", Palette.BLUE, 1)
    app.metric_integrity = create_metric_card(cards, "BAZA YAXLITLIGI", "Tekshirilmagan", "HMAC-SHA256", Palette.YELLOW, 2)
    app.metric_state = create_metric_card(cards, "KUZATUV HOLATI", "O‘chiq", "HAQIQIY VAQT", Palette.PURPLE, 3)

    ctrl_outer, ctrl = create_card_panel(parent, padding_x=16, padding_y=14)
    ctrl_outer.pack(fill="x", pady=(0, 14))

    ctrl_head = tk.Frame(ctrl, bg=Palette.PANEL)
    ctrl_head.pack(fill="x", pady=(0, 10))
    tk.Label(
        ctrl_head, text="KUZATUVNI BOSHQARISH", bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(side="left")
    tk.Label(
        ctrl_head, text="1. JILD TANLANG  ·  2. ETALON YARATING  ·  3. KUZATUVNI BOSHLANG",
        bg=Palette.PANEL, fg=Palette.MUTED, font=("Segoe UI", 8),
    ).pack(side="right")

    path_row = tk.Frame(ctrl, bg=Palette.PANEL)
    path_row.pack(fill="x", pady=(0, 10))
    tk.Label(
        path_row, text="JILD MANZILI", bg=Palette.PANEL, fg=Palette.MUTED,
        font=("Segoe UI Semibold", 8),
    ).pack(side="left", padx=(0, 10))
    ttk.Entry(path_row, textvariable=app.folder).pack(side="left", fill="x", expand=True)
    ttk.Button(path_row, text="Jildni tanlash  ↗", command=app._choose_folder).pack(side="left", padx=(8, 0))

    actions = tk.Frame(ctrl, bg=Palette.PANEL)
    actions.pack(fill="x", pady=(0, 10))
    ttk.Button(
        actions, text="①  Etalon yaratish", style="Accent.TButton",
        command=app._scan_baseline,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        actions, text="▶  Kuzatuvni boshlash", style="Primary.TButton",
        command=app._start_monitor,
    ).pack(side="left", padx=(0, 8))
    ttk.Button(
        actions, text="■  Kuzatuvni to‘xtatish", style="Danger.TButton",
        command=app._stop_monitor,
    ).pack(side="left")

    ttk.Separator(ctrl, orient="horizontal").pack(fill="x", pady=(2, 10))

    bg_row = tk.Frame(ctrl, bg=Palette.PANEL)
    bg_row.pack(fill="x", pady=(0, 10))
    ttk.Button(bg_row, text="Fon kuzatuvini boshlash", command=app._start_background).pack(side="left", padx=(0, 6))
    ttk.Button(bg_row, text="Fon kuzatuvini to‘xtatish", style="Danger.TButton", command=app._stop_background).pack(side="left", padx=(0, 6))
    ttk.Button(bg_row, text="Windows bilan avtomatik boshlash +", command=app._install_autostart).pack(side="left", padx=(0, 6))
    ttk.Button(bg_row, text="Avtomatik boshlashni o‘chirish", command=app._remove_autostart).pack(side="left")
    ttk.Button(bg_row, text="Fon qaydlarini ochish ↗", command=app._open_worker_log).pack(side="right")

    backup_row = tk.Frame(ctrl, bg=Palette.PANEL)
    backup_row.pack(fill="x")
    ttk.Button(backup_row, text="Himoyalangan baza nusxasini saqlash", command=app._export_secure_backup).pack(side="left")
    tk.Label(
        backup_row, text="SQLite + DPAPI kalit + jurnal himoya belgisi",
        bg=Palette.PANEL, fg=Palette.MUTED, font=("Segoe UI", 8),
    ).pack(side="left", padx=(10, 0))
    ttk.Button(backup_row, text="Yaxlitlikni tekshirish", command=app._verify_integrity).pack(side="right")
    ttk.Button(backup_row, text="Zaxira arxivini tekshirish", command=app._verify_secure_backup).pack(side="right", padx=(0, 8))

    lower = tk.Frame(parent, bg=Palette.BG)
    lower.pack(fill="both", expand=True)
    lower.grid_columnconfigure(0, weight=3)
    lower.grid_columnconfigure(1, weight=2)
    lower.grid_rowconfigure(0, weight=1)

    recent_outer, recent_inner = create_card_panel(lower, padding_x=14, padding_y=12)
    recent_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

    recent_head = tk.Frame(recent_inner, bg=Palette.PANEL)
    recent_head.pack(fill="x", pady=(0, 8))
    tk.Label(
        recent_head, text="SO‘NGGI XAVFSIZLIK HODISALARI", bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(side="left")
    ttk.Button(
        recent_head, text="To‘liq jurnalni ochish →",
        command=lambda: app.show_screen("events"),
    ).pack(side="right")

    table_wrap = tk.Frame(recent_inner, bg=Palette.PANEL)
    table_wrap.pack(fill="both", expand=True)
    cols = ("time", "type", "risk", "path")
    app.dashboard_events_table = ttk.Treeview(table_wrap, columns=cols, show="headings", selectmode="browse", height=7)
    for col, title, width in (
        ("time", "SANA VA VAQT", 145),
        ("type", "HODISA TURI", 155),
        ("risk", "XAVF", 95),
        ("path", "FAYL MANZILI", 290),
    ):
        app.dashboard_events_table.heading(col, text=title)
        app.dashboard_events_table.column(col, width=width, minwidth=80, anchor="w", stretch=(col == "path"))
    y_scr = ttk.Scrollbar(table_wrap, orient="vertical", command=app.dashboard_events_table.yview)
    app.dashboard_events_table.configure(yscrollcommand=y_scr.set)
    app.dashboard_events_table.grid(row=0, column=0, sticky="nsew")
    y_scr.grid(row=0, column=1, sticky="ns")
    table_wrap.grid_rowconfigure(0, weight=1)
    table_wrap.grid_columnconfigure(0, weight=1)
    app.dashboard_events_table.tag_configure("critical", foreground="#ff7188", background="#281b2a")
    app.dashboard_events_table.tag_configure("high", foreground="#ff9b72")
    app.dashboard_events_table.tag_configure("medium", foreground=Palette.YELLOW)
    app.dashboard_events_table.tag_configure("low", foreground=Palette.ACCENT)
    app.dashboard_events_table.tag_configure("unknown", foreground=Palette.MUTED)
    app.dashboard_events_table.bind("<Double-1>", lambda _e: app.show_screen("events"))

    summary_outer, summary_inner = create_card_panel(lower, padding_x=14, padding_y=12)
    summary_outer.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
    tk.Label(
        summary_inner, text="HIMOYA QATLAMLARI HOLATI", bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(anchor="w", pady=(0, 8))

    app.dashboard_layer_labels = {}
    for key, label_text in (
        ("baseline_hmac", "Etalon HMAC-SHA256"),
        ("event_chain", "Jurnal HMAC zanjiri va Guard"),
        ("key_status", "Kriptografik kalit himoyasi"),
        ("baseline_root", "Bog‘langan etalon jildi"),
        ("backup_count", "SHA-256 zaxira nusxalari"),
    ):
        row = tk.Frame(summary_inner, bg=Palette.CARD, highlightbackground=Palette.BORDER, highlightthickness=1)
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label_text, bg=Palette.CARD, fg=Palette.MUTED, font=("Segoe UI", 9)).pack(
            side="left", padx=10, pady=8
        )
        val_lbl = tk.Label(row, text="Tekshirilmoqda…", bg=Palette.CARD, fg=Palette.TEXT, font=("Segoe UI Semibold", 9))
        val_lbl.pack(side="right", padx=10, pady=8)
        app.dashboard_layer_labels[key] = val_lbl

    nav_btns = tk.Frame(summary_inner, bg=Palette.PANEL)
    nav_btns.pack(fill="x", pady=(10, 0))
    ttk.Button(nav_btns, text="Xavfsizlik markazi →", command=lambda: app.show_screen("security")).pack(side="left")
    ttk.Button(nav_btns, text="Zaxira nusxalari →", command=lambda: app.show_screen("backup")).pack(side="right")


def build_monitor_page(app, parent: tk.Frame) -> None:
    create_page_header(
        parent,
        "02 / JONLI KUZATUV",
        "Real vaqt monitoringi",
        "Watchdog asosidagi oyna kuzatuvi va mustaqil fon jarayoni holati, jonli hodisalar oqimi hamda texnik qaydlarni kuzatish sahifasi.",
        badge_text="WATCHDOG · HAQIQIY VAQT",
    )

    cards = tk.Frame(parent, bg=Palette.BG)
    cards.pack(fill="x", pady=(0, 14))
    for col in range(3):
        cards.grid_columnconfigure(col, weight=1, uniform="mon_metric")
    app.mon_card_local = create_metric_card(cards, "OYNA KUZATUVI", "O‘chiq", "FileMonitor (Watchdog)", Palette.ACCENT, 0, total_columns=3)
    app.mon_card_bg = create_metric_card(cards, "FON KUZATUVI", "Tekshirilmoqda", "Mustaqil Windows jarayoni", Palette.BLUE, 1, total_columns=3)
    app.mon_card_debounce = create_metric_card(cards, "DEBOUNCE / NAVBAT", "0.5 s", "Maks. 256 hodisa taymeri", Palette.PURPLE, 2, total_columns=3)

    ctrl_outer, ctrl = create_card_panel(parent, padding_x=16, padding_y=12)
    ctrl_outer.pack(fill="x", pady=(0, 14))

    folder_row = tk.Frame(ctrl, bg=Palette.PANEL)
    folder_row.pack(fill="x", pady=(0, 10))
    tk.Label(folder_row, text="KUZATILADIGAN JILD", bg=Palette.PANEL, fg=Palette.MUTED, font=("Segoe UI Semibold", 8)).pack(side="left", padx=(0, 10))
    ttk.Entry(folder_row, textvariable=app.folder).pack(side="left", fill="x", expand=True)
    ttk.Button(folder_row, text="Jildni tanlash  ↗", command=app._choose_folder).pack(side="left", padx=(8, 0))

    btn_row = tk.Frame(ctrl, bg=Palette.PANEL)
    btn_row.pack(fill="x")
    ttk.Button(btn_row, text="▶  Oyna kuzatuvini boshlash (F6)", style="Accent.TButton", command=app._start_monitor).pack(side="left", padx=(0, 8))
    ttk.Button(btn_row, text="■  To‘xtatish (Shift+F6)", style="Danger.TButton", command=app._stop_monitor).pack(side="left", padx=(0, 8))
    ttk.Button(btn_row, text="Fon kuzatuvini boshlash (F7)", command=app._start_background).pack(side="left", padx=(0, 8))
    ttk.Button(btn_row, text="Fon kuzatuvini to‘xtatish", style="Danger.TButton", command=app._stop_background).pack(side="left")
    ttk.Button(btn_row, text="Yangilash (F5)", command=app._refresh_monitor_page).pack(side="right")

    body = tk.Frame(parent, bg=Palette.BG)
    body.pack(fill="both", expand=True)
    body.grid_rowconfigure(0, weight=3)
    body.grid_rowconfigure(1, weight=2)
    body.grid_columnconfigure(0, weight=1)

    feed_outer, feed_inner = create_card_panel(body, padding_x=14, padding_y=12)
    feed_outer.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
    tk.Label(
        feed_inner, text="REAL VAQT VA MONITORING HODISALARI OQIMI", bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(anchor="w", pady=(0, 8))

    feed_wrap = tk.Frame(feed_inner, bg=Palette.PANEL)
    feed_wrap.pack(fill="both", expand=True)
    cols = ("time", "type", "risk", "path", "hash")
    app.monitor_table = ttk.Treeview(feed_wrap, columns=cols, show="headings", selectmode="browse")
    for col, title, width in (
        ("time", "SANA VA VAQT", 150),
        ("type", "HODISA TURI", 180),
        ("risk", "XAVF DARAJASI", 105),
        ("path", "FAYL MANZILI", 360),
        ("hash", "YANGI SHA-256", 220),
    ):
        app.monitor_table.heading(col, text=title)
        app.monitor_table.column(col, width=width, minwidth=80, anchor="w", stretch=(col == "path"))
    y_scr = ttk.Scrollbar(feed_wrap, orient="vertical", command=app.monitor_table.yview)
    x_scr = ttk.Scrollbar(feed_wrap, orient="horizontal", command=app.monitor_table.xview)
    app.monitor_table.configure(yscrollcommand=y_scr.set, xscrollcommand=x_scr.set)
    app.monitor_table.grid(row=0, column=0, sticky="nsew")
    y_scr.grid(row=0, column=1, sticky="ns")
    x_scr.grid(row=1, column=0, sticky="ew")
    feed_wrap.grid_rowconfigure(0, weight=1)
    feed_wrap.grid_columnconfigure(0, weight=1)
    app.monitor_table.tag_configure("critical", foreground="#ff7188", background="#281b2a")
    app.monitor_table.tag_configure("high", foreground="#ff9b72")
    app.monitor_table.tag_configure("medium", foreground=Palette.YELLOW)
    app.monitor_table.tag_configure("low", foreground=Palette.ACCENT)
    app.monitor_table.tag_configure("unknown", foreground=Palette.MUTED)

    log_outer, log_inner = create_card_panel(body, padding_x=14, padding_y=12)
    log_outer.grid(row=1, column=0, sticky="nsew")
    log_head = tk.Frame(log_inner, bg=Palette.PANEL)
    log_head.pack(fill="x", pady=(0, 6))
    tk.Label(
        log_head, text="FON KUZATUVI TEXNIK QAYDLARI (worker.log)", bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 10),
    ).pack(side="left")
    ttk.Button(log_head, text="Faylni ochish ↗", command=app._open_worker_log).pack(side="right")
    ttk.Button(log_head, text="Qaydlarni o‘qish", command=app._refresh_worker_log_preview).pack(side="right", padx=(0, 8))

    log_wrap = tk.Frame(log_inner, bg=Palette.PANEL)
    log_wrap.pack(fill="both", expand=True)
    app.worker_log_text = tk.Text(
        log_wrap, height=6, wrap="none", bg=Palette.CARD, fg=Palette.MUTED,
        relief="flat", font=("Consolas", 9), padx=10, pady=8,
    )
    log_scroll = ttk.Scrollbar(log_wrap, orient="vertical", command=app.worker_log_text.yview)
    app.worker_log_text.configure(yscrollcommand=log_scroll.set, state="disabled")
    app.worker_log_text.pack(side="left", fill="both", expand=True)
    log_scroll.pack(side="right", fill="y")
