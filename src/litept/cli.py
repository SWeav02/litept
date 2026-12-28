"""Command-line entry point and headless self-test runner for LitePT."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

from litept import APP_ID, APP_NAME, __version__
from litept.data import export_selection_csv, load_element_database


def _run_self_test() -> int:
    """Exercise data loading, GUI creation, offscreen rendering, and CSV export."""
    elements, properties = load_element_database()
    assert len(elements) == 118, f"Expected 118 elements, got {len(elements)}"
    assert len(properties) >= 60, f"Expected >= 60 properties, got {len(properties)}"

    from PyQt6.QtWidgets import QApplication
    from litept.icons import build_app_icon
    from litept.window import LitePTWindow

    app = QApplication.instance() or QApplication(["litept"])
    icon = build_app_icon()
    assert not icon.isNull(), "Application icon failed to build"

    win = LitePTWindow(app, elements, properties, icon, initial_theme="Dark")
    win.resize(1200, 800)
    win._apply_preset("3d TM")
    win.show()
    app.processEvents()

    pm_dark = win.grab()
    assert pm_dark.width() >= 1040 and pm_dark.height() >= 700, "Dark render failed"

    win._on_theme_mode_changed("Light")
    win.log_chk.setChecked(True)
    app.processEvents()
    pm_light = win.grab()
    assert pm_light.width() >= 1040 and pm_light.height() >= 700, "Light render failed"

    csv_out = export_selection_csv(win.selected_zs, win.by_z, win.properties)
    assert "Fe" in csv_out and len(csv_out.splitlines()) == 11, "CSV export verification failed"

    win.close()
    print(f"LitePT v{__version__} self-test PASSED ({len(elements)} elements, {len(properties)} properties)")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        prog=APP_ID,
        description="LitePT — Lightweight Periodic Table Elemental & Solid-State Heatmap Visualizer",
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    parser.add_argument(
        "--theme",
        choices=["auto", "light", "dark"],
        default="auto",
        help="Initial UI theme (default: auto, tracks OS light/dark mode live)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run headless startup, rendering, and data integrity check and exit",
    )
    args = parser.parse_args(argv)

    try:
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        print(
            "Error: PyQt6 is not installed.\n"
            "  Debian/Ubuntu: sudo apt install python3-pyqt6\n"
            "  Fedora:        sudo dnf install python3-pyqt6\n"
            "  pip / uv:      pip install PyQt6",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.self_test:
        try:
            sys.exit(_run_self_test())
        except Exception as exc:
            print(f"LitePT self-test FAILED: {exc}", file=sys.stderr)
            sys.exit(1)

    try:
        elements, properties = load_element_database()
    except Exception as exc:
        print(f"Error loading embedded element dataset: {exc}", file=sys.stderr)
        sys.exit(1)

    from litept.icons import build_app_icon
    from litept.window import LitePTWindow

    app = QApplication(sys.argv)
    # Match .desktop filename & StartupWMClass so GNOME/Wayland/KDE docks show the app icon
    app.setApplicationName(APP_ID)
    app.setApplicationDisplayName(APP_NAME)
    app.setDesktopFileName(APP_ID)

    icon = build_app_icon()
    app.setWindowIcon(icon)

    win = LitePTWindow(app, elements, properties, icon, initial_theme=args.theme.capitalize())
    win.show()
    sys.exit(app.exec())
