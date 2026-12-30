"""Command-line entry point and headless self-test runner for PeriLens."""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path
from typing import Optional, Sequence

from perilens import APP_ID, APP_NAME, __version__
from perilens.data import load_element_database, load_embedded_payload
from perilens.settings import load_settings, save_settings
from perilens.webview_app import build_app_html, launch_app, verify_native_backend


def _run_self_test() -> int:
    """Verify embedded dataset, structural properties, settings persistence, HTML bundle, and WebView bindings."""
    elements, properties = load_element_database()
    assert len(elements) == 118, f"Expected 118 elements, got {len(elements)}"
    assert len(properties) >= 50, f"Expected >= 50 consolidated properties, got {len(properties)}"

    prop_keys = {p["key"] for p in properties}
    for required in ("ionic_radius", "electronegativity", "cohesive_energy", "space_group", "crystal_system", "magnetic_ordering"):
        assert required in prop_keys, f"Missing required property: {required}"

    by_z = {e["z"]: e for e in elements}
    assert by_z[26].get("space_group") == "Im-3m (229)", "Unexpected Fe space group"
    assert by_z[26].get("crystal_system") == "Cubic", "Unexpected Fe crystal system"
    assert (by_z[26].get("row"), by_z[26].get("col")) == (3, 7), "Unexpected Fe grid coords"

    payload = load_embedded_payload()
    assert len(payload.get("references", [])) >= 6, "Expected data references catalog"
    assert len(payload.get("colormaps", {})) >= 5, "Expected colormaps catalog"
    assert payload.get("propertySources"), "Expected propertySources mapping"

    # Verify settings persistence round-trip in isolated temp path
    with tempfile.TemporaryDirectory() as td:
        cfg_path = Path(td) / "settings.json"
        save_settings({"colormap": "cividis", "vizMode": "balls", "selectedZs": [26, 29]}, cfg_path)
        loaded = load_settings(cfg_path)
        assert loaded["colormap"] == "cividis" and loaded["vizMode"] == "balls" and loaded["selectedZs"] == [26, 29]

    # Verify self-contained WebView HTML assembly
    html = build_app_html(theme_override="dark")
    assert "window.__PERILENS_BOOTSTRAP__" in html and "Fm-3m (225)" in html, "HTML bootstrap injection failed"

    # Verify native OS WebView bindings
    backend = verify_native_backend()

    print(f"PeriLens v{__version__} self-test PASSED ({len(elements)} elements, {len(properties)} properties, backend: {backend})")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        prog=APP_ID,
        description="PeriLens — Lightweight Periodic Table Elemental & Solid-State Heatmap Visualizer",
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    parser.add_argument(
        "--theme",
        choices=["auto", "light", "dark"],
        default=None,
        help="Override UI theme for this session (default: restores last saved preference)",
    )
    parser.add_argument(
        "--check-update",
        action="store_true",
        help="Check GitHub Releases for a newer version for this OS and exit",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run headless dataset, persistence, UI bundle, and native WebView verification and exit",
    )
    args = parser.parse_args(argv)

    if args.check_update:
        from perilens.updater import check_for_updates

        info = check_for_updates()
        if not info.get("ok"):
            print(f"{APP_NAME} v{__version__}: {info.get('error')}", file=sys.stderr)
            sys.exit(1)
        if info.get("updateAvailable"):
            print(f"Update available: {APP_NAME} v{info['latestVersion']} (installed: v{__version__})")
            if info.get("asset"):
                print(f"  Package ({info['platform']['label']}): {info['asset']['url']}")
            print(f"  Release page: {info['releaseUrl']}")
            if info.get("notes"):
                print("\nRelease notes:\n" + info["notes"])
        else:
            print(f"{APP_NAME} v{__version__} is up to date (latest: v{info['latestVersion']}).")
        sys.exit(0)

    if args.self_test:
        try:
            sys.exit(_run_self_test())
        except Exception as exc:
            print(f"PeriLens self-test FAILED: {exc}", file=sys.stderr)
            sys.exit(1)

    sys.exit(launch_app(theme_override=args.theme))
