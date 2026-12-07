"""Alohida fayl, bir nechta fayl va jild bo‘yicha etalon, monitoring hamda tiklash testlari."""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from contextlib import nullcontext
from pathlib import Path

import pytest

from fim_app import background
from fim_app.core import scanner
from fim_app.core.backups import BackupStore
from fim_app.core.monitor import FileMonitor
from fim_app.security.baseline import BaselineIntegrity
from fim_app.security.scheduler import install_logon_task
from fim_app.security.windows import check_targets_access
from fim_app.storage.database import Database


def _file_record(path: Path) -> dict[str, object]:
    stat = path.stat()
    return {
        "path": str(path.resolve()),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "size": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
    }


def _make_db(tmp_path: Path) -> Database:
    db = Database(tmp_path / "fim.db", BaselineIntegrity(tmp_path / "hmac.key"))
    db.initialize()
    return db


def test_single_and_multi_file_baseline_scope_and_tamper_detection(tmp_path: Path) -> None:
    db_path = tmp_path / "fim.db"
    db = _make_db(tmp_path)

    dir_a = tmp_path / "dir_a"
    dir_b = tmp_path / "dir_b"
    dir_a.mkdir()
    dir_b.mkdir()
    single = dir_a / "single.txt"
    single.write_text("alpha", encoding="utf-8")
    second = dir_b / "second.txt"
    second.write_text("beta", encoding="utf-8")

    # 1. Bitta fayl uchun etalon
    hashes_one, errs_one = scanner.scan_files_detailed([single])
    assert not errs_one
    assert list(hashes_one.keys()) == [str(single.resolve())]

    db.replace_baseline([_file_record(single)], targets=[single])
    assert db.verify_baseline_integrity()
    assert db.verify_baseline_targets([single])
    assert not db.verify_baseline_targets([single, second])
    assert not db.verify_baseline_root(dir_a)
    scope_type, scope_val = db.get_baseline_scope()
    assert scope_type == "files"
    assert scope_val == [str(single.resolve())]

    # 2. Bir nechta fayl (turli papkalardan) uchun etalon
    hashes_many, errs_many = scanner.scan_files_detailed([single, second])
    assert not errs_many
    assert len(hashes_many) == 2

    db.replace_baseline([_file_record(single), _file_record(second)], targets=[single, second])
    assert db.verify_baseline_integrity()
    assert db.verify_baseline_targets([second, single])
    scope_type2, scope_val2 = db.get_baseline_scope()
    assert scope_type2 == "files"
    assert sorted(scope_val2) == sorted([str(single.resolve()), str(second.resolve())])

    # Etalondan tashqari faylni qo‘shish taqiqlanadi
    outsider = dir_b / "outsider.txt"
    outsider.write_text("outside", encoding="utf-8")
    with pytest.raises(ValueError, match="tanlangan fayllar"):
        db.set_baseline(str(outsider), "a" * 64)

    # baseline_targets buzilsa imzo rad etadi
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "UPDATE security_metadata SET value=? WHERE key='baseline_targets'",
            (json.dumps([str(outsider.resolve())]),),
        )
    assert not db.verify_baseline_integrity()
    with pytest.raises(PermissionError):
        db.get_baseline_scope()

    # 3. Yangi bazada jild rejimiga o‘tish targets kalitini tozalashi kerak
    db2 = Database(tmp_path / "fim2.db", BaselineIntegrity(tmp_path / "hmac2.key"))
    db2.initialize()
    db2.replace_baseline([_file_record(single)], targets=[single])
    db2.replace_baseline([_file_record(single)], root=dir_a)
    assert db2.verify_baseline_root(dir_a)
    assert not db2.verify_baseline_targets([single])
    assert db2.get_baseline_scope()[0] == "folder"


