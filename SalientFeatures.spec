# Build from the repository root with: uv run pyinstaller --clean --noconfirm SalientFeatures.spec
from PyInstaller.utils.hooks import collect_all

cairosvg_datas, cairosvg_binaries, cairosvg_hiddenimports = collect_all("cairosvg")
cairocffi_datas, cairocffi_binaries, cairocffi_hiddenimports = collect_all("cairocffi")

a = Analysis(
    ["salient_app/server.py"],
    pathex=["."],
    binaries=cairosvg_binaries + cairocffi_binaries,
    datas=[
        ("salient_app/static", "salient_app/static"),
        ("data", "data"),
        ("prompts", "prompts"),
    ] + cairosvg_datas + cairocffi_datas,
    hiddenimports=[
        "cairosvg", "cairosvg.surface", "cairosvg.parser", "cairosvg.css",
    ] + cairosvg_hiddenimports + cairocffi_hiddenimports,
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
    icon="assets/salient-features-icon.ico",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
)

# Keep the console enabled so startup failures remain visible to users.
