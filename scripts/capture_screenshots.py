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
            "dark-mode.png",
            {
                "themeMode": "dark",
                "property": "cohesive_energy",
                "colormap": "plasma",
                "useColor": True,
                "useSize": False,
                "scopeMode": "bulk",
                "selectedZs": PRESET_GROUPS["3d TM"],
                "inspectedZ": 21,
                "activeTab": "inspector",
                "dockPosition": "bottom",
                "splitOpen": True,
                "splitTab": "plots",
                "plotMode": "bar",
            },
        ),
        (
            "light-mode.png",
            {
                "themeMode": "light",
                "property": "ionic_radius",
                "colormap": "viridis",
                "useColor": False,
                "useSize": True,
                "sizeShape": "sphere",
                "scopeMode": "bulk",
                "selectedZs": PRESET_GROUPS["3d TM"],
                "inspectedZ": 26,
                "activeTab": "inspector",
                "dockPosition": "bottom",
                "splitOpen": True,
                "splitTab": "plots",
                "plotMode": "scatter",
            },
        ),
        (
            "spacegroup-mode.png",
            {
                "themeMode": "dark",
                "property": "space_group",
                "colormap": "viridis",
                "useColor": True,
                "useSize": False,
                "scopeMode": "bulk",
                "selectedZs": [26, 27, 28, 29, 47, 74, 79],
                "inspectedZ": 26,
                "dockPosition": "bottom",
            },
        ),
    ]

    with tempfile.TemporaryDirectory() as td:
        for filename, cfg in configs:
            html = build_app_html(settings_override=cfg)
            html_file = Path(td) / f"{filename}.html"
            html_file.write_text(html, encoding="utf-8")
            dest = out_dir / filename
            subprocess.run(
                [
                    browser,
                    "--headless=new",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    "--window-size=1360,880",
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
