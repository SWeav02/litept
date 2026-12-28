"""System Light/Dark theme detection and modern Slate QSS stylesheets."""

from __future__ import annotations

import shutil
import subprocess
import sys
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPalette
from PyQt6.QtWidgets import QApplication


def _detect_gnome_dark_mode() -> Optional[bool]:
    """Query GNOME's color-scheme preference via gsettings as a Linux fallback."""
    if sys.platform != "linux" or not shutil.which("gsettings"):
        return None
    try:
        out = subprocess.check_output(
            ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
            stderr=subprocess.DEVNULL,
            timeout=1.0,
            text=True,
        ).strip().lower()
        if "dark" in out:
            return True
        if "light" in out or "default" in out:
            return False
    except Exception:
        pass
    return None


def detect_system_dark_mode(app: QApplication) -> bool:
    """Detect OS dark mode via Qt6 StyleHints (Wayland/XDG/Windows) with fallbacks."""
    hints = app.styleHints()
    if hasattr(hints, "colorScheme") and hasattr(Qt, "ColorScheme"):
        scheme = hints.colorScheme()
        if scheme == Qt.ColorScheme.Dark:
            return True
        if scheme == Qt.ColorScheme.Light:
            return False

    gnome_dark = _detect_gnome_dark_mode()
    if gnome_dark is not None:
        return gnome_dark

    win_col = app.palette().color(QPalette.ColorRole.Window)
    return win_col.lightness() < 128


LIGHT_QSS = """
QMainWindow, QWidget {
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: "Inter", "Segoe UI", "Noto Sans", sans-serif;
    font-size: 12px;
}
QFrame#ToolbarCard, QFrame#PresetBar {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
}
QComboBox, QLineEdit {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 4px 8px;
    min-height: 22px;
    color: #0F172A;
}
QComboBox:hover, QLineEdit:hover {
    border-color: #94A3B8;
}
QComboBox:focus, QLineEdit:focus {
    border-color: #2563EB;
}
QPushButton, QToolButton {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 4px 10px;
    color: #1E293B;
    font-weight: 500;
}
QPushButton:hover, QToolButton:hover {
    background-color: #EFF6FF;
    border-color: #3B82F6;
    color: #1D4ED8;
}
QPushButton:pressed {
    background-color: #DBEAFE;
}
QPushButton#ChipBtn {
    padding: 3px 8px;
    font-size: 11px;
    border-radius: 11px;
    background-color: #F1F5F9;
    border: 1px solid #CBD5E1;
}
QPushButton#ChipBtn:hover {
    background-color: #DBEAFE;
    border-color: #2563EB;
    color: #1D4ED8;
}
QTabWidget::pane {
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    background-color: #FFFFFF;
}
QTabBar::tab {
    background-color: #F1F5F9;
    border: 1px solid #E2E8F0;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 6px 14px;
    margin-right: 2px;
    color: #475569;
    font-weight: 500;
}
QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #0F172A;
    font-weight: 600;
}
QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    gridline-color: #E2E8F0;
    border: none;
    selection-background-color: #DBEAFE;
    selection-color: #0F172A;
}
QHeaderView::section {
    background-color: #F1F5F9;
    color: #334155;
    font-weight: 600;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid #E2E8F0;
    border-bottom: 1px solid #CBD5E1;
}
QStatusBar {
    background-color: #FFFFFF;
    border-top: 1px solid #E2E8F0;
    color: #475569;
}
QSplitter::handle {
    background-color: #E2E8F0;
    margin: 2px;
    border-radius: 2px;
}
QSplitter::handle:hover {
    background-color: #93C5FD;
}
"""

DARK_QSS = """
QMainWindow, QWidget {
    background-color: #0F172A;
    color: #F1F5F9;
    font-family: "Inter", "Segoe UI", "Noto Sans", sans-serif;
    font-size: 12px;
}
QFrame#ToolbarCard, QFrame#PresetBar {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 8px;
}
QComboBox, QLineEdit {
    background-color: #0F172A;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 4px 8px;
    min-height: 22px;
    color: #F8FAFC;
}
QComboBox QAbstractItemView {
    background-color: #1E293B;
    color: #F8FAFC;
    selection-background-color: #2563EB;
}
QPushButton, QToolButton {
    background-color: #1E293B;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 4px 10px;
    color: #E2E8F0;
    font-weight: 500;
}
QPushButton:hover, QToolButton:hover {
    background-color: #334155;
    border-color: #60A5FA;
    color: #FFFFFF;
}
QPushButton#ChipBtn {
    padding: 3px 8px;
    font-size: 11px;
    border-radius: 11px;
    background-color: #0F172A;
    border: 1px solid #475569;
}
QTabWidget::pane {
    border: 1px solid #334155;
    border-radius: 6px;
    background-color: #1E293B;
}
QTabBar::tab {
    background-color: #0F172A;
    border: 1px solid #334155;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 6px 14px;
    margin-right: 2px;
    color: #94A3B8;
}
QTabBar::tab:selected {
    background-color: #1E293B;
    color: #F8FAFC;
    font-weight: 600;
}
QTableWidget {
    background-color: #1E293B;
    alternate-background-color: #0F172A;
    gridline-color: #334155;
    border: none;
    color: #F1F5F9;
    selection-background-color: #1D4ED8;
    selection-color: #FFFFFF;
}
QHeaderView::section {
    background-color: #0F172A;
    color: #CBD5E1;
    font-weight: 600;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid #334155;
    border-bottom: 1px solid #475569;
}
QStatusBar {
    background-color: #1E293B;
    border-top: 1px solid #334155;
    color: #94A3B8;
}
QSplitter::handle {
    background-color: #334155;
    margin: 2px;
}
"""
