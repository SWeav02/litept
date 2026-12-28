"""Multi-resolution application icon loader with pure QPainter fallback."""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QIcon, QPainter, QPen, QPixmap

from litept import APP_ID


def build_app_icon() -> QIcon:
    """
    Build a crisp multi-resolution periodic-table heatmap QIcon.
    Requires zero QtSvg dependency so it renders reliably on Debian, Fedora,
    GNOME Activity Bar / Dash, X11, Wayland, and Windows taskbar.
    """
    candidates = [
        Path(f"/usr/share/icons/hicolor/256x256/apps/{APP_ID}.png"),
        Path(__file__).resolve().parent.parent.parent / "assets" / f"{APP_ID}.png",
    ]
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.insert(0, Path(meipass) / "assets" / f"{APP_ID}.png")

    for candidate in candidates:
        if candidate.is_file():
            ic = QIcon(str(candidate))
            if not ic.isNull():
                return ic

    icon = QIcon()
    tile_specs = [
        (0, 0, "#3B82F6"), (2, 0, "#F59E0B"),
        (0, 1, "#22C55E"), (1, 1, "#06B6D4"), (2, 1, "#EF4444"),
        (0, 2, "#8B5CF6"), (1, 2, "#EC4899"), (2, 2, "#EAB308"),
    ]
    for size in (32, 48, 64, 128, 256):
        pm = QPixmap(size, size)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        s = float(size)
        p.setBrush(QBrush(QColor("#0F172A")))
        p.setPen(QPen(QColor("#334155"), max(1.0, s * 0.02)))
        p.drawRoundedRect(QRectF(s * 0.03, s * 0.03, s * 0.94, s * 0.94), s * 0.19, s * 0.19)

        pad = s * 0.14
        gap = s * 0.06
        cell = (s - 2 * pad - 2 * gap) / 3.0
        rad = max(2.0, cell * 0.22)
        p.setPen(Qt.PenStyle.NoPen)
        for c, r, hx in tile_specs:
            x = pad + c * (cell + gap)
            y = pad + r * (cell + gap)
            p.setBrush(QBrush(QColor(hx)))
            p.drawRoundedRect(QRectF(x, y, cell, cell), rad, rad)
        p.end()
        icon.addPixmap(pm)
    return icon
