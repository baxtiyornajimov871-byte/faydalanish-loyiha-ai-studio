"""Integrex (FIM) 9 ta ekran tuzilmasi va UI modul bog‘lanishlari testlari."""
from __future__ import annotations

import ast
import re
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

EXPECTED_SCREENS = [
    ("dashboard", "Boshqaruv paneli"),
    ("monitor", "Real vaqt monitoringi"),
    ("files", "Fayllar va papkalar"),
    ("events", "Hodisalar jurnali"),
    ("security", "Xavfsizlik markazi"),
    ("backup", "Zaxira nusxalari"),
    ("reports", "Hisobotlar"),
    ("settings", "Sozlamalar"),
    ("about", "Dastur haqida"),
]


class UIStructureTests(unittest.TestCase):
    def test_ui_modules_compile_cleanly_and_expose_expected_symbols(self) -> None:
        ui_dir = SRC_DIR / "fim_app" / "ui"
        files = [
            ui_dir / "theme.py",
            ui_dir / "pages" / "__init__.py",
            ui_dir / "pages" / "dashboard_monitor.py",
            ui_dir / "pages" / "files_events.py",
            ui_dir / "pages" / "security_backup.py",
            ui_dir / "pages" / "reports_settings_about.py",
            ui_dir / "app.py",
        ]
        defined_functions: set[str] = set()
        defined_classes: set[str] = set()
        app_methods: set[str] = set()

        for file_path in files:
            source = file_path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(file_path))
            for node in tree.body:
                if isinstance(node, ast.FunctionDef):
                    defined_functions.add(node.name)
                elif isinstance(node, ast.ClassDef):
                    defined_classes.add(node.name)
                    if node.name == "FIMDashboard":
                        app_methods = {
                            item.name for item in node.body if isinstance(item, ast.FunctionDef)
                        }

        for expected_builder in (
            "build_dashboard_page",
            "build_monitor_page",
            "build_files_page",
            "build_events_page",
            "build_security_page",
            "build_backup_page",
            "build_reports_page",
            "build_settings_page",
            "build_about_page",
        ):
            self.assertIn(expected_builder, defined_functions)

        self.assertIn("FIMDashboard", defined_classes)
        for required_method in (
            "show_screen",
            "_scan_baseline",
            "_start_monitor",
            "_stop_monitor",
            "_compare_files_with_disk",
            "_verify_selected_baseline_file",
            "_restore_selected_baseline_file",
            "_refresh_events",
            "_restore_selected_event",
            "_run_security_diagnostics",
            "_audit_selected_folder_security",
            "_verify_all_backup_snapshots",
            "_restore_selected_backup_snapshot",
            "_export_secure_backup",
            "_verify_secure_backup",
            "_refresh_reports_page",
            "_export",
            "_save_preferences_action",
            "_reset_preferences_action",
            "_show_help",
        ):
            self.assertIn(required_method, app_methods)

    def test_nav_items_define_all_nine_screens_in_order(self) -> None:
        pages_init = (SRC_DIR / "fim_app" / "ui" / "pages" / "__init__.py").read_text(encoding="utf-8")
        tree = ast.parse(pages_init)
        nav_value = None
        for node in tree.body:
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "NAV_ITEMS":
                nav_value = ast.literal_eval(node.value)
                break
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "NAV_ITEMS":
                        nav_value = ast.literal_eval(node.value)
                        break
        self.assertIsNotNone(nav_value)
        pairs = [(item[0], item[3]) for item in nav_value]
        self.assertEqual(pairs, EXPECTED_SCREENS)

    def test_ui_files_have_no_turkish_diacritics_in_strings(self) -> None:
        pages_dir = SRC_DIR / "fim_app" / "ui" / "pages"
        for file_path in sorted(pages_dir.glob("*.py")):
            text = file_path.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(r"[şçöŞÇÖ]", text),
                f"Kutilmagan imlo belgisi topildi: {file_path}",
            )

    def test_dashboard_smoke_navigation_across_all_nine_screens(self) -> None:
        try:
            import tkinter as tk
            from fim_app.storage.database import Database
            from fim_app.security.baseline import BaselineIntegrity
            from fim_app.ui.app import FIMDashboard
        except ImportError as exc:
            pytest.skip(f"Tkinter yoki watchdog ushbu muhitda mavjud emas: {exc}")

        with tempfile.TemporaryDirectory() as tmp:
            root_dir = Path(tmp)
            db = Database(
                root_dir / "fim.db",
                integrity=BaselineIntegrity(key_path=root_dir / "hmac.key"),
            )
            db.initialize()
            try:
                app = FIMDashboard(db)
            except tk.TclError as exc:
                pytest.skip(f"Grafik displey mavjud emas: {exc}")

            try:
                self.assertEqual(len(app.screens), 9)
                for key, _title in EXPECTED_SCREENS:
                    app.show_screen(key)
                    app.root.update_idletasks()
                    self.assertEqual(app._current_screen, key)
            finally:
                app._stop_monitor()
                app.root.destroy()


if __name__ == "__main__":
    unittest.main()
