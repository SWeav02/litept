# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for LitePT on macOS (.app bundle using native WKWebView via pywebview).
"""

import os
import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent.parent
APP_VERSION = os.environ.get("LITEPT_VERSION", "1.0.0")
ICNS_PATH = ROOT / "build" / "litept.icns"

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
    name="LitePT",
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,
    upx=False,
    console=False,
    icon=str(ICNS_PATH) if ICNS_PATH.is_file() else str(ROOT / "assets" / "litept.png"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=True,
    upx=False,
    name="LitePT",
)

app = BUNDLE(
    coll,
    name="LitePT.app",
    icon=str(ICNS_PATH) if ICNS_PATH.is_file() else str(ROOT / "assets" / "litept.png"),
    bundle_identifier="com.sweav02.litept",
    version=APP_VERSION,
    info_plist={
        "NSHighResolutionCapable": True,
        "CFBundleShortVersionString": APP_VERSION,
        "CFBundleVersion": APP_VERSION,
        "LSApplicationCategoryType": "public.app-category.education",
    },
)
