#!/usr/bin/env python3
"""
Capture authentic, high-resolution Dark and Light mode screenshots of LitePT
using Qt6 offscreen rendering (no display server required).

Usage:
    QT_QPA_PLATFORM=offscreen PYTHONPATH=src python3 scripts/capture_screenshots.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from litept.data import load_element_database  # noqa: E402
from litept.icons import build_app_icon  # noqa: E402
from litept.window import LitePTWindow  # noqa: E402


def capture(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    elements, properties = load_element_database()

    app = QApplication(sys.argv)
    icon = build_app_icon()

    configs = [
        ("dark-mode.png", "Dark", "cohesive_energy", "plasma", "3d TM", False),
        ("light-mode.png", "Light", "en_pauling", "viridis", "3d TM", True),
    ]

    for filename, theme, prop_key, cmap, preset, subset_mode in configs:
        win = LitePTWindow(app, elements, properties, icon, initial_theme=theme)
        win.resize(1360, 860)
        if prop_key in win.prop_by_key:
            win.prop_combo.setCurrentText(win.prop_by_key[prop_key]["label"])
        win.cmap_combo.setCurrentText(cmap)
        win._apply_preset(preset)
        if subset_mode:
            win.subset_radio.setChecked(True)
        else:
            win.bulk_radio.setChecked(True)
        win.inspected_z = 26  # Iron (Fe)
        win._redraw_all()
        win.show()
        app.processEvents()

        pixmap = win.grab()
        dest = out_dir / filename
        pixmap.save(str(dest), "PNG")
        print(f"Saved {dest} ({pixmap.width()}x{pixmap.height()}, {dest.stat().st_size:,} bytes)")
        win.close()


if __name__ == "__main__":
    capture(ROOT / "assets" / "screenshots")
