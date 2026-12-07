# PyInstaller one-file builds for the GUI and the documented console verifier.
# Build from the repository root with: python -m PyInstaller --clean Integrex.spec

from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(SPECPATH)
ASSET_DIR = ROOT / "src" / "fim_app" / "assets"
ICON = ASSET_DIR / "integrex.ico"

a = Analysis(
    [str(ROOT / "run.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[
        (str(ASSET_DIR / "integrex.ico"), "fim_app/assets"),
        (str(ASSET_DIR / "integrex_logo.png"), "fim_app/assets"),
    ],
    hiddenimports=collect_submodules("watchdog"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

# The primary desktop app has no console window.
gui_exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Integrex",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ICON),
)

# Keep the documented --zaxirani-tekshir command usable with visible stdout/stderr.
cli_exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="IntegrexCLI",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ICON),
)
