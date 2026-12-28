"""Custom Qt6 widgets: PeriodicTableWidget, ComparisonBarChart, and NumericTableItem."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QFont, QFontMetrics, QPainter, QPen
from PyQt6.QtWidgets import QSizePolicy, QTableWidgetItem, QWidget

from litept.data import (
    CATEGORICAL_PALETTE,
    compute_scale_bounds,
    contrast_text_color,
    format_number,
    interpolate_cmap,
    normalize_value,
)


class NumericTableItem(QTableWidgetItem):
    """QTableWidgetItem that sorts numerically when possible."""

    def __init__(self, text: str, sort_val: Any = None) -> None:
        super().__init__(text)
        self._sort_val = sort_val

    def __lt__(self, other: QTableWidgetItem) -> bool:
        ov = getattr(other, "_sort_val", None)
        if self._sort_val is None and ov is None:
            return super().__lt__(other)
        if self._sort_val is None:
            return False
        if ov is None:
            return True
        if isinstance(self._sort_val, (int, float)) and isinstance(ov, (int, float)):
            return self._sort_val < ov
        return str(self._sort_val) < str(ov)


class PeriodicTableWidget(QWidget):
    """Anti-aliased, HiDPI-safe periodic table heatmap canvas."""

    elementHovered = pyqtSignal(object)  # int or None
    elementClicked = pyqtSignal(int)

    def __init__(self, elements: List[Dict[str, Any]], parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.elements = elements
        self.by_z = {e["z"]: e for e in elements}
        self.prop: Dict[str, Any] = {}
        self.cmap: str = "viridis"
        self.log_scale: bool = False
        self.clip_outliers: bool = False
        self.subset_mode: bool = False
        self.dark_mode: bool = False
        self.selected_zs: List[int] = []
        self.hovered_z: Optional[int] = None
        self._tile_rects: Dict[int, QRectF] = {}
        self._cat_color_map: Dict[str, str] = {}

        self.setMouseTracking(True)
        self.setMinimumHeight(340)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_state(
        self,
        prop: Dict[str, Any],
        cmap: str,
        log_scale: bool,
        clip_outliers: bool,
        subset_mode: bool,
        selected_zs: List[int],
        dark_mode: bool,
    ) -> None:
        self.prop = prop
        self.cmap = cmap
        self.log_scale = log_scale
        self.clip_outliers = clip_outliers
        self.subset_mode = subset_mode
        self.selected_zs = list(selected_zs)
        self.dark_mode = dark_mode
        self._rebuild_category_colors()
        self.update()

    def _rebuild_category_colors(self) -> None:
        self._cat_color_map.clear()
        if self.prop.get("type") == "categorical":
            key = self.prop["key"]
            cats = sorted({str(e[key]) for e in self.elements if e.get(key) not in (None, "")})
            for idx, cat in enumerate(cats):
                self._cat_color_map[cat] = CATEGORICAL_PALETTE[idx % len(CATEGORICAL_PALETTE)]

    def active_bounds(self) -> Tuple[Optional[float], Optional[float]]:
        if self.prop.get("type") != "numeric":
            return None, None
        key = self.prop["key"]
        sub = self.subset_mode and len(self.selected_zs) > 0
        pool = [self.by_z[z] for z in self.selected_zs] if sub else self.elements
        vals = [e[key] for e in pool if e.get(key) is not None]
        return compute_scale_bounds(
            vals,
            log_scale=self.log_scale,
            clip_outliers=self.clip_outliers and not sub,
            symmetric_zero=bool(self.prop.get("signed")) and self.cmap in ("bwr", "coolwarm"),
        )

    def tile_colors(
        self,
        elem: Dict[str, Any],
        vmin: Optional[float],
        vmax: Optional[float],
        sub_active: bool,
    ) -> Tuple[str, str]:
        if sub_active and elem["z"] not in self.selected_zs:
            return ("#1E293B", "#475569") if self.dark_mode else ("#F1F5F9", "#94A3B8")

        val = elem.get(self.prop["key"])
        if val is None or val == "":
            return ("#334155", "#94A3B8") if self.dark_mode else ("#E2E8F0", "#64748B")

        if self.prop["type"] == "categorical":
            bg = self._cat_color_map.get(str(val), "#64748B")
            return bg, contrast_text_color(bg)

        t = normalize_value(float(val), vmin, vmax, log_scale=self.log_scale)
        if t is None:
            return ("#334155", "#94A3B8") if self.dark_mode else ("#E2E8F0", "#64748B")
        bg = interpolate_cmap(self.cmap, t)
        return bg, contrast_text_color(bg)

    def paintEvent(self, _event: Any) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        w, h = float(self.width()), float(self.height())
        bg_card = QColor("#1E293B" if self.dark_mode else "#FFFFFF")
        border_card = QColor("#334155" if self.dark_mode else "#E2E8F0")
        p.setBrush(QBrush(bg_card))
        p.setPen(QPen(border_card, 1.0))
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1.0, h - 1.0), 8.0, 8.0)

        if not self.prop:
            return

        pad_x, pad_y = 14.0, 12.0
        cols, rows = 18, 10
        gap = 3.5
        fblock_gap = 10.0

        tile_w = (w - 2 * pad_x - (cols - 1) * gap) / cols
        tile_h = (h - 2 * pad_y - (rows - 1) * gap - fblock_gap) / rows
        tile_h = min(tile_h, tile_w * 1.15)
        tile_w = min(tile_w, tile_h * 1.35)

        total_w = cols * tile_w + (cols - 1) * gap
        total_h = rows * tile_h + (rows - 1) * gap + fblock_gap
        ox = (w - total_w) / 2.0
        oy = max(pad_y, (h - total_h) / 2.0)

        sub_active = self.subset_mode and len(self.selected_zs) > 0
        vmin, vmax = self.active_bounds()
        selected_set = set(self.selected_zs)

        self._tile_rects.clear()

        z_font = QFont(self.font().family(), max(6, min(8, int(tile_h * 0.17))))
        sym_font = QFont(self.font().family(), max(8, min(13, int(tile_h * 0.30))), QFont.Weight.Bold)
        val_font = QFont(self.font().family(), max(6, min(8, int(tile_h * 0.16))))
        muted_pen = QPen(QColor("#94A3B8" if self.dark_mode else "#64748B"))

        for r_idx, lbl in ((5, "57–71"), (6, "89–103")):
            rx = ox + 2 * (tile_w + gap)
            ry = oy + r_idx * (tile_h + gap)
            rect = QRectF(rx, ry, tile_w, tile_h)
            p.setBrush(QBrush(QColor("#0F172A" if self.dark_mode else "#F8FAFC")))
            dash_pen = QPen(QColor("#475569" if self.dark_mode else "#CBD5E1"), 1.0, Qt.PenStyle.DashLine)
            p.setPen(dash_pen)
            p.drawRoundedRect(rect, 4.0, 4.0)
            p.setPen(muted_pen)
            p.setFont(val_font)
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, lbl)

        for r_idx, lbl in ((8, "La–Lu"), (9, "Ac–Lr")):
            rx = ox + 2 * (tile_w + gap)
            ry = oy + r_idx * (tile_h + gap) + fblock_gap
            p.setPen(muted_pen)
            p.setFont(z_font)
            p.drawText(QRectF(rx, ry, tile_w, tile_h), Qt.AlignmentFlag.AlignCenter, lbl)

        key = self.prop["key"]
        is_cat = self.prop["type"] == "categorical"
        for e in self.elements:
            r, col = e["row"], e["col"]
            x0 = ox + col * (tile_w + gap)
            y0 = oy + r * (tile_h + gap) + (fblock_gap if r >= 8 else 0.0)
            rect = QRectF(x0, y0, tile_w, tile_h)
            self._tile_rects[e["z"]] = rect

            bg_hex, fg_hex = self.tile_colors(e, vmin, vmax, sub_active)
            is_sel = e["z"] in selected_set
            is_hov = e["z"] == self.hovered_z

            p.setBrush(QBrush(QColor(bg_hex)))
            if is_hov:
                p.setPen(QPen(QColor("#F8FAFC" if self.dark_mode else "#0F172A"), 2.2))
            elif is_sel:
                p.setPen(QPen(QColor("#2563EB"), 2.2))
            else:
                p.setPen(QPen(QColor("#334155" if self.dark_mode else "#CBD5E1"), 0.8))
            p.drawRoundedRect(rect, 4.5, 4.5)

            if is_sel:
                p.setBrush(QBrush(QColor("#2563EB")))
                p.setPen(QPen(QColor("#FFFFFF"), 1.0))
                p.drawEllipse(QPointF(x0 + tile_w - 5.5, y0 + 5.5), 3.2, 3.2)

            fg_color = QColor(fg_hex)
            p.setPen(QPen(fg_color))

            p.setFont(z_font)
            p.drawText(QRectF(x0 + 3, y0 + 1.5, tile_w - 6, tile_h * 0.30), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, str(e["z"]))

            p.setFont(sym_font)
            p.drawText(QRectF(x0, y0 + tile_h * 0.16, tile_w, tile_h * 0.56), Qt.AlignmentFlag.AlignCenter, e["symbol"])

            raw = e.get(key)
            vtxt = (str(raw)[:6] if is_cat else format_number(raw, self.prop["decimals"])) if raw not in (None, "") else "—"
            p.setFont(val_font)
            fm = QFontMetrics(val_font)
            vtxt = fm.elidedText(vtxt, Qt.TextElideMode.ElideRight, max(12, int(tile_w - 4)))
            p.drawText(QRectF(x0 + 2, y0 + tile_h * 0.68, tile_w - 4, tile_h * 0.30), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, vtxt)

        leg_rect = QRectF(
            ox + 2.2 * (tile_w + gap),
            oy + 2.0,
            9.6 * (tile_w + gap),
            2.65 * (tile_h + gap),
        )
        self._draw_legend(p, leg_rect, vmin, vmax, sub_active)

    def _draw_legend(
        self,
        p: QPainter,
        rect: QRectF,
        vmin: Optional[float],
        vmax: Optional[float],
        sub_active: bool,
    ) -> None:
        text_col = QColor("#F1F5F9" if self.dark_mode else "#0F172A")
        muted_col = QColor("#94A3B8" if self.dark_mode else "#64748B")

        scope = f"Selected ({len(self.selected_zs)})" if sub_active else f"All Elements ({self.prop.get('count', 0)} with data)"
        unit_tag = f" ({self.prop['unit']})" if self.prop.get("unit") else ""
        scale_tag = " · Log10" if self.log_scale and self.prop["type"] == "numeric" else ""
        title = f"{self.prop['short']}{unit_tag} — {scope}{scale_tag}"

        title_font = QFont(self.font().family(), 10, QFont.Weight.DemiBold)
        p.setFont(title_font)
        p.setPen(QPen(text_col))
        p.drawText(QRectF(rect.x(), rect.y(), rect.width(), 22), Qt.AlignmentFlag.AlignCenter, title)

        if self.prop["type"] == "categorical":
            items = list(self._cat_color_map.items())
            cols_n = max(2, min(5, int(rect.width() // 92)))
            cell_w = rect.width() / cols_n
            row_h = 18.0
            start_y = rect.y() + 26.0
            lbl_font = QFont(self.font().family(), 8)
            p.setFont(lbl_font)
            fm = QFontMetrics(lbl_font)
            for idx, (cat, hx) in enumerate(items):
                rr, cc = divmod(idx, cols_n)
                if start_y + (rr + 1) * row_h > rect.bottom():
                    break
                bx = rect.x() + cc * cell_w + 6
                by = start_y + rr * row_h
                p.setBrush(QBrush(QColor(hx)))
                p.setPen(QPen(QColor("#94A3B8"), 0.8))
                p.drawRoundedRect(QRectF(bx, by + 2, 12, 12), 2.5, 2.5)
                p.setPen(QPen(text_col))
                elided = fm.elidedText(cat, Qt.TextElideMode.ElideRight, max(20, int(cell_w - 24)))
                p.drawText(QRectF(bx + 16, by, cell_w - 20, row_h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, elided)
            return

        if vmin is None or vmax is None:
            p.setPen(QPen(muted_col))
            p.drawText(QRectF(rect.x(), rect.y() + 28, rect.width(), 24), Qt.AlignmentFlag.AlignCenter, "No numeric data available for current selection")
            return

        bar_x = rect.x() + 26.0
        bar_w = max(80.0, rect.width() - 52.0)
        bar_y = rect.y() + 30.0
        bar_h = 16.0
        steps = 120
        seg_w = bar_w / steps
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(steps):
            t = i / (steps - 1)
            p.setBrush(QBrush(QColor(interpolate_cmap(self.cmap, t))))
            p.drawRect(QRectF(bar_x + i * seg_w, bar_y, seg_w + 0.8, bar_h))

        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(text_col, 1.0))
        p.drawRect(QRectF(bar_x, bar_y, bar_w, bar_h))

        tick_font = QFont(self.font().family(), 8)
        p.setFont(tick_font)
        for i in range(5):
            f = i / 4.0
            tx = bar_x + f * bar_w
            p.drawLine(QPointF(tx, bar_y), QPointF(tx, bar_y + 4.0))
            p.drawLine(QPointF(tx, bar_y + bar_h), QPointF(tx, bar_y + bar_h - 4.0))
            if self.log_scale and vmin > 0 and vmax > 0:
                val = 10 ** (math.log10(vmin) + f * (math.log10(vmax) - math.log10(vmin)))
            else:
                val = vmin + f * (vmax - vmin)
            p.drawText(QRectF(tx - 36, bar_y + bar_h + 3, 72, 16), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, format_number(val, self.prop["decimals"]))

    def _hit_test(self, pos: QPointF) -> Optional[int]:
        for z, rect in self._tile_rects.items():
            if rect.contains(pos):
                return z
        return None

    def mouseMoveEvent(self, event: Any) -> None:
        z = self._hit_test(event.position())
        if z != self.hovered_z:
            self.hovered_z = z
            self.setCursor(Qt.CursorShape.PointingHandCursor if z is not None else Qt.CursorShape.ArrowCursor)
            self.elementHovered.emit(z)
            self.update()

    def leaveEvent(self, _event: Any) -> None:
        if self.hovered_z is not None:
            self.hovered_z = None
            self.elementHovered.emit(None)
            self.update()

    def mousePressEvent(self, event: Any) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            z = self._hit_test(event.position())
            if z is not None:
                self.elementClicked.emit(z)


class ComparisonBarChart(QWidget):
    """Scroll-friendly, zero-overlap horizontal bar chart with inward ticks."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.items: List[Tuple[int, str, Any]] = []
        self.prop: Dict[str, Any] = {}
        self.cmap: str = "viridis"
        self.log_scale: bool = False
        self.dark_mode: bool = False
        self.cat_colors: Dict[str, str] = {}
        self.setMinimumHeight(180)

    def set_data(
        self,
        items: List[Tuple[int, str, Any]],
        prop: Dict[str, Any],
        cmap: str,
        log_scale: bool,
        dark_mode: bool,
        cat_colors: Dict[str, str],
    ) -> None:
        self.items = items
        self.prop = prop
        self.cmap = cmap
        self.log_scale = log_scale
        self.dark_mode = dark_mode
        self.cat_colors = cat_colors
        row_h = 26
        needed_h = max(180, len(items) * row_h + 44)
        self.setMinimumHeight(needed_h)
        self.update()

    def paintEvent(self, _event: Any) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        w, h = float(self.width()), float(self.height())
        bg = QColor("#1E293B" if self.dark_mode else "#FFFFFF")
        fg = QColor("#F1F5F9" if self.dark_mode else "#0F172A")
        muted = QColor("#94A3B8" if self.dark_mode else "#64748B")
        p.fillRect(self.rect(), bg)

        if not self.items:
            p.setPen(QPen(muted))
            p.drawText(
                QRectF(12, 12, w - 24, h - 24),
                Qt.AlignmentFlag.AlignCenter,
                "Click elements on the periodic table (or pick a Quick Select group)\nto compare them head-to-head here.",
            )
            return

        if self.prop.get("type") == "categorical":
            y = 12.0
            for z, sym, val in self.items:
                vstr = str(val) if val not in (None, "") else "Unknown"
                hx = self.cat_colors.get(vstr, "#64748B")
                p.setPen(QPen(fg))
                p.setFont(QFont(self.font().family(), 9, QFont.Weight.DemiBold))
                p.drawText(QRectF(10, y, 76, 20), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{sym} ({z})")
                pill = QRectF(96, y, min(180.0, w - 110), 20)
                p.setBrush(QBrush(QColor(hx)))
                p.setPen(Qt.PenStyle.NoPen)
                p.drawRoundedRect(pill, 4.0, 4.0)
                p.setPen(QPen(QColor(contrast_text_color(hx))))
                p.drawText(pill, Qt.AlignmentFlag.AlignCenter, vstr)
                y += 26.0
            return

        valid = [(z, sym, float(v)) for z, sym, v in self.items if v is not None]
        if not valid:
            p.setPen(QPen(muted))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No numeric data for selected elements.")
            return

        vals = [v for _, _, v in valid]
        vmin, vmax = compute_scale_bounds(
            vals,
            log_scale=self.log_scale,
            clip_outliers=False,
            symmetric_zero=bool(self.prop.get("signed")) and self.cmap in ("bwr", "coolwarm"),
        )
        if vmin is None or vmax is None:
            p.setPen(QPen(muted))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Values are non-positive (disable Log10).")
            return

        ml, mr, mt, mb = 72.0, 74.0, 12.0, 28.0
        plot_w = max(80.0, w - ml - mr)
        plot_h = max(40.0, h - mt - mb)

        p.setBrush(QBrush(bg))
        p.setPen(QPen(fg, 1.0))
        p.drawRect(QRectF(ml, mt, plot_w, plot_h))

        axis_min = 0.0 if (not self.log_scale and vmin > 0 and not self.prop.get("signed")) else vmin
        axis_max = vmax if vmax != axis_min else axis_min + 1.0

        def x_pos(v: float) -> float:
            if self.log_scale:
                lv = math.log10(max(v, 1e-12))
                lmin, lmax = math.log10(axis_min), math.log10(axis_max)
                f = 0.5 if lmax == lmin else (lv - lmin) / (lmax - lmin)
            else:
                f = (v - axis_min) / (axis_max - axis_min)
            return ml + max(0.0, min(1.0, f)) * plot_w

        zero_x = x_pos(0.0) if (not self.log_scale and axis_min < 0 < axis_max) else ml
        if zero_x > ml:
            p.setPen(QPen(muted, 1.0, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(zero_x, mt), QPointF(zero_x, mt + plot_h))

        slot_h = plot_h / len(valid)
        bar_h = max(10.0, min(18.0, slot_h * 0.65))
        lbl_font = QFont(self.font().family(), 9, QFont.Weight.DemiBold)
        val_font = QFont(self.font().family(), 8)

        for idx, (z, sym, v) in enumerate(valid):
            if self.log_scale and v <= 0:
                continue
            cy = mt + (idx + 0.5) * slot_h
            t = normalize_value(v, vmin, vmax, log_scale=self.log_scale)
            col_hex = interpolate_cmap(self.cmap, 0.5 if t is None else t)
            vx = x_pos(v)
            bx0, bx1 = (zero_x, vx) if vx >= zero_x else (vx, zero_x)

            p.setBrush(QBrush(QColor(col_hex)))
            p.setPen(QPen(fg, 0.6))
            p.drawRoundedRect(QRectF(bx0, cy - bar_h / 2, max(2.0, bx1 - bx0), bar_h), 3.0, 3.0)

            p.setPen(QPen(fg))
            p.setFont(lbl_font)
            p.drawText(QRectF(4, cy - 10, ml - 10, 20), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, f"{sym} ({z})")
            p.setFont(val_font)
            p.drawText(QRectF(ml + plot_w + 6, cy - 10, mr - 8, 20), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, format_number(v, self.prop["decimals"]))

        p.setPen(QPen(fg, 1.0))
        p.setFont(QFont(self.font().family(), 8))
        for i in range(5):
            f = i / 4.0
            tx = ml + f * plot_w
            p.drawLine(QPointF(tx, mt), QPointF(tx, mt + 4.0))
            p.drawLine(QPointF(tx, mt + plot_h), QPointF(tx, mt + plot_h - 4.0))
            if self.log_scale:
                tv = 10 ** (math.log10(axis_min) + f * (math.log10(axis_max) - math.log10(axis_min)))
            else:
                tv = axis_min + f * (axis_max - axis_min)
            p.drawText(QRectF(tx - 34, mt + plot_h + 4, 68, 18), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, format_number(tv, self.prop["decimals"]))
