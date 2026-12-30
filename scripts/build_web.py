#!/usr/bin/env python3
"""
Build the static GitHub Pages bundle for PeriLens (`site/index.html` + `site/favicon.svg`),
or compact staged web assets for desktop packages (`--compact-dir <dir>`).

Uses the exact same `build_app_html()` output as the desktop app so web and offline
builds stay 100% identical with zero code duplication.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


def compact_css(css: str) -> str:
    """Zero-dependency whitespace & comment compaction for CSS."""
    s = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    s = re.sub(r"\s*([{:;,}])\s*", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def compact_js(js: str) -> str:
    """Zero-dependency line-level compaction for JS (safe for URLs and regexes)."""
    lines = []
    for ln in js.splitlines():
        st = ln.strip()
        if not st or st.startswith("//"):
            continue
        lines.append(st)
    return "\n".join(lines)


def compact_html_shell(html: str) -> str:
    """Strip HTML comments and leading/trailing whitespace outside <style>/<script>."""
    parts = re.split(r"(<script>.*?</script>|<style>.*?</style>)", html, flags=re.S)
    for i in range(0, len(parts), 2):
        p = re.sub(r"<!--.*?-->", "", parts[i], flags=re.S)
        p = "\n".join(ln.strip() for ln in p.splitlines() if ln.strip())
        parts[i] = p
    return "\n".join(parts)


def compact_bundle(html: str) -> str:
    """Compact an assembled single-file HTML bundle (<style>, <script>, and HTML markup)."""
    html = re.sub(
        r"<style>(.*?)</style>",
        lambda m: f"<style>{compact_css(m.group(1))}</style>",
        html,
        count=1,
        flags=re.S,
    )
    html = re.sub(
        r"<script>(.*?)</script>",
        lambda m: "<script>\n" + compact_js(m.group(1)) + "\n</script>",
        html,
        count=1,
        flags=re.S,
    )
    return compact_html_shell(html)


def compact_web_dir(src_dir: Path, dst_dir: Path | None = None) -> Path:
    """Compact web assets (`index.html`, `style.css`, `diagrams.js`, `app.js`) into dst_dir (or in-place)."""
    target = dst_dir if dst_dir is not None else src_dir
    target.mkdir(parents=True, exist_ok=True)
    transforms = {
        "index.html": compact_html_shell,
        "style.css": compact_css,
        "diagrams.js": compact_js,
        "app.js": compact_js,
    }
    for name, fn in transforms.items():
        src_file = src_dir / name
        if src_file.is_file():
            (target / name).write_text(fn(src_file.read_text(encoding="utf-8")), encoding="utf-8")
    return target


def build_site() -> None:
    from perilens.webview_app import build_app_html

    out_dir = ROOT / "site"
    out_dir.mkdir(parents=True, exist_ok=True)

    html = build_app_html(theme_override="auto")
    head_inject = (
        '  <link rel="icon" type="image/svg+xml" href="favicon.svg" />\n'
        '  <meta name="description" content="PeriLens — Lightweight Periodic Table & Solid-State Property Visualizer (118 elements, 82+ property groups, 15 interactive Explore models)" />\n'
        "</head>"
    )
    html = html.replace("</head>", head_inject, 1)
    html = compact_bundle(html)

    index_path = out_dir / "index.html"
    index_path.write_text(html, encoding="utf-8")
    shutil.copy2(ROOT / "assets" / "logo.svg", out_dir / "favicon.svg")

    print(f"Built GitHub Pages site in {out_dir}")
    print(f"  index.html:  {index_path.stat().st_size:,} bytes")
    print(f"  favicon.svg: {(out_dir / 'favicon.svg').stat().st_size:,} bytes")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build PeriLens static web bundle or compact desktop web assets.")
    parser.add_argument(
        "--compact-dir",
        type=Path,
        default=None,
        help="Compact staged web assets in-place inside this directory and exit",
    )
    args = parser.parse_args()

    if args.compact_dir is not None:
        compact_web_dir(args.compact_dir)
        return

    build_site()


if __name__ == "__main__":
    main()
