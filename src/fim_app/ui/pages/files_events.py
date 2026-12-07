"""3-ekran (Fayllar va papkalar) va 4-ekran (Hodisalar jurnali) sahifalari."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from fim_app.ui.theme import Palette, create_card_panel, create_metric_card, create_page_header


def build_files_page(app, parent: tk.Frame) -> None:
    create_page_header(
        parent,
        "03 / ETALON VA FAYL TIZIMI",
        "Fayllar va papkalar",
        "Etalon bazasiga kiritilgan barcha fayllar, ularning SHA-256 xeshlari, diskdagi haqiqiy holat bilan solishtirish va zaxiradan tiklash oynasi.",
        badge_text="ETALON VA DISK NAZORATI",
    )

    cards = tk.Frame(parent, bg=Palette.BG)
    cards.pack(fill="x", pady=(0, 14))
    for col in range(4):
        cards.grid_columnconfigure(col, weight=1, uniform="file_metric")
    app.files_card_total = create_metric_card(cards, "ETALON FAYLLARI", "0", "Bazadagi yozuvlar", Palette.ACCENT, 0)
    app.files_card_size = create_metric_card(cards, "UMUMIY HAJM", "0 B", "Etalon fayllari hajmi", Palette.BLUE, 1)
    app.files_card_changed = create_metric_card(cards, "DISK BILAN FARQ", "Tekshirilmagan", "Solishtirish natijasi", Palette.YELLOW, 2)
    app.files_card_root = create_metric_card(cards, "ETALON JILDI", "Belgilanmagan", "Asosiy katalog", Palette.PURPLE, 3, font_size=11)

    bar_outer, bar = create_card_panel(parent, padding_x=16, padding_y=12)
    bar_outer.pack(fill="x", pady=(0, 12))

    top_row = tk.Frame(bar, bg=Palette.PANEL)
    top_row.pack(fill="x", pady=(0, 10))
    tk.Label(top_row, text="FAYL YOKI XESH IZLASH:", bg=Palette.PANEL, fg=Palette.MUTED, font=("Segoe UI Semibold", 8)).pack(side="left", padx=(0, 8))
    app.files_search = tk.StringVar(value="")
    search = ttk.Entry(top_row, textvariable=app.files_search)
    search.pack(side="left", fill="x", expand=True)
    search.bind("<KeyRelease>", lambda _e: app._refresh_files_page())
    ttk.Button(top_row, text="Jildni tanlash  ↗", command=app._choose_folder).pack(side="left", padx=(8, 0))
    ttk.Button(top_row, text="Etalon yaratish (F2)", style="Accent.TButton", command=app._scan_baseline).pack(side="left", padx=(8, 0))

    action_row = tk.Frame(bar, bg=Palette.PANEL)
    action_row.pack(fill="x")
    ttk.Button(action_row, text="Disk bilan solishtirish", style="Primary.TButton", command=app._compare_files_with_disk).pack(side="left", padx=(0, 8))
    ttk.Button(action_row, text="Tanlangan faylni tekshirish", command=app._verify_selected_baseline_file).pack(side="left", padx=(0, 8))
    ttk.Button(action_row, text="Tanlangan faylni zaxiradan tiklash", command=app._restore_selected_baseline_file).pack(side="left", padx=(0, 8))
    ttk.Button(action_row, text="Yangilash", command=app._refresh_files_page).pack(side="right")

    tbl_outer, tbl_inner = create_card_panel(parent, padding_x=12, padding_y=12)
    tbl_outer.pack(fill="both", expand=True)

    wrap = tk.Frame(tbl_inner, bg=Palette.PANEL)
    wrap.pack(fill="both", expand=True)
    cols = ("name", "path", "size", "sha256", "updated", "status")
    app.files_table = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="browse")
    for col, title, width in (
        ("name", "FAYL NOMI", 170),
        ("path", "TO‘LIQ MANZIL", 410),
        ("size", "HAJM", 95),
        ("sha256", "ETALON SHA-256", 240),
        ("updated", "YANGILANGAN", 145),
        ("status", "HOLAT", 140),
    ):
        app.files_table.heading(col, text=title)
        app.files_table.column(col, width=width, minwidth=80, anchor="w", stretch=(col == "path"))
    y_scr = ttk.Scrollbar(wrap, orient="vertical", command=app.files_table.yview)
    x_scr = ttk.Scrollbar(wrap, orient="horizontal", command=app.files_table.xview)
    app.files_table.configure(yscrollcommand=y_scr.set, xscrollcommand=x_scr.set)
    app.files_table.grid(row=0, column=0, sticky="nsew")
    y_scr.grid(row=0, column=1, sticky="ns")
    x_scr.grid(row=1, column=0, sticky="ew")
    wrap.grid_rowconfigure(0, weight=1)
    wrap.grid_columnconfigure(0, weight=1)
    app.files_table.tag_configure("ok", foreground=Palette.ACCENT)
    app.files_table.tag_configure("changed", foreground="#ff7188", background="#281b2a")
    app.files_table.tag_configure("missing", foreground=Palette.YELLOW)
    app.files_table.tag_configure("unknown", foreground=Palette.MUTED)
    app.files_table.bind("<Double-1>", lambda _e: app._verify_selected_baseline_file())


def build_events_page(app, parent: tk.Frame) -> None:
    create_page_header(
        parent,
        "04 / AUDIT VA DALILLAR",
        "Hodisalar jurnali",
        "SQLite bazasida HMAC zanjiri bilan himoyalangan barcha fayl va xavfsizlik hodisalari, qidiruv, xavf filtrlari va zaxiradan tiklash.",
        badge_text="HMAC-SHA256 ZANJIR",
    )

    section_outer, section = create_card_panel(parent, padding_x=14, padding_y=12)
    section_outer.pack(fill="both", expand=True, pady=(0, 10))

    log_header = tk.Frame(section, bg=Palette.PANEL)
    log_header.pack(fill="x", pady=(0, 10))
    title_group = tk.Frame(log_header, bg=Palette.PANEL)
    title_group.pack(side="left")
    tk.Label(
        title_group, text="XAVFSIZLIK HODISALARI JADVALI", bg=Palette.PANEL, fg=Palette.TEXT,
        font=("Segoe UI Semibold", 11),
    ).pack(anchor="w")
    tk.Label(
        title_group, text="Qator ustiga ikki marta bosing — batafsil dalillar; o‘ng tugma — tezkor amallar",
        bg=Palette.PANEL, fg=Palette.MUTED, font=("Segoe UI", 8),
    ).pack(anchor="w", pady=(2, 0))

    tools = tk.Frame(log_header, bg=Palette.PANEL)
    tools.pack(side="right")
    app.event_search = tk.StringVar(value="")
    app.risk_filter = tk.StringVar(value="Barcha darajalar")
    search = ttk.Entry(tools, textvariable=app.event_search, width=24)
    app.search_entry = search
    search.pack(side="left", padx=(0, 8))
    search.insert(0, "Hodisani izlash...")
    search.bind("<FocusIn>", lambda _e: search.delete(0, "end") if search.get() == "Hodisani izlash..." else None)
    search.bind("<KeyRelease>", lambda _e: app._refresh_events())
    risk_select = ttk.Combobox(
        tools, textvariable=app.risk_filter, state="readonly", width=15,
        values=("Barcha darajalar", "JIDDIY", "YUQORI", "O‘RTA", "PAST", "ANIQLANMAGAN"),
    )
    risk_select.pack(side="left", padx=(0, 7))
    risk_select.bind("<<ComboboxSelected>>", lambda _e: app._refresh_events())
    ttk.Button(tools, text="Qayta yuklash (F5)", command=app._refresh_events).pack(side="left", padx=(0, 6))
    ttk.Button(tools, text="Tozalash (Esc)", command=app._clear_event_filters).pack(side="left", padx=(0, 6))
    ttk.Button(tools, text="Tanlangan faylni tiklash", command=app._restore_selected_event).pack(side="left", padx=(0, 6))
    ttk.Button(tools, text="CSV saqlash (Ctrl+E)", style="Primary.TButton", command=app._export).pack(side="left")

    table_wrap = tk.Frame(section, bg=Palette.PANEL)
    table_wrap.pack(fill="both", expand=True)
    columns = ("event_id", "time", "type", "risk", "path", "hash")
    app.table = ttk.Treeview(table_wrap, columns=columns, show="headings", selectmode="browse")
    headings = [
        ("event_id", "RAQAM", 0),
        ("time", "SANA VA VAQT", 150),
        ("type", "HODISA TURI", 170),
        ("risk", "XAVF DARAJASI", 115),
        ("path", "FAYL MANZILI", 450),
        ("hash", "SHA-256", 240),
    ]
    for column, title, width in headings:
        app.table.heading(column, text=title)
        app.table.column(
            column,
            width=width,
            minwidth=0 if column == "event_id" else (85 if column != "path" else 180),
            anchor="w",
            stretch=(column == "path"),
        )
    y_scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=app.table.yview)
    x_scroll = ttk.Scrollbar(table_wrap, orient="horizontal", command=app.table.xview)
    app.table.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
    app.table.grid(row=0, column=0, sticky="nsew")
    y_scroll.grid(row=0, column=1, sticky="ns")
    x_scroll.grid(row=1, column=0, sticky="ew")
    table_wrap.grid_rowconfigure(0, weight=1)
    table_wrap.grid_columnconfigure(0, weight=1)
    app.table.tag_configure("critical", foreground="#ff7188", background="#281b2a")
    app.table.tag_configure("high", foreground="#ff9b72")
    app.table.tag_configure("medium", foreground=Palette.YELLOW)
    app.table.tag_configure("low", foreground=Palette.ACCENT)
    app.table.tag_configure("unknown", foreground=Palette.MUTED)
    app.table.bind("<Double-1>", app._show_selected_event)
    app.table.bind("<Button-3>", app._show_event_context_menu)
    app.table.bind("<<TreeviewSelect>>", app._update_event_inspector)

    insp_outer, insp = create_card_panel(parent, padding_x=14, padding_y=10)
    insp_outer.pack(fill="x")
    insp_top = tk.Frame(insp, bg=Palette.PANEL)
    insp_top.pack(fill="x")
    app.event_inspector_title = tk.Label(
        insp_top, text="Hodisani tanlang — oldingi/yangi SHA-256 va HMAC holati shu yerda ko‘rinadi",
        bg=Palette.PANEL, fg=Palette.TEXT, font=("Segoe UI Semibold", 9),
    )
    app.event_inspector_title.pack(side="left")
    ttk.Button(insp_top, text="Batafsil oyna", command=app._show_selected_event).pack(side="right")
    ttk.Button(insp_top, text="Xeshni nusxalash", command=app._copy_selected_hash).pack(side="right", padx=(0, 6))
    ttk.Button(insp_top, text="Manzilni nusxalash", command=app._copy_selected_path).pack(side="right", padx=(0, 6))

    app.event_inspector_body = tk.Label(
        insp, text="—", bg=Palette.PANEL, fg=Palette.MUTED,
        font=("Consolas", 9), justify="left", anchor="w", wraplength=980,
    )
    app.event_inspector_body.pack(fill="x", pady=(6, 0))
