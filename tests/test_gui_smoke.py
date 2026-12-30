"""Smoke tests for LitePT settings persistence, WebView HTML bundle, and native backend."""

from __future__ import annotations

from pathlib import Path

from litept.settings import DEFAULT_SETTINGS, load_settings, save_settings
from litept.webview_app import build_app_html, verify_native_backend


def test_settings_persistence_roundtrip(tmp_path: Path) -> None:
    cfg_file = tmp_path / "settings.json"
    initial = load_settings(cfg_file)
    assert initial["colormap"] == DEFAULT_SETTINGS["colormap"]

    save_settings(
        {
            "property": "space_group",
            "colormap": "cividis",
            "vizMode": "balls",
            "selectedZs": [26, 29, 79],
            "themeMode": "dark",
        },
        cfg_file,
    )
    loaded = load_settings(cfg_file)
    assert loaded["property"] == "space_group"
    assert loaded["colormap"] == "cividis"
    assert loaded["vizMode"] == "balls"
    assert loaded["selectedZs"] == [26, 29, 79]
    assert loaded["themeMode"] == "dark"


def test_html_bundle_contains_ui_and_data() -> None:
    html = build_app_html(theme_override="dark")
    assert "window.__LITEPT_BOOTSTRAP__" in html
    assert "Fm-3m (225)" in html
    assert "Data Sources &amp; References" in html
    assert "quick-viz-btn" in html
    assert "panel-toggle-btn" in html
    assert "size-shape-select" in html
    assert "LitePTDiagrams" in html
    assert "dock-splitter" in html
    assert "cols-modal" in html


def test_native_webview_backend_available() -> None:
    info = verify_native_backend()
    assert info and len(info) > 3
