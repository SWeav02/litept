"""Cross-platform session settings persistence (XDG on Linux, APPDATA on Windows)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

DEFAULT_SETTINGS: Dict[str, Any] = {
    "property": "electronegativity",
    "propParams": {},      # Per-property parameter overrides, e.g. {"ionic_radius": {"coord": "VI", "charge": "+3"}}
    "colormap": "viridis",
    "vizMode": "heatmap",  # "heatmap" | "balls" | "hybrid"
    "logScale": False,
    "clipLow": 0,          # Lower percentile bound (0..49)
    "clipHigh": 100,       # Upper percentile bound (51..100)
    "scopeMode": "bulk",   # "subset" | "bulk"
    "selectedZs": [],
    "inspectedZ": 26,
    "sortMode": "value",   # "value" | "z"
    "themeMode": "auto",   # "auto" | "light" | "dark"
    "activeTab": "inspector",  # "inspector" | "plots" | "table" | "explore"
    "panelOpen": False,
    "splitOpen": False,
    "splitTab": "plots",
    "splitRatio": 0.5,
    "dockPosition": "bottom",  # "bottom" | "right" | "left"
    "panelSize": 270,
    "tableCols": None,
    "windowWidth": 1360,
    "windowHeight": 880,
    "autoCheckUpdates": True,
    "lastUpdateCheck": 0,
    "skippedVersion": "",
    "fontFamily": "system",   # "system" | "sans" | "serif" | "mono"
    "fontScale": "normal",    # "compact" | "normal" | "large" | "xlarge"
    "numPrecision": "auto",   # "auto" | "2" | "3" | "4"
    "highContrast": False,
    "reducedMotion": False,
}


def get_settings_path() -> Path:
    """Return the OS-appropriate config file path for PeriLens."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
        return base / "PeriLens" / "settings.json"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "PeriLens" / "settings.json"
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) if xdg else (Path.home() / ".config")
    return base / "perilens" / "settings.json"


def load_settings(path: Path | None = None) -> Dict[str, Any]:
    """Load persisted settings merged over defaults; gracefully handles missing/corrupt files."""
    cfg = dict(DEFAULT_SETTINGS)
    target = path or get_settings_path()
    try:
        if target.is_file():
            raw = json.loads(target.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                cfg.update(raw)
    except Exception:
        pass
    return cfg


def save_settings(updates: Dict[str, Any], path: Path | None = None) -> Dict[str, Any]:
    """Merge updates into persisted settings and atomically write JSON."""
    target = path or get_settings_path()
    cfg = load_settings(target)
    if isinstance(updates, dict):
        cfg.update(updates)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".tmp")
        tmp.write_text(json.dumps(cfg, indent=2, sort_keys=True), encoding="utf-8")
        tmp.replace(target)
    except Exception:
        pass
    return cfg
