# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for LitePT on Windows (stripped --onedir bundle for Inno Setup).
Uses pre-installed Microsoft Edge WebView2 via pywebview — zero Qt6 bloat!
"""

from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent.parent

EXCLUDES = [
    "PyQt6",
    "PySide6",
    "tkinter",
    "_tkinter",
    "sqlite3",
    "_sqlite3",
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
        (str(ROOT / "src" / "litept" / "web" / "index.html"), "litept/web"),
        (str(ROOT / "src" / "litept" / "web" / "style.css"), "litept/web"),
        (str(ROOT / "src" / "litept" / "web" / "diagrams.js"), "litept/web"),
        (str(ROOT / "src" / "litept" / "web" / "app.js"), "litept/web"),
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