def test_verify_integrity_reports_all_five_statuses_and_records_events(
    tmp_path: Path, monkeypatch
) -> None:
    db = _make_db(tmp_path)
    watched = tmp_path / "watched"
    watched.mkdir()

    intact_file = watched / "intact.txt"
    modified_file = watched / "modified.txt"
    deleted_file = watched / "deleted.txt"
    unreadable_file = watched / "unreadable.txt"
    for f, text in (
        (intact_file, "same"),
        (modified_file, "before"),
        (deleted_file, "gone"),
        (unreadable_file, "locked"),
    ):
        f.write_text(text, encoding="utf-8")

    records = [_file_record(f) for f in (intact_file, modified_file, deleted_file, unreadable_file)]
    db.replace_baseline(records, root=watched)

    # Diskdagi o‘zgarishlar: 1 o‘zgargan, 1 o‘chirilgan, 1 yangi, 1 o‘qib bo‘lmadi
    modified_file.write_text("after", encoding="utf-8")
    deleted_file.unlink()
    new_file = watched / "created.txt"
    new_file.write_text("brand-new", encoding="utf-8")

    real_calc = scanner.calculate_sha256

    def fake_calc(path, *args, **kwargs):
        if Path(path).name == "unreadable.txt":
            raise PermissionError("Test: faylni o‘qishga ruxsat yo‘q")
        return real_calc(path, *args, **kwargs)

    monkeypatch.setattr(scanner, "calculate_sha256", fake_calc)

    findings = scanner.verify_integrity_against_baseline(db)
    by_name = {item.name: item for item in findings}

    assert by_name["intact.txt"].status == scanner.STATUS_INTACT
    assert by_name["modified.txt"].status == scanner.STATUS_MODIFIED
    assert by_name["deleted.txt"].status == scanner.STATUS_DELETED
    assert by_name["created.txt"].status == scanner.STATUS_NEW
    assert by_name["unreadable.txt"].status == scanner.STATUS_UNREADABLE

    written = scanner.record_comparison_events(db, findings, details_prefix="Test solishtirish")
    assert written == 4  # Yaxlit fayl hodisa yozmaydi
    events = db.get_events(20)
    by_event_path = {Path(e["path"]).name: e["event_type"] for e in events}
    assert by_event_path == {
        "modified.txt": "MODIFIED",
        "deleted.txt": "DELETED",
        "created.txt": "CREATED",
        "unreadable.txt": "ERROR",
    }


def test_verify_integrity_in_selected_files_mode_detects_all_file_states(
    tmp_path: Path, monkeypatch
) -> None:
    db = _make_db(tmp_path)
    dir_a = tmp_path / "a"
    dir_b = tmp_path / "b"
    dir_a.mkdir()
    dir_b.mkdir()

    ok_file = dir_a / "ok.txt"
    chg_file = dir_a / "chg.txt"
    del_file = dir_b / "del.txt"
    err_file = dir_b / "err.txt"
    sibling_ignored = dir_a / "sibling_ignored.txt"

    for f, text in ((ok_file, "ok"), (chg_file, "v1"), (del_file, "bye"), (err_file, "err"), (sibling_ignored, "ignore")):
        f.write_text(text, encoding="utf-8")

    targets = [ok_file, chg_file, del_file, err_file]
    db.replace_baseline([_file_record(f) for f in targets], targets=targets)

    chg_file.write_text("v2", encoding="utf-8")
    del_file.unlink()
    sibling_new = dir_a / "new_sibling_outside_targets.txt"
    sibling_new.write_text("should not be tracked", encoding="utf-8")

    real_lstat = Path.lstat

    def fake_lstat(self: Path):
        if self.name == "err.txt":
            raise PermissionError("Test: lstat access denied")
        return real_lstat(self)

    monkeypatch.setattr(Path, "lstat", fake_lstat)

    findings = scanner.verify_integrity_against_baseline(db)
    by_name = {item.name: item for item in findings}
    assert set(by_name.keys()) == {"ok.txt", "chg.txt", "del.txt", "err.txt"}
    assert by_name["ok.txt"].status == scanner.STATUS_INTACT
    assert by_name["chg.txt"].status == scanner.STATUS_MODIFIED
    assert by_name["del.txt"].status == scanner.STATUS_DELETED
    assert by_name["err.txt"].status == scanner.STATUS_UNREADABLE


