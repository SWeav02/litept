#!/usr/bin/env python3
"""
Enrich or regenerate the compact embedded dataset (`elements.json.gz`) for LitePT.

Can either:
  1. Enrich the existing `src/litept/resources/elements.json.gz` in-place with
     curated structural/discrete properties (Space Group, Crystal System,
     Magnetic Ordering, Standard Phase, Radioactivity), OR
  2. Rebuild from scratch from mendeleev's `elements.db` (`--db` or `--deb`).
"""

from __future__ import annotations

import argparse
import gzip
import importlib.util
import io
import json
import math
import sqlite3
import subprocess
import tarfile
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Curated Structural & Discrete Properties (ICSD / CRC / Kittel / IUPAC)
# Format: symbol -> (space_group_hm, space_group_num, crystal_system, magnetic_ordering)
# Standard room-temperature / ambient-pressure allotrope (or low-T solid for gases).
# ---------------------------------------------------------------------------

_STRUCTURAL_DATA: Dict[str, Tuple[Optional[str], Optional[int], Optional[str], Optional[str]]] = {
    "H":  ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "He": ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "Li": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Be": ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "B":  ("R-3m", 166, "Trigonal", "Diamagnetic"),
    "C":  ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "N":  ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "O":  ("C2/m", 12, "Monoclinic", "Paramagnetic"),
    "F":  ("C2/c", 15, "Monoclinic", "Diamagnetic"),
    "Ne": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Na": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Mg": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Al": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Si": ("Fd-3m", 227, "Cubic", "Diamagnetic"),
    "P":  ("Cmce", 64, "Orthorhombic", "Diamagnetic"),
    "S":  ("Fddd", 70, "Orthorhombic", "Diamagnetic"),
    "Cl": ("Cmce", 64, "Orthorhombic", "Diamagnetic"),
    "Ar": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "K":  ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Ca": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Sc": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Ti": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "V":  ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Cr": ("Im-3m", 229, "Cubic", "Antiferromagnetic"),
    "Mn": ("I-43m", 217, "Cubic", "Paramagnetic"),
    "Fe": ("Im-3m", 229, "Cubic", "Ferromagnetic"),
    "Co": ("P63/mmc", 194, "Hexagonal", "Ferromagnetic"),
    "Ni": ("Fm-3m", 225, "Cubic", "Ferromagnetic"),
    "Cu": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Zn": ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "Ga": ("Cmce", 64, "Orthorhombic", "Diamagnetic"),
    "Ge": ("Fd-3m", 227, "Cubic", "Diamagnetic"),
    "As": ("R-3m", 166, "Trigonal", "Diamagnetic"),
    "Se": ("P3121", 152, "Trigonal", "Diamagnetic"),
    "Br": ("Cmce", 64, "Orthorhombic", "Diamagnetic"),
    "Kr": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Rb": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Sr": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Y":  ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Zr": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Nb": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Mo": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Tc": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Ru": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Rh": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Pd": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Ag": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Cd": ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "In": ("I4/mmm", 139, "Tetragonal", "Diamagnetic"),
    "Sn": ("I41/amd", 141, "Tetragonal", "Paramagnetic"),
    "Sb": ("R-3m", 166, "Trigonal", "Diamagnetic"),
    "Te": ("P3121", 152, "Trigonal", "Diamagnetic"),
    "I":  ("Cmce", 64, "Orthorhombic", "Diamagnetic"),
    "Xe": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Cs": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Ba": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "La": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Ce": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Pr": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Nd": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Pm": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Sm": ("R-3m", 166, "Trigonal", "Paramagnetic"),
    "Eu": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Gd": ("P63/mmc", 194, "Hexagonal", "Ferromagnetic"),
    "Tb": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Dy": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Ho": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Er": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Tm": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Yb": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Lu": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Hf": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Ta": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "W":  ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Re": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Os": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Ir": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Pt": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Au": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Hg": ("R-3m", 166, "Trigonal", "Diamagnetic"),
    "Tl": ("P63/mmc", 194, "Hexagonal", "Diamagnetic"),
    "Pb": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Bi": ("R-3m", 166, "Trigonal", "Diamagnetic"),
    "Po": ("Pm-3m", 221, "Cubic", None),
    "At": ("Fm-3m", 225, "Cubic", None),
    "Rn": ("Fm-3m", 225, "Cubic", "Diamagnetic"),
    "Fr": ("Im-3m", 229, "Cubic", "Paramagnetic"),
    "Ra": ("Im-3m", 229, "Cubic", None),
    "Ac": ("Fm-3m", 225, "Cubic", None),
    "Th": ("Fm-3m", 225, "Cubic", "Paramagnetic"),
    "Pa": ("I4/mmm", 139, "Tetragonal", "Paramagnetic"),
    "U":  ("Cmcm", 63, "Orthorhombic", "Paramagnetic"),
    "Np": ("Pnma", 62, "Orthorhombic", "Paramagnetic"),
    "Pu": ("P21/m", 11, "Monoclinic", "Paramagnetic"),
    "Am": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Cm": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Bk": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Cf": ("P63/mmc", 194, "Hexagonal", "Paramagnetic"),
    "Es": ("Fm-3m", 225, "Cubic", None),
}

