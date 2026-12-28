# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for LitePT on Windows (stripped --onedir bundle for Inno Setup).
Aggressively excludes unused Qt6 modules and Python stdlib packages to minimize
installer size while preserving instant startup speed.
"""

from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent.parent

EXCLUDES = [
    # Unused Qt6 modules
    "PyQt6.QtBluetooth",
    "PyQt6.QtDBus",
    "PyQt6.QtDesigner",
    "PyQt6.QtHelp",
    "PyQt6.QtMultimedia",
    "PyQt6.QtMultimediaWidgets",
    "PyQt6.QtNetwork",
    "PyQt6.QtNfc",
    "PyQt6.QtOpenGL",
    "PyQt6.QtOpenGLWidgets",
    "PyQt6.QtPdf",
    "PyQt6.QtPdfWidgets",
    "PyQt6.QtPositioning",
    "PyQt6.QtPrintSupport",
    "PyQt6.QtQml",
    "PyQt6.QtQuick",
    "PyQt6.QtQuick3D",
    "PyQt6.QtQuickWidgets",
    "PyQt6.QtRemoteObjects",
    "PyQt6.QtSensors",
    "PyQt6.QtSerialPort",
    "PyQt6.QtSpatialAudio",
    "PyQt6.QtSql",
    "PyQt6.QtSvg",
    "PyQt6.QtSvgWidgets",
    "PyQt6.QtTest",
    "PyQt6.QtTextToSpeech",
    "PyQt6.QtWebChannel",
    "PyQt6.QtWebEngineCore",
    "PyQt6.QtWebEngineQuick",
    "PyQt6.QtWebEngineWidgets",
    "PyQt6.QtWebSockets",
    "PyQt6.QtXml",
    # Unused stdlib / heavy optional packages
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

# Strip unused Qt6 plugins/translations that PyInstaller occasionally pulls in
DROP_PREFIXES = (
    "PyQt6/Qt6/translations",
    "PyQt6/Qt6/qml",
    "PyQt6/Qt6/plugins/sqldrivers",
    "PyQt6/Qt6/plugins/multimedia",
    "PyQt6/Qt6/plugins/networkinformation",
    "PyQt6/Qt6/plugins/tls",
    "PyQt6/Qt6/plugins/position",
    "PyQt6/Qt6/plugins/sensors",
)
a.datas = [d for d in a.datas if not d[0].replace("\\", "/").startswith(DROP_PREFIXES)]
a.binaries = [b for b in a.binaries if not b[0].replace("\\", "/").startswith(DROP_PREFIXES)]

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
