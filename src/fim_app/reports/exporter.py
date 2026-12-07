"""Monitoring hodisalarini xavfsiz, atomik UTF-8 CSV hisobotga eksport qiliş."""
from __future__ import annotations

import csv
import os
import tempfile
import ctypes
from contextlib import contextmanager
from pathlib import Path
from fim_app.core.hash_engine import has_reparse_component
from fim_app.storage.database import Database
from fim_app.core.risk import classify_event_risk


def _safe_spreadsheet_cell(value):
    """Excel/LibreOffice formula injection'ni oldini oliş uçun xavfli matnni neytrallaydi."""
    if not isinstance(value, str):
        return value
    stripped = value.lstrip()
    if stripped.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


@contextmanager
def _pin_export_parent(parent: Path):
    """Hold the final directory open on Windows without delete sharing."""
    if os.name != "nt":
        yield
        return
    from ctypes import wintypes

    class _FileTime(ctypes.Structure):
        _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

    class _ByHandleFileInformation(ctypes.Structure):
        _fields_ = [
            ("dwFileAttributes", wintypes.DWORD), ("ftCreationTime", _FileTime),
            ("ftLastAccessTime", _FileTime), ("ftLastWriteTime", _FileTime),
            ("dwVolumeSerialNumber", wintypes.DWORD), ("nFileSizeHigh", wintypes.DWORD),
            ("nFileSizeLow", wintypes.DWORD), ("nNumberOfLinks", wintypes.DWORD),
            ("nFileIndexHigh", wintypes.DWORD), ("nFileIndexLow", wintypes.DWORD),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_file = kernel32.CreateFileW
    create_file.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                            wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create_file.restype = wintypes.HANDLE
    get_info = kernel32.GetFileInformationByHandle
    get_info.argtypes = [wintypes.HANDLE, ctypes.POINTER(_ByHandleFileInformation)]
    get_info.restype = wintypes.BOOL
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [wintypes.HANDLE]
    close_handle.restype = wintypes.BOOL

    # FILE_READ_ATTRIBUTES; omitting FILE_SHARE_DELETE pins this directory during export.
    handle = create_file(str(parent), 0x0080, 0x00000001 | 0x00000002, None, 3,
                         0x02000000 | 0x00200000, None)
    if handle == ctypes.c_void_p(-1).value:
        error = ctypes.get_last_error()
        raise OSError(error, f"Hisobot katalogini xavfsiz ochib bo‘lmadi: {parent}")
    try:
        info = _ByHandleFileInformation()
        if not get_info(handle, ctypes.byref(info)):
            error = ctypes.get_last_error()
            raise OSError(error, f"Hisobot katalogi atributlarini tekshirib bo‘lmadi: {parent}")
        if info.dwFileAttributes & 0x00000400:
            raise PermissionError(f"Hisobot ota katalogi reparse point: {parent}")
        yield
    finally:
        close_handle(handle)


def _validate_export_target(target: Path) -> None:
    if has_reparse_component(target):
        raise PermissionError(f"Hisobot manzili yoki ota katalogi symlink/reparse point: {target}")
    if target.exists() and target.is_dir():
        raise IsADirectoryError(f"Hisobot manzili katalog: {target}")


class ReportExporter:
    def __init__(self, database: Database) -> None:
        self.database = database

    def export_csv(self, destination: str | Path) -> None:
        """Hisobotni vaqtinçalik faylga yozib, muvaffaqiyatli bölgaç atomik almaştiradi."""
        target = Path(os.path.abspath(os.path.expanduser(os.fspath(destination))))
        _validate_export_target(target)
        if has_reparse_component(target.parent):
            raise PermissionError(f"Hisobot ota katalogi symlink/reparse point: {target.parent}")
        target.parent.mkdir(parents=True, exist_ok=True)
        _validate_export_target(target)

        with _pin_export_parent(target.parent):
            _validate_export_target(target)
            fd, temporary_name = tempfile.mkstemp(
                prefix=f".{target.name}.", suffix=".tmp", dir=target.parent
            )
            temporary = Path(temporary_name)
            try:
                with os.fdopen(fd, "w", newline="", encoding="utf-8-sig") as stream:
                    if has_reparse_component(temporary):
                        raise PermissionError(f"Vaqtinchalik CSV fayli reparse point: {temporary}")
                    columns = [
                        ("Hodisa raqami", "id"),
                        ("Sana va vaqt", "created_at"),
                        ("Hodisa turi", "event_type"),
                        ("Xavf darajasi", "risk_level"),
                        ("Fayl manzili", "path"),
                        ("Oldingi SHA-256 xeşi", "old_sha256"),
                        ("Yangi SHA-256 xeşi", "new_sha256"),
                        ("Izoh", "details"),
                    ]
                    writer = csv.DictWriter(
                        stream,
                        fieldnames=[label for label, _key in columns],
                        extrasaction="ignore",
                        lineterminator="\r\n",
                    )
                    writer.writeheader()
                    event_labels = {
                        "CREATED": "Yangi fayl yaratildi",
                        "MODIFIED": "Fayl özgartirildi",
                        "DELETED": "Fayl öçirildi",
                        "MOVED": "Fayl joyi özgartirildi",
                        "DIRECTORY_DELETED": "Içki jild öçirildi",
                        "DIRECTORY_MOVED": "Jild joyi özgartirildi",
                        "RESTORED": "Fayl qayta tiklandi",
                        "BACKUP_EXPORTED": "Himoyalangan zaxira arxivi saqlandi",
                        "BACKUP_VERIFIED": "Himoyalangan zaxira arxivi tekşirildi",
                        "BASELINE_CREATED": "Etalon yaratildi",
                        "MONITOR_STARTED": "Oyna kuzatuvi boşlandi",
                        "MONITOR_STOPPED": "Oyna kuzatuvi töxtatildi",
                        "BACKGROUND_START_REQUESTED": "Fon kuzatuvini boşlaş söraldi",
                        "BACKGROUND_STARTED": "Fon kuzatuvi boşlandi",
                        "BACKGROUND_STOPPED": "Fon kuzatuvi töxtatildi",
                        "BACKGROUND_STOP_REQUESTED": "Fon kuzatuvini töxtatiş söraldi",
                        "AUTOSTART_ENABLED": "Avtomatik boşlaş yoqildi",
                        "AUTOSTART_DISABLED": "Avtomatik boşlaş öçirildi",
                        "ERROR": "Dastur xatoligi",
                        "RETRY": "Qayta uriniş",
                        "MOVED_PENDING": "Köçiriş tekşirilmoqda",
                        "SECURITY_ERROR": "Xavfsizlik qoidasi buzildi",
                        "BASELINE_TAMPERED": "Etalon ma'lumotlari buzilgan",
                        "JOURNAL_INTEGRITY_ERROR": "Nazorat jurnali yaxlitligi buzilgan",
                        "DATABASE_TAMPERED": "Ma'lumotlar bazasi özgartirilgan",
                        "EVENT_GUARD_ERROR": "Jurnal himoyasi xatoligi",
                    }
                    for row in self.database.iter_events(batch_size=512):
                        event_type = str(row.get("event_type") or "")
                        risk = classify_event_risk(event_type)
                        values = {
                            "id": row.get("id"),
                            "created_at": row.get("created_at"),
                            "event_type": event_labels.get(event_type, "BOŞQA HODISA"),
                            "risk_level": {"KRITIK": "JIDDIY", "O'RTA": "ÖRTA", "NOMA'LUM": "ANIQLANMAGAN"}.get(risk, risk),
                            "path": row.get("path"),
                            "old_sha256": row.get("old_sha256"),
                            "new_sha256": row.get("new_sha256"),
                            "details": row.get("details"),
                        }
                        writer.writerow({
                            label: _safe_spreadsheet_cell(values.get(key))
                            for label, key in columns
                        })
                    stream.flush()
                    os.fsync(stream.fileno())
                _validate_export_target(target)
                if has_reparse_component(temporary):
                    raise PermissionError(f"Vaqtinchalik CSV fayli yozish vaqtida yo‘naltirildi: {temporary}")
                os.replace(temporary, target)
            finally:
                try:
                    os.close(fd)
                except OSError:
                    pass
                temporary.unlink(missing_ok=True)
