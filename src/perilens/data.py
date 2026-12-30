"""Embedded elemental dataset loader for PeriLens."""

from __future__ import annotations

import gzip
import importlib.resources as pkg_resources
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


def _read_embedded_payload() -> bytes:
    """Read the bundled elements.json.gz from package resources or PyInstaller bundle."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidate = Path(meipass) / "perilens" / "resources" / "elements.json.gz"
        if candidate.is_file():
            return candidate.read_bytes()

    res_file = pkg_resources.files("perilens.resources").joinpath("elements.json.gz")
    return res_file.read_bytes()


def read_embedded_payload_json() -> str:
    """Return the pre-encoded embedded dataset JSON string without parsing."""
    return gzip.decompress(_read_embedded_payload()).decode("utf-8")


def load_embedded_payload() -> Dict[str, Any]:
    """Parse and return the full embedded payload (elements, properties, metadata)."""
    return json.loads(read_embedded_payload_json())


def load_element_database() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Load all 118 elements (unpacked to dicts) and curated properties."""
    payload = load_embedded_payload()
    raw_elements = payload["elements"]
    if isinstance(raw_elements, list):
        elements: List[Dict[str, Any]] = raw_elements
    else:
        cols = raw_elements["c"]
        elements = [
            {col: val for col, val in zip(cols, row) if val is not None}
            for row in raw_elements["r"]
        ]
    properties: List[Dict[str, Any]] = payload["properties"]
    return elements, properties
