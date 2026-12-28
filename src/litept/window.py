"""Main LitePT application window."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QCompleter,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSplitter,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from litept import APP_TITLE, __version__
from litept.data import COLORMAP_STOPS, PRESET_GROUPS, export_selection_csv, format_number
from litept.theme import DARK_QSS, LIGHT_QSS, detect_system_dark_mode
from litept.widgets import ComparisonBarChart, NumericTableItem, PeriodicTableWidget


class LitePTWindow(QMainWindow):
    def __init__(
        self,
        app: QApplication,
        elements: List[Dict[str, Any]],
        properties: List[Dict[str, Any]],
        icon: QIcon,
        initial_theme: str = "Auto",
    ) -> None:
        super().__init__()
        self._app = app
        self.elements = elements
        self.by_z = {e["z"]: e for e in elements}
        self.properties = properties
        self.prop_by_label = {p["label"]: p for p in properties}
        self.prop_by_key = {p["key"]: p for p in properties}

        self.selected_zs: List[int] = []
        self.inspected_z: int = 26  # Fe default
        self.theme_mode: str = initial_theme if initial_theme in ("Auto", "Light", "Dark") else "Auto"
        self.dark_mode: bool = self._resolve_dark_mode()

        self.setWindowTitle(APP_TITLE)
        self.setWindowIcon(icon)
        self.resize(1340, 860)
        self.setMinimumSize(1040, 700)

        self._build_ui()
        self._apply_theme()
        self._redraw_all()

        hints = app.styleHints()
        if hasattr(hints, "colorSchemeChanged"):
            hints.colorSchemeChanged.connect(self._on_system_theme_changed)

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 6)
        root.setSpacing(8)

        # 1. Top Control Card
        ctrl_card = QFrame()
        ctrl_card.setObjectName("ToolbarCard")
        ctrl = QHBoxLayout(ctrl_card)
        ctrl.setContentsMargins(10, 8, 10, 8)
        ctrl.setSpacing(8)

        lbl_prop = QLabel("Property:")
        lbl_prop.setStyleSheet("font-weight: 600; background: transparent;")
        ctrl.addWidget(lbl_prop)

        self.prop_combo = QComboBox()
        self.prop_combo.setEditable(True)
        self.prop_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.prop_combo.addItems([p["label"] for p in self.properties])
        self.prop_combo.setMinimumWidth(290)
        completer = QCompleter([p["label"] for p in self.properties], self)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.prop_combo.setCompleter(completer)
        for pref in ("cohesive_energy", "en_pauling"):
            if pref in self.prop_by_key:
                self.prop_combo.setCurrentText(self.prop_by_key[pref]["label"])
                break
        self.prop_combo.currentTextChanged.connect(self._on_property_changed)
        ctrl.addWidget(self.prop_combo, 1)

        lbl_cmap = QLabel("Colormap:")
        lbl_cmap.setStyleSheet("background: transparent;")
        ctrl.addWidget(lbl_cmap)

        self.cmap_combo = QComboBox()
        self.cmap_combo.addItems(list(COLORMAP_STOPS.keys()))
        self.cmap_combo.setCurrentText("plasma")
        self.cmap_combo.currentTextChanged.connect(lambda _: self._redraw_all())
        ctrl.addWidget(self.cmap_combo)

        self.log_chk = QCheckBox("Log10")
        self.log_chk.setStyleSheet("background: transparent;")
        self.log_chk.toggled.connect(lambda _: self._redraw_all())
        ctrl.addWidget(self.log_chk)

        self.clip_chk = QCheckBox("Clip 2–98%")
        self.clip_chk.setStyleSheet("background: transparent;")
        self.clip_chk.toggled.connect(lambda _: self._redraw_all())
        ctrl.addWidget(self.clip_chk)

        self.bulk_radio = QRadioButton("Bulk (All)")
        self.bulk_radio.setChecked(True)
        self.bulk_radio.setStyleSheet("background: transparent; font-weight: 500;")
        self.bulk_radio.toggled.connect(lambda _: self._redraw_all())
        ctrl.addWidget(self.bulk_radio)

        self.subset_radio = QRadioButton("Compare Selected")
        self.subset_radio.setStyleSheet("background: transparent; font-weight: 500;")
        ctrl.addWidget(self.subset_radio)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Find element (Fe, 26...)")
        self.search_edit.setFixedWidth(150)
        self.search_edit.returnPressed.connect(self._on_search_element)
        ctrl.addWidget(self.search_edit)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Auto", "Light", "Dark"])
        self.theme_combo.setCurrentText(self.theme_mode)
        self.theme_combo.setToolTip("Theme: Auto follows system Light/Dark setting live")
        self.theme_combo.setFixedWidth(74)
        self.theme_combo.currentTextChanged.connect(self._on_theme_mode_changed)
        ctrl.addWidget(self.theme_combo)

        root.addWidget(ctrl_card)

        # 2. Quick-Select Preset Chips
        preset_card = QFrame()
        preset_card.setObjectName("PresetBar")
        pbar = QHBoxLayout(preset_card)
        pbar.setContentsMargins(10, 5, 10, 5)
        pbar.setSpacing(5)

        lbl_qs = QLabel("Quick Select:")
        lbl_qs.setStyleSheet("font-weight: 600; color: #64748B; background: transparent;")
        pbar.addWidget(lbl_qs)

        for pname in PRESET_GROUPS:
            btn = QPushButton(pname)
            btn.setObjectName("ChipBtn")
            btn.clicked.connect(lambda _c, n=pname: self._apply_preset(n))
            pbar.addWidget(btn)

        clr_btn = QPushButton("Clear")
        clr_btn.setObjectName("ChipBtn")
        clr_btn.clicked.connect(self._clear_selection)
        pbar.addWidget(clr_btn)

        pbar.addStretch(1)
        self.sel_badge = QLabel("Selected: 0")
        self.sel_badge.setStyleSheet("font-weight: 600; color: #2563EB; background: transparent;")
        pbar.addWidget(self.sel_badge)
        root.addWidget(preset_card)

        # 3. Main Vertical Splitter
        vsplit = QSplitter(Qt.Orientation.Vertical)
        root.addWidget(vsplit, 1)

        self.table_widget = PeriodicTableWidget(self.elements)
        self.table_widget.elementHovered.connect(self._on_element_hovered)
        self.table_widget.elementClicked.connect(self._on_element_clicked)
        vsplit.addWidget(self.table_widget)

        hsplit = QSplitter(Qt.Orientation.Horizontal)
        vsplit.addWidget(hsplit)
        vsplit.setSizes([470, 300])

        # Bottom-Left: Scrollable Bar Chart
        chart_container = QFrame()
        chart_container.setObjectName("ToolbarCard")
        chart_vbox = QVBoxLayout(chart_container)
        chart_vbox.setContentsMargins(10, 8, 10, 8)
        chart_vbox.setSpacing(6)

        chdr = QHBoxLayout()
        self.chart_title = QLabel("Selected Elements Comparison")
        self.chart_title.setStyleSheet("font-weight: 600; background: transparent;")
        chdr.addWidget(self.chart_title)
        chdr.addStretch(1)
        self.sort_val_radio = QRadioButton("Sort: Value")
        self.sort_val_radio.setChecked(True)
        self.sort_val_radio.setStyleSheet("background: transparent;")
        self.sort_val_radio.toggled.connect(lambda _: self._update_bar_chart())
        chdr.addWidget(self.sort_val_radio)
        self.sort_z_radio = QRadioButton("Sort: Z")
        self.sort_z_radio.setStyleSheet("background: transparent;")
        chdr.addWidget(self.sort_z_radio)
        chart_vbox.addLayout(chdr)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.bar_chart = ComparisonBarChart()
        scroll.setWidget(self.bar_chart)
        chart_vbox.addWidget(scroll, 1)
        hsplit.addWidget(chart_container)

        # Bottom-Right: Tabs
        self.tabs = QTabWidget()
        hsplit.addWidget(self.tabs)
        hsplit.setSizes([560, 720])

        # Tab 1: Comparison Table
        tbl_tab = QWidget()
        tbl_lay = QVBoxLayout(tbl_tab)
        tbl_lay.setContentsMargins(8, 8, 8, 8)
        tbl_lay.setSpacing(6)

        tbar = QHBoxLayout()
        copy_btn = QPushButton("Copy CSV")
        copy_btn.clicked.connect(self._copy_csv)
        tbar.addWidget(copy_btn)
        exp_btn = QPushButton("Export CSV...")
        exp_btn.clicked.connect(self._export_csv)
        tbar.addWidget(exp_btn)
        tbar.addStretch(1)
        hint_lbl = QLabel(f"{len(self.properties)} properties loaded · Click headers to sort")
        hint_lbl.setStyleSheet("color: #64748B; font-size: 11px; background: transparent;")
        tbar.addWidget(hint_lbl)
        tbl_lay.addLayout(tbar)

        self.comp_table = QTableWidget()
        self.comp_table.setAlternatingRowColors(True)
        self.comp_table.setSortingEnabled(True)
        self.comp_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.comp_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.comp_table.verticalHeader().setVisible(False)
        self.comp_table.verticalHeader().setDefaultSectionSize(28)
        self.comp_table.horizontalHeader().setStretchLastSection(False)
        self.comp_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        tbl_lay.addWidget(self.comp_table, 1)
        self.tabs.addTab(tbl_tab, "Comparison Table")

        # Tab 2: Element Inspector
        insp_tab = QWidget()
        insp_lay = QVBoxLayout(insp_tab)
        insp_lay.setContentsMargins(8, 8, 8, 8)
        insp_lay.setSpacing(6)

        ihdr = QHBoxLayout()
        self.insp_title = QLabel("Iron (Fe, Z=26)")
        self.insp_title.setStyleSheet("font-weight: 700; font-size: 13px; background: transparent;")
        ihdr.addWidget(self.insp_title)
        ihdr.addStretch(1)
        self.insp_filter = QLineEdit()
        self.insp_filter.setPlaceholderText("Filter properties...")
        self.insp_filter.setFixedWidth(180)
        self.insp_filter.textChanged.connect(lambda _: self._update_inspector(self.inspected_z))
        ihdr.addWidget(self.insp_filter)
        insp_lay.addLayout(ihdr)

        self.insp_table = QTableWidget(0, 3)
        self.insp_table.setHorizontalHeaderLabels(["Category", "Property", "Value"])
        self.insp_table.setAlternatingRowColors(True)
        self.insp_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.insp_table.verticalHeader().setVisible(False)
        self.insp_table.verticalHeader().setDefaultSectionSize(26)
        self.insp_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.insp_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.insp_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        insp_lay.addWidget(self.insp_table, 1)
        self.tabs.addTab(insp_tab, "Element Inspector")

        # 4. Status Bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage(f"LitePT v{__version__} · {len(self.elements)} elements · {len(self.properties)} properties")

    # ---- Dynamic Theme Handling -----------------------------------------

    def _resolve_dark_mode(self) -> bool:
        if self.theme_mode == "Dark":
            return True
        if self.theme_mode == "Light":
            return False
        return detect_system_dark_mode(self._app)

    def _apply_theme(self) -> None:
        self.dark_mode = self._resolve_dark_mode()
        self.setStyleSheet(DARK_QSS if self.dark_mode else LIGHT_QSS)

    def _on_theme_mode_changed(self, mode: str) -> None:
        self.theme_mode = mode
        self._apply_theme()
        self._redraw_all()

    def _on_system_theme_changed(self, _scheme: Any = None) -> None:
        if self.theme_mode == "Auto":
            new_dark = detect_system_dark_mode(self._app)
            if new_dark != self.dark_mode:
                self._apply_theme()
                self._redraw_all()

    def changeEvent(self, event: Any) -> None:
        super().changeEvent(event)
        if getattr(self, "theme_mode", None) == "Auto" and event.type() in (
            QEvent.Type.PaletteChange,
            QEvent.Type.ApplicationPaletteChange,
            QEvent.Type.StyleChange,
        ):
            new_dark = detect_system_dark_mode(self._app)
            if new_dark != self.dark_mode:
                self._apply_theme()
                self._redraw_all()

    # ---- State & Events -------------------------------------------------

    def _current_prop(self) -> Dict[str, Any]:
        txt = self.prop_combo.currentText()
        return self.prop_by_label.get(txt, self.properties[0])

    def _on_property_changed(self, text: str) -> None:
        if text not in self.prop_by_label:
            return
        prop = self.prop_by_label[text]
        if prop["signed"]:
            self.cmap_combo.setCurrentText("bwr")
        elif self.cmap_combo.currentText() == "bwr":
            self.cmap_combo.setCurrentText(prop["default_cmap"])
        self._redraw_all()

    def _apply_preset(self, pname: str) -> None:
        self.selected_zs = [z for z in PRESET_GROUPS[pname] if z in self.by_z]
        if self.selected_zs:
            self.inspected_z = self.selected_zs[0]
            self.subset_radio.setChecked(True)
        self._redraw_all()

    def _clear_selection(self) -> None:
        self.selected_zs.clear()
        self.bulk_radio.setChecked(True)
        self._redraw_all()

    def _on_search_element(self) -> None:
        q = self.search_edit.text().strip().lower()
        if not q:
            return
        match = None
        if q.isdigit():
            match = self.by_z.get(int(q))
        else:
            for e in self.elements:
                if e["symbol"].lower() == q or e["name"].lower() == q:
                    match = e
                    break
            if match is None:
                for e in self.elements:
                    if e["name"].lower().startswith(q):
                        match = e
                        break
        if match:
            self._on_element_clicked(match["z"])
            self.search_edit.clear()
        else:
            self.status.showMessage(f"No element matching '{q}'")

    def _on_element_hovered(self, z: Optional[int]) -> None:
        if z is None:
            self._update_inspector(self.inspected_z)
            return
        e = self.by_z[z]
        prop = self._current_prop()
        val = e.get(prop["key"])
        vstr = format_number(val, prop["decimals"])
        unit = f" {prop['unit']}" if prop["unit"] and val is not None else ""
        cryst = e.get("lattice_structure") or "—"
        self.status.showMessage(
            f"Z={z} {e['symbol']} ({e['name']}) · {e.get('category', '')} · {prop['short']}: {vstr}{unit} · Lattice: {cryst}"
        )
        self._update_inspector(z)

    def _on_element_clicked(self, z: int) -> None:
        if z in self.selected_zs:
            self.selected_zs.remove(z)
        else:
            self.selected_zs.append(z)
        self.inspected_z = z
        self._redraw_all()

    # ---- Redraw Pipeline ------------------------------------------------

    def _redraw_all(self) -> None:
        prop = self._current_prop()
        n = len(self.selected_zs)
        mode_txt = "Subset Rescaled" if (self.subset_radio.isChecked() and n > 0) else "Bulk (All)"
        self.sel_badge.setText(f"Selected: {n}  ({mode_txt})")

        self.table_widget.set_state(
            prop=prop,
            cmap=self.cmap_combo.currentText(),
            log_scale=self.log_chk.isChecked(),
            clip_outliers=self.clip_chk.isChecked(),
            subset_mode=self.subset_radio.isChecked(),
            selected_zs=self.selected_zs,
            dark_mode=self.dark_mode,
        )
        self._update_bar_chart()
        self._update_comparison_table()
        self._update_inspector(self.inspected_z)

    def _update_bar_chart(self) -> None:
        prop = self._current_prop()
        unit_str = f" ({prop['unit']})" if prop["unit"] else ""
        self.chart_title.setText(f"{prop['short']}{unit_str} — Selected Elements")
        key = prop["key"]

        items = [(z, self.by_z[z]["symbol"], self.by_z[z].get(key)) for z in self.selected_zs]
        if prop["type"] == "numeric" and self.sort_val_radio.isChecked():
            items.sort(key=lambda x: (-1 if x[2] is None else 0, -(float(x[2]) if x[2] is not None else 0.0)))
        else:
            items.sort(key=lambda x: x[0])

        self.bar_chart.set_data(
            items=items,
            prop=prop,
            cmap=self.cmap_combo.currentText(),
            log_scale=self.log_chk.isChecked(),
            dark_mode=self.dark_mode,
            cat_colors=self.table_widget._cat_color_map,
        )

    def _update_comparison_table(self) -> None:
        prop = self._current_prop()
        default_keys = [
            "cohesive_energy", "bulk_modulus", "work_function", "lattice_structure",
            "lattice_constant", "density", "melting_point", "thermal_conductivity",
            "en_pauling", "covalent_radius_pyykko", "ie_1", "electron_affinity",
        ]
        col_keys = [prop["key"]] + [k for k in default_keys if k in self.prop_by_key and k != prop["key"]]

        headers = ["El", "Z"] + [
            f"{self.prop_by_key[k]['short']}" + (f" ({self.prop_by_key[k]['unit']})" if self.prop_by_key[k]["unit"] else "")
            for k in col_keys
        ]

        self.comp_table.setSortingEnabled(False)
        self.comp_table.clear()
        self.comp_table.setColumnCount(len(headers))
        self.comp_table.setHorizontalHeaderLabels(headers)
        self.comp_table.setRowCount(len(self.selected_zs))

        for r_idx, z in enumerate(sorted(self.selected_zs)):
            e = self.by_z[z]
            sym_item = NumericTableItem(e["symbol"], e["symbol"])
            sym_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.comp_table.setItem(r_idx, 0, sym_item)

            z_item = NumericTableItem(str(z), z)
            z_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.comp_table.setItem(r_idx, 1, z_item)

            for c_idx, k in enumerate(col_keys, start=2):
                pdef = self.prop_by_key[k]
                raw = e.get(k)
                txt = format_number(raw, pdef["decimals"])
                item = NumericTableItem(txt, raw if raw not in (None, "") else None)
                align = Qt.AlignmentFlag.AlignCenter if pdef["type"] == "categorical" else (Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                item.setTextAlignment(align)
                self.comp_table.setItem(r_idx, c_idx, item)

        self.comp_table.resizeColumnsToContents()
        for c_idx in range(len(headers)):
            self.comp_table.setColumnWidth(c_idx, max(self.comp_table.columnWidth(c_idx) + 14, 52))
        self.comp_table.setSortingEnabled(True)

    def _update_inspector(self, z: int) -> None:
        e = self.by_z[z]
        self.insp_title.setText(f"{e['name']} ({e['symbol']}, Z = {z}) — {e.get('category', '')}")
        filt = self.insp_filter.text().strip().lower()

        rows_data: List[Tuple[str, str, str]] = []
        for p in self.properties:
            if filt and filt not in p["short"].lower() and filt not in p["group"].lower() and filt not in p["key"].lower():
                continue
            val = e.get(p["key"])
            vstr = format_number(val, p["decimals"])
            if p["unit"] and val not in (None, ""):
                vstr = f"{vstr} {p['unit']}"
            rows_data.append((p["group"], p["short"], vstr))

        self.insp_table.setRowCount(len(rows_data))
        for idx, (grp, name, vstr) in enumerate(rows_data):
            self.insp_table.setItem(idx, 0, QTableWidgetItem(grp))
            self.insp_table.setItem(idx, 1, QTableWidgetItem(name))
            val_item = QTableWidgetItem(vstr)
            val_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.insp_table.setItem(idx, 2, val_item)

    def _copy_csv(self) -> None:
        if not self.selected_zs:
            self.status.showMessage("Select at least one element to copy CSV.")
            return
        data = export_selection_csv(self.selected_zs, self.by_z, self.properties)
        QApplication.clipboard().setText(data)
        self.status.showMessage(f"Copied CSV ({len(self.selected_zs)} elements × {len(self.properties)} properties) to clipboard.")

    def _export_csv(self) -> None:
        if not self.selected_zs:
            QMessageBox.information(self, "Export CSV", "Select at least one element first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Comparison CSV", "litept_comparison.csv", "CSV Files (*.csv)")
        if path:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(export_selection_csv(self.selected_zs, self.by_z, self.properties))
            self.status.showMessage(f"Exported CSV to {path}")
