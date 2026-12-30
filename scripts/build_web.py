#!/usr/bin/env python3
"""
Build the static GitHub Pages bundle for LitePT (`site/index.html` + `site/favicon.svg`).
Uses the exact same `build_app_html()` output as the desktop app so web and offline
builds stay 100% identical with zero code duplication.
"""

from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from litept.webview_app import build_app_html  # noqa: E402


def _compact_bundle(html: str) -> str:
    """Zero-dependency whitespace & comment compaction for the static web bundle."""
    # Compact <style> block
    def _min_css(m: re.Match[str]) -> str:
        s = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
        s = re.sub(r"\s*([{:;,}])\s*", r"\1", s)
        s = re.sub(r"\s+", " ", s).strip()
        return f"<style>{s}</style>"

    html = re.sub(r"<style>(.*?)</style>", _min_css, html, count=1, flags=re.S)

    # Compact JS inside <script> (strip leading indent and full-line // comments only — safe for URLs/regexes)
    def _min_js(m: re.Match[str]) -> str:
        lines = []
        for ln in m.group(1).splitlines():
            st = ln.strip()
            if not st or st.startswith("//"):
                continue
            lines.append(st)
        return "<script>\n" + "\n".join(lines) + "\n</script>"

    html = re.sub(r"<script>(.*?)</script>", _min_js, html, count=1, flags=re.S)

    # Strip HTML comments outside <script>/<style>
    parts = re.split(r"(<script>.*?</script>|<style>.*?</style>)", html, flags=re.S)
    for i in range(0, len(parts), 2):
        p = re.sub(r"<!--.*?-->", "", parts[i], flags=re.S)
        p = "\n".join(ln.strip() for ln in p.splitlines() if ln.strip())
        parts[i] = p
    return "\n".join(parts)


def main() -> None:
    out_dir = ROOT / "site"
    out_dir.mkdir(parents=True, exist_ok=True)

    html = build_app_html(theme_override="auto")
    # Add favicon + social meta tags for web hosting
    head_inject = (
        '  <link rel="icon" type="image/svg+xml" href="favicon.svg" />\n'
        '  <meta name="description" content="LitePT — Lightweight Periodic Table & Solid-State Property Visualizer (118 elements, 67+ properties, interactive heatmaps & proportional balls)" />\n'
        "</head>"
    )
    html = html.replace("</head>", head_inject, 1)
    html = _compact_bundle(html)

    index_path = out_dir / "index.html"
    index_path.write_text(html, encoding="utf-8")
    shutil.copy2(ROOT / "assets" / "logo.svg", out_dir / "favicon.svg")

    print(f"Built GitHub Pages site in {out_dir}")
    print(f"  index.html:  {index_path.stat().st_size:,} bytes")
    print(f"  favicon.svg: {(out_dir / 'favicon.svg').stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