_GASES_STP = {"H", "He", "N", "O", "F", "Ne", "Cl", "Ar", "Kr", "Xe", "Rn"}
_LIQUIDS_STP = {"Br", "Hg"}
_RADIOACTIVE_ZS = {43, 61} | set(range(84, 119))


def apply_structural_enrichment(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Attach Space Group, Crystal System, Magnetic Ordering, Phase, and Radioactivity."""
    elements: List[Dict[str, Any]] = payload["elements"]
    properties: List[Dict[str, Any]] = [
        p for p in payload["properties"]
        if p["key"] not in {"space_group", "crystal_system", "magnetic_ordering", "standard_phase", "radioactivity"}
    ]

    sg_count = 0
    cs_count = 0
    mag_count = 0
    for e in elements:
        sym = e["symbol"]
        z = int(e["z"])
        struct = _STRUCTURAL_DATA.get(sym)
        if struct:
            hm, num, csys, mag = struct
            if hm and num is not None:
                e["space_group"] = f"{hm} ({num})"
                e["space_group_hm"] = hm
                e["space_group_num"] = num
                sg_count += 1
            if csys:
                e["crystal_system"] = csys
                cs_count += 1
            if mag:
                e["magnetic_ordering"] = mag
                mag_count += 1

        if sym in _GASES_STP:
            e["standard_phase"] = "Gas"
        elif sym in _LIQUIDS_STP:
            e["standard_phase"] = "Liquid"
        elif z <= 103:
            e["standard_phase"] = "Solid"

        e["radioactivity"] = "Radioactive" if z in _RADIOACTIVE_ZS else "Stable"

    phase_count = sum(1 for e in elements if e.get("standard_phase"))

    extra_props = [
        {
            "key": "space_group",
            "short": "Space Group",
            "unit": "",
            "group": "Structural",
            "label": "[Structural] Space Group (Hermann-Mauguin)",
            "type": "space_group",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sg_count,
        },
        {
            "key": "crystal_system",
            "short": "Crystal System",
            "unit": "",
            "group": "Structural",
            "label": "[Structural] Crystal System",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": cs_count,
        },
        {
            "key": "magnetic_ordering",
            "short": "Magnetic Ordering",
            "unit": "",
            "group": "Structural",
            "label": "[Structural] Magnetic Ordering (298 K)",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": mag_count,
        },
        {
            "key": "standard_phase",
            "short": "Standard Phase (STP)",
            "unit": "",
            "group": "Atomic",
            "label": "[Atomic] Standard Phase (STP)",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": phase_count,
        },
        {
            "key": "radioactivity",
            "short": "Radioactivity",
            "unit": "",
            "group": "Atomic",
            "label": "[Atomic] Radioactivity",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": len(elements),
        },
    ]

    properties.extend(extra_props)
    group_order = {
        "Solid-State": 0,
        "Structural": 1,
        "Electronic": 2,
        "Radii": 3,
        "Alloying / Miedema": 4,
        "Atomic": 5,
        "Abundance": 6,
        "Other": 7,
    }
    properties.sort(key=lambda p: (group_order.get(p["group"], 9), p["short"].lower()))

    return {
        "schema_version": 2,
        "elements": elements,
        "properties": properties,
    }


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    default_out = root / "src" / "litept" / "resources" / "elements.json.gz"

    parser = argparse.ArgumentParser(description="Enrich/update LitePT compact elements.json.gz")
    parser.add_argument("--in", dest="in_path", type=Path, default=default_out, help="Existing elements.json.gz to enrich")
    parser.add_argument("--out", type=Path, default=default_out, help="Output elements.json.gz path")
    args = parser.parse_args()

    if not args.in_path.is_file():
        raise SystemExit(f"Input dataset not found: {args.in_path}")

    payload = json.loads(gzip.decompress(args.in_path.read_bytes()).decode("utf-8"))
    enriched = apply_structural_enrichment(payload)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(enriched, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(raw)
    args.out.write_bytes(buf.getvalue())

    print(f"Wrote {args.out}")
    print(f"  Schema:     v{enriched['schema_version']}")
    print(f"  Elements:   {len(enriched['elements'])}")
    print(f"  Properties: {len(enriched['properties'])}")
    print(f"  Raw JSON:   {len(raw):,} bytes")
    print(f"  Gzipped:    {args.out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
