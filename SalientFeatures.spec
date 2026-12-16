# Build from the repository root with: uv run pyinstaller --clean --noconfirm SalientFeatures.spec
a = Analysis(
    ["salient_app/server.py"],
    pathex=["."],
    binaries=[],
    datas=[
        ("salient_app/static", "salient_app/static"),
        ("data", "data"),
        ("prompts", "prompts"),
    ],
    hiddenimports=["cairosvg", "cairosvg.surface", "cairosvg.parser", "cairosvg.css"],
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