def test_monitor_target_files_watches_only_selected_files_and_reconciles(
    tmp_path: Path, monkeypatch
) -> None:
    db = _make_db(tmp_path)
    folder_a = tmp_path / "folder_a"
    folder_b = tmp_path / "folder_b"
    folder_a.mkdir()
    folder_b.mkdir()

    target1 = folder_a / "doc1.txt"
    target2 = folder_b / "doc2.txt"
    sibling = folder_a / "unrelated.txt"
    target1.write_text("doc1-v1", encoding="utf-8")
    target2.write_text("doc2-v1", encoding="utf-8")
    sibling.write_text("unrelated", encoding="utf-8")

    db.replace_baseline([_file_record(target1), _file_record(target2)], targets=[target1, target2])

    recorded: list[dict] = []
    monitor = FileMonitor(None, db, callback=recorded.append, target_files=[target1, target2])
    monitor.start()
    try:
        # Tanlangan fayllar qamrovda, qo‘shni fayl esa qamrovdan tashqarida
        assert monitor._path_is_within_root(target1)
        assert monitor._path_is_within_root(target2)
        assert not monitor._path_is_within_root(sibling)

        # Qo‘shni fayl hodisalari e’tiborsiz qoldiriladi
        monitor._queue("CREATED", str(sibling), delay=0.1)
        monitor._deleted(str(sibling))
        assert str(sibling) not in monitor._timers
        assert db.get_events(20) == []

        # Tanlangan fayl o‘zgarganda MODIFIED qayd etiladi
        target1.write_text("doc1-v2", encoding="utf-8")
        monitor._process("MODIFIED", str(target1))
        events = db.get_events(10)
        assert events[0]["event_type"] == "MODIFIED"
        assert Path(events[0]["path"]).resolve() == target1.resolve()

        # Tanlangan fayl ustiga tashqaridan fayl ko‘chirilsa ham MODIFIED qayd etiladi
        outside_src = tmp_path / "incoming.txt"
        outside_src.write_text("replaced-by-move", encoding="utf-8")
        target2.write_text("replaced-by-move", encoding="utf-8")
        queued: list[tuple[str, str]] = []
        monkeypatch.setattr(monitor, "_queue", lambda et, p, delay=None: queued.append((et, p)))
        monitor._moved(str(outside_src), str(target2))
        assert queued == [("CREATED", str(target2.resolve()))]

        # Tanlangan fayl o‘chirilsa DELETED qayd etiladi, lekin baseline saqlanadi
        target2.unlink()
        monitor._deleted(str(target2))
        assert any(e["event_type"] == "DELETED" and Path(e["path"]).resolve() == target2.resolve() for e in db.get_events(10))
        assert db.get_baseline(str(target2.resolve())) is not None
    finally:
        monitor.stop()

    # Boshlashdan oldingi o‘chirish va o‘zgartirishni reconciliation topishi
    target1.write_text("doc1-v3", encoding="utf-8")
    monitor2 = FileMonitor(None, db, callback=recorded.append, target_files=[target1, target2])
    monkeypatch.setattr(monitor2, "_queue", lambda et, p, delay=None: recorded.append({"queued": et, "path": p}))
    monitor2._reconcile_startup_state()
    events_after = db.get_events(20)
    assert any(e["event_type"] == "DELETED" and Path(e["path"]).resolve() == target2.resolve() for e in events_after)
    assert any(item.get("queued") == "MODIFIED" and Path(item["path"]).resolve() == target1.resolve() for item in recorded)
    monitor2.stop()


def test_backup_restore_supports_selected_files_scope_and_blocks_outside_paths(tmp_path: Path) -> None:
    store = BackupStore(tmp_path / "backups")
    folder = tmp_path / "docs"
    folder.mkdir()
    allowed_file = folder / "report.txt"
    other_file = folder / "other.txt"
    allowed_file.write_bytes(b"trusted-original-bytes")
    other_file.write_bytes(b"other-bytes")
    digest = hashlib.sha256(b"trusted-original-bytes").hexdigest()
    store.store_file(allowed_file, digest)

    # Buzilgan va o‘chirilgan tanlangan faylni tiklash
    allowed_file.write_bytes(b"tampered")
    restored = store.restore_file(allowed_file, digest, allowed_targets=[allowed_file])
    assert restored == allowed_file.resolve()
    assert allowed_file.read_bytes() == b"trusted-original-bytes"

    allowed_file.unlink()
    store.restore_file(allowed_file, digest, allowed_targets=[allowed_file])
    assert allowed_file.read_bytes() == b"trusted-original-bytes"

    # Ruxsat etilmagan faylga tiklash rad etiladi
    with pytest.raises(ValueError, match="tanlangan etalon fayllari"):
        store.restore_file(other_file, digest, allowed_targets=[allowed_file])

    # Buzilgan .bin zaxira nusxasi bilan tiklash rad etiladi
    snapshot = store._snapshot_path(digest)
    snapshot.write_bytes(b"corrupted-snapshot")
    with pytest.raises(OSError, match="SHA-256"):
        store.restore_file(allowed_file, digest, allowed_targets=[allowed_file])


