#!/usr/bin/env python3
"""
Build the static GitHub Pages bundle for LitePT (`site/index.html` + `site/favicon.svg`).
Uses the exact same `build_app_html()` output as the desktop app so web and offline
builds stay 100% identical with zero code duplication.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from litept.webview_app import build_app_html  # noqa: E402


def main() -> None:
    out_dir = ROOT / "site"
    out_dir.mkdir(parents=True, exist_ok=True)

    html = build_app_html()
    # Add favicon + social meta tags for web hosting
    head_inject = (
        '  <link rel="icon" type="image/svg+xml" href="favicon.svg" />\n'
        '  <meta name="description" content="LitePT — Lightweight Periodic Table & Solid-State Property Visualizer (118 elements, 64+ properties, interactive heatmaps & proportional balls)" />\n'
        "</head>"
    )
    html = html.replace("</head>", head_inject, 1)

    index_path = out_dir / "index.html"
    index_path.write_text(html, encoding="utf-8")
    shutil.copy2(ROOT / "assets" / "logo.svg", out_dir / "favicon.svg")

    print(f"Built GitHub Pages site in {out_dir}")
    print(f"  index.html:  {index_path.stat().st_size:,} bytes")
    print(f"  favicon.svg: {(out_dir / 'favicon.svg').stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
