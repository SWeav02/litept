"""Smoke tests for PeriLens settings persistence, WebView HTML bundle, and native backend."""

from __future__ import annotations

from pathlib import Path

from perilens.settings import DEFAULT_SETTINGS, load_settings, save_settings
from perilens.webview_app import build_app_html, verify_native_backend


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
    assert "window.__PERILENS_BOOTSTRAP__" in html
    assert "Fm-3m (225)" in html
    assert "Data Sources &amp; References" in html
    assert "quick-viz-btn" in html
    assert "panel-toggle-btn" in html
    assert "size-shape-select" in html
    assert "PeriLensDiagrams" in html
    assert "dock-splitter" in html
    assert "cols-modal" in html
    for fn in (
        "renderPowderXRD",
        "renderXraySpectrum",
        "renderEmissionSpectrum",
        "renderNMRReference",
        "renderNuclearView",
        "renderAshbyMap",
        "renderGalvanicMatrix",
        "renderAbundanceProfile",
        "renderDosageWindow",
    ):
        assert fn in html, f"Missing diagram renderer in bundle: {fn}"


def test_all_properties_have_help_descriptions() -> None:
    import re
    from perilens.data import load_element_database

    _, properties = load_element_database()
    app_js = (Path(__file__).resolve().parent.parent / "src" / "perilens" / "web" / "app.js").read_text(encoding="utf-8")
    m = re.search(r"const PROP_DESCRIPTIONS = \{(.*?)\n  \};", app_js, re.S)
    assert m, "PROP_DESCRIPTIONS block not found in app.js"
    descs = dict(re.findall(r'^\s+([a-z0-9_]+):\s*"([^"]*)"', m.group(1), re.M))
    missing = [p["key"] for p in properties if p["key"] not in descs]
    assert not missing, f"Properties missing help descriptions: {missing}"


def test_native_webview_backend_available() -> None:
    info = verify_native_backend()
    assert info and len(info) > 3