def test_check_targets_access_and_background_scheduler_files_scope(tmp_path: Path, monkeypatch) -> None:
    file1 = tmp_path / "one.txt"
    file1.write_text("one", encoding="utf-8")
    sub = tmp_path / "subdir"
    sub.mkdir()

    ok, err = check_targets_access([file1])
    assert ok is True and err is None

    ok_dir, err_dir = check_targets_access([sub])
    assert ok_dir is False and err_dir

    ok_missing, err_missing = check_targets_access([tmp_path / "missing.txt"])
    assert ok_missing is False and err_missing

    # Background worker files-scope tekshiruvi
    db = _make_db(tmp_path)
    db.replace_baseline([_file_record(file1)], targets=[file1])
    monkeypatch.setattr(background, "APP_DATA_DIR", tmp_path)
    monkeypatch.setattr(background, "DATABASE_PATH", db.database_path)
    monkeypatch.setattr(background, "_worker_control_lock", lambda: nullcontext())
    monkeypatch.setattr(background, "_restrict_acl", lambda _p: None)
    monkeypatch.setattr(background, "_worker_mutex_is_active", lambda: False)
    monkeypatch.setattr(background.subprocess, "CREATE_NO_WINDOW", 0x08000000, raising=False)
    monkeypatch.setattr(background.subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200, raising=False)
    monkeypatch.setattr(background, "os", type("FakeOS", (), {
        "name": "nt", "path": background.os.path, "fspath": background.os.fspath,
    })())

    # Database(DATABASE_PATH) Integrity key path DB bilan bir papkada bo‘lishi uchun
    class PatchedDB(Database):
        def __init__(self, path):
            super().__init__(path, BaselineIntegrity(tmp_path / "hmac.key"))

    monkeypatch.setattr(background, "Database", PatchedDB)

    class FakeProc:
        pid = 991
        returncode = None
        def poll(self):
            return None

    started = {}
    monkeypatch.setattr(background.subprocess, "Popen", lambda cmd, **kw: started.update({"cmd": cmd}) or FakeProc())
    ok_bg, msg_bg = background.start_background_worker(background.FILES_SCOPE_SENTINEL)
    assert ok_bg is True, msg_bg
    assert background.FILES_SCOPE_SENTINEL in started["cmd"]

    # Scheduler sentinel manzilni qabul qilishi (Windows bo‘lmagan muhitda xavfsiz qaytadi)
    ok_sched, _msg_sched = install_logon_task(background.FILES_SCOPE_SENTINEL)
    if os.name != "nt":
        assert ok_sched is False


