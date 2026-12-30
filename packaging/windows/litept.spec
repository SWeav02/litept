# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for LitePT on Windows (stripped --onedir bundle for Inno Setup).
Uses pre-installed Microsoft Edge WebView2 via pywebview — zero Qt6 bloat!
"""

import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_web import compact_web_dir  # noqa: E402

WEB_COMPACT = compact_web_dir(ROOT / "src" / "litept" / "web", ROOT / "build" / "web_compact")

EXCLUDES = [
    "PyQt6",
    "PySide6",
    "tkinter",
    "_tkinter",
    "sqlite3",
    "_sqlite3",
    "csv",
    "unittest",
    "pydoc",
    "doctest",
    "xmlrpc",
    "lib2to3",
    "numpy",
    "pandas",
    "scipy",
    "matplotlib",
    "mendeleev",
    "sqlalchemy",
]

a = Analysis(
    [str(ROOT / "src" / "litept" / "__main__.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[
        (str(ROOT / "src" / "litept" / "resources" / "elements.json.gz"), "litept/resources"),
        (str(WEB_COMPACT / "index.html"), "litept/web"),
        (str(WEB_COMPACT / "style.css"), "litept/web"),
        (str(WEB_COMPACT / "diagrams.js"), "litept/web"),
        (str(WEB_COMPACT / "app.js"), "litept/web"),
        (str(ROOT / "assets" / "litept.png"), "assets"),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=2,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="litept",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    icon=str(ROOT / "assets" / "litept.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=["vcruntime140.dll", "python3*.dll"],
    name="litept",
)
