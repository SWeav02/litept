"""Headless Qt6 GUI smoke tests for LitePT."""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from litept.data import load_element_database
from litept.icons import build_app_icon
from litept.window import LitePTWindow


def test_window_renders_light_and_dark() -> None:
    app = QApplication.instance() or QApplication(["litept-test"])
    elements, properties = load_element_database()
    icon = build_app_icon()
    assert not icon.isNull()

    win = LitePTWindow(app, elements, properties, icon, initial_theme="Dark")
    win.resize(1200, 800)
    win._apply_preset("3d TM")
    win.show()
    app.processEvents()

    assert len(win.selected_zs) == 10
    assert win.comp_table.rowCount() == 10
    assert win.insp_table.rowCount() > 0

    pm_dark = win.grab()
    assert pm_dark.width() >= 1040 and pm_dark.height() >= 700

    win._on_theme_mode_changed("Light")
    win.log_chk.setChecked(True)
    app.processEvents()

    pm_light = win.grab()
    assert pm_light.width() >= 1040 and pm_light.height() >= 700

    win._clear_selection()
    assert len(win.selected_zs) == 0
    win.close()