def test_ui_controller_file_selection_overwrite_guard_restore_consent_and_event_columns(
    tmp_path: Path, monkeypatch
) -> None:
    pytest.importorskip("tkinter")
    import threading
    from types import SimpleNamespace
    from fim_app.config.preferences import AppPreferences
    from fim_app.ui import app as ui_app_mod
    from fim_app.ui.app import FIMDashboard

    db = _make_db(tmp_path)
    store = BackupStore(tmp_path / "backups")

    class FakeVar:
        def __init__(self, value: str = "") -> None:
            self.value = value
        def get(self) -> str:
            return self.value
        def set(self, value: str) -> None:
            self.value = value

    class FakeWidget:
        def __init__(self) -> None:
            self.text = ""
            self.rows: list[tuple] = []
            self._counter = 0
        def config(self, **kw) -> None:
            if "text" in kw:
                self.text = str(kw["text"])
        def configure(self, **kw) -> None:
            self.config(**kw)
        def get_children(self) -> list[str]:
            return [f"r{i}" for i in range(len(self.rows))]
        def delete(self, _item) -> None:
            self.rows.clear()
        def insert(self, _parent, _idx, values=(), tags=()) -> str:
            self._counter += 1
            self.rows.append((values, tags))
            return f"r{self._counter}"
        def selection(self):
            return ()

    dash = FIMDashboard.__new__(FIMDashboard)
    dash.database = db
    dash.backup_store = store
    dash.preferences = AppPreferences()
    dash.preferences_path = tmp_path / "ui_settings.json"
    dash.folder = FakeVar("")
    dash.status = FakeVar("")
    dash._selection_mode = "folder"
    dash._selected_files = []
    dash._selection_display = ""
    dash.monitor = None
    dash._closing = False
    dash._current_screen = "files"
    dash._event_rows = {}
    dash._baseline_rows_cache = []
    dash._last_files_comparison = None
    dash._last_files_findings = None
    dash._last_files_diff_count = None
    dash._local_monitor_failure_reported = False
    dash.event_search = FakeVar("")
    dash.risk_filter = FakeVar("Barcha darajalar")
    dash.files_search = FakeVar("")
    dash.table = FakeWidget()
    dash.files_table = FakeWidget()
    dash.files_card_total = FakeWidget()
    dash.files_card_size = FakeWidget()
    dash.files_card_changed = FakeWidget()
    dash.files_card_root = FakeWidget()
    dash.metric_files = FakeWidget()
    dash.metric_events = FakeWidget()
    dash.metric_integrity = FakeWidget()
    dash.metric_state = FakeWidget()
    dash.mon_card_local = FakeWidget()
    dash.mon_card_debounce = FakeWidget()
    dash.root = SimpleNamespace(winfo_exists=lambda: True)

    done_event = threading.Event()
    dash._safe_after = lambda _ms, cb: (cb(), done_event.set())[-1]

    f1 = tmp_path / "one.txt"
    f2 = tmp_path / "two.txt"
    f1.write_text("first-v1", encoding="utf-8")
    f2.write_text("second-v1", encoding="utf-8")

    # 1. Bitta fayl tanlash va etalon yaratish
    monkeypatch.setattr(ui_app_mod.filedialog, "askopenfilename", lambda **_kw: str(f1))
    monkeypatch.setattr(ui_app_mod.messagebox, "showinfo", lambda *a, **kw: None)
    monkeypatch.setattr(ui_app_mod.messagebox, "showwarning", lambda *a, **kw: None)
    monkeypatch.setattr(ui_app_mod.messagebox, "showerror", lambda *a, **kw: (_ for _ in ()).throw(AssertionError(a)))
    dash._choose_single_file()
    assert dash._resolve_ui_target_selection() == ("files", [str(f1.resolve())])

    dash._scan_baseline()
    assert done_event.wait(3)
    assert db.count_baseline() == 1
    assert db.verify_baseline_targets([f1])

    # 2. Bir nechta fayl tanlash va eski etalonni yangilashdan oldin ogohlantirish (rad etilsa saqlanadi)
    done_event.clear()
    monkeypatch.setattr(ui_app_mod.filedialog, "askopenfilenames", lambda **_kw: (str(f1), str(f2)))
    dash._choose_multiple_files()
    assert dash._resolve_ui_target_selection() == ("files", sorted([str(f1.resolve()), str(f2.resolve())]))

    prompts: list[tuple[str, str]] = []
    monkeypatch.setattr(ui_app_mod.messagebox, "askyesno", lambda title, msg, **_kw: prompts.append((title, msg)) or False)
    dash._scan_baseline()
    assert prompts and "Etalonni yangilashni tasdiqlang" in prompts[-1][0]
    assert db.count_baseline() == 1  # Rad etilgani uchun eski etalon o‘zgarmadi

    # Tasdiqlansa ikkala fayl ham etalonga yoziladi
    monkeypatch.setattr(ui_app_mod.messagebox, "askyesno", lambda title, msg, **_kw: prompts.append((title, msg)) or True)
    dash._scan_baseline()
    assert done_event.wait(3)
    assert db.count_baseline() == 2
    assert db.verify_baseline_targets([f1, f2])

    # 3. Hodisalar jurnali jadvaliga fayl nomi, to‘liq manzil, hodisa turi va vaqt yozilishi
    f1.write_text("first-tampered", encoding="utf-8")
    findings = scanner.verify_integrity_against_baseline(db)
    scanner.record_comparison_events(db, findings)
    dash._refresh_events()
    first_row_vals, _tags = dash.table.rows[0]
    assert first_row_vals[4] == "one.txt"
    assert first_row_vals[5] == str(f1.resolve())
    assert "o‘zgartirildi" in first_row_vals[2].lower()
    assert first_row_vals[1]

    # 4. Tiklash faqat foydalanuvchi roziligi bilan bajarilishi
    monkeypatch.setattr(ui_app_mod.messagebox, "askyesno", lambda *_a, **_kw: False)
    dash._restore_baseline_path(str(f1.resolve()))
    assert f1.read_text(encoding="utf-8") == "first-tampered"

    monkeypatch.setattr(ui_app_mod.messagebox, "askyesno", lambda *_a, **_kw: True)
    dash._restore_baseline_path(str(f1.resolve()))
    assert f1.read_text(encoding="utf-8") == "first-v1"

