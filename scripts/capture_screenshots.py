#!/usr/bin/env python3
"""
Capture authentic, high-resolution screenshots of LitePT's WebView UI using
headless Chromium/Chrome (no display server required).

Usage:
    PYTHONPATH=src python3 scripts/capture_screenshots.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from litept.data import PRESET_GROUPS  # noqa: E402
from litept.webview_app import build_app_html  # noqa: E402


def _find_browser() -> str:
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("No Chromium/Chrome binary found for headless screenshot capture.")


def capture(out_dir: Path) -> None:
    browser = _find_browser()
    out_dir.mkdir(parents=True, exist_ok=True)

    configs = [
        (
            "full-table.png",
            {
                "themeMode": "dark",
                "property": "covalent_radius",
                "colormap": "viridis",
                "useColor": True,
                "useSize": False,
                "scopeMode": "bulk",
                "selectedZs": [],
                "inspectedZ": 26,
                "panelOpen": False,
                "splitOpen": False,
            },
        ),
        (
            "panel-mode.png",
            {
                "themeMode": "dark",
                "property": "cohesive_energy",
                "colormap": "plasma",
                "useColor": True,
                "useSize": False,
                "scopeMode": "bulk",
                "selectedZs": PRESET_GROUPS["3d TM"],
                "inspectedZ": 26,
                "panelOpen": True,
                "dockPosition": "right",
                "panelSize": 430,
                "splitOpen": False,
                "activeTab": "plots",
                "plotMode": "scatter",
                "scatterY": "phase_temp",
                "scatterScope": "all",
                "scatterLabels": "selected",
                "scatterColor": "family",
            },
        ),
    ]

    with tempfile.TemporaryDirectory() as td:
        for filename, cfg in configs:
            html = build_app_html(settings_override=cfg)
            html_file = Path(td) / f"{filename}.html"
            html_file.write_text(html, encoding="utf-8")
            dest = out_dir / filename
            win_size = "1480,880" if cfg.get("dockPosition") in ("left", "right") else "1360,880"
            subprocess.run(
                [
                    browser,
                    "--headless=new",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    f"--window-size={win_size}",
                    f"--screenshot={dest}",
                    f"file://{html_file}",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            print(f"Saved {dest} ({dest.stat().st_size:,} bytes)")


if __name__ == "__main__":
    capture(ROOT / "assets" / "screenshots")
