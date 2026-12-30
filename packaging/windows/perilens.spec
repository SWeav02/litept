# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for PeriLens on Windows (stripped --onedir bundle for Inno Setup).
Uses pre-installed Microsoft Edge WebView2 via pywebview — zero Qt6 bloat!
"""

import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from build_web import compact_web_dir  # noqa: E402

WEB_COMPACT = compact_web_dir(ROOT / "src" / "perilens" / "web", ROOT / "build" / "web_compact")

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
    [str(ROOT / "src" / "perilens" / "__main__.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[
        (str(ROOT / "src" / "perilens" / "resources" / "elements.json.gz"), "perilens/resources"),
        (str(WEB_COMPACT / "index.html"), "perilens/web"),
        (str(WEB_COMPACT / "style.css"), "perilens/web"),
        (str(WEB_COMPACT / "diagrams.js"), "perilens/web"),
        (str(WEB_COMPACT / "app.js"), "perilens/web"),
        (str(ROOT / "assets" / "perilens.png"), "assets"),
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
    name="perilens",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    icon=str(ROOT / "assets" / "perilens.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=["vcruntime140.dll", "python3*.dll"],
    name="perilens",
)
