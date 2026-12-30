# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for PeriLens on macOS (.app bundle using native WKWebView via pywebview).
"""

import os
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent.parent
APP_VERSION = os.environ.get("PERILENS_VERSION", "1.0.0")
ICNS_PATH = ROOT / "build" / "perilens.icns"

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
    name="PeriLens",
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,
    upx=False,
    console=False,
    icon=str(ICNS_PATH) if ICNS_PATH.is_file() else str(ROOT / "assets" / "perilens.png"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=True,
    upx=False,
    name="PeriLens",
)

app = BUNDLE(
    coll,
    name="PeriLens.app",
    icon=str(ICNS_PATH) if ICNS_PATH.is_file() else str(ROOT / "assets" / "perilens.png"),
    bundle_identifier="com.sweav02.perilens",
    version=APP_VERSION,
    info_plist={
        "NSHighResolutionCapable": True,
        "CFBundleShortVersionString": APP_VERSION,
        "CFBundleVersion": APP_VERSION,
        "LSApplicationCategoryType": "public.app-category.education",
    },
)
