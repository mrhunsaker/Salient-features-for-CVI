# Build from the repository root with: pyinstaller --clean --noconfirm SalientFeatures.spec
from PyInstaller.utils.hooks import collect_data_files

a = Analysis(
    ["salient_app/server.py"],
    pathex=["."],
    binaries=[],
    datas=[("salient_app/static", "salient_app/static")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="SalientFeaturesStudio",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
)
