#!/usr/bin/env python3
"""
Extract a compact, deterministic, self-contained dataset (`elements.json.gz`)
from mendeleev's SQLite `elements.db` (or an existing .deb containing it).

This shrinks the bundled data from ~3.15 MB (elements.db) to ~21 KB (99.3%
reduction) and removes `mendeleev`, `SQLAlchemy`, `numpy`, `pandas`, and
`sqlite3` from both build-time and runtime dependencies.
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


# Curated Solid-State Mechanical & Electronic Supplement (Kittel / CRC)
# Columns: (cohesive_ev, bulk_modulus_GPa, youngs_modulus_GPa, work_function_eV,
#           debye_K, elec_cond_MSm, thermal_exp_1e6K)
_SOLID_STATE_SUPPLEMENT: Dict[str, Tuple[Optional[float], ...]] = {
    "H":  (0.01, None, None, None, 110.0, None, None),
    "He": (0.001, None, None, None, None, None, None),
    "Li": (1.63, 11.0, 4.9, 2.90, 344.0, 10.8, 46.0),
    "Be": (3.32, 130.0, 287.0, 4.98, 1440.0, 25.0, 11.3),
    "B":  (5.81, 185.0, None, 4.45, 1480.0, 1e-10, 6.0),
    "C":  (7.37, 33.0, None, 5.00, 2230.0, 0.10, 7.1),
    "N":  (0.08, None, None, None, 83.0, None, None),
    "O":  (0.09, None, None, None, 90.0, None, None),
    "F":  (0.08, None, None, None, None, None, None),
    "Ne": (0.02, None, None, None, 75.0, None, None),
    "Na": (1.11, 6.3, 10.0, 2.75, 158.0, 21.0, 71.0),
    "Mg": (1.51, 45.0, 45.0, 3.66, 400.0, 22.6, 24.8),
    "Al": (3.39, 76.0, 70.0, 4.28, 428.0, 37.7, 23.1),
    "Si": (4.63, 100.0, 150.0, 4.85, 645.0, 1e-9, 2.6),
    "P":  (3.43, 11.0, None, None, 576.0, None, None),
    "S":  (2.85, 7.7, None, None, 527.0, None, None),
    "Cl": (0.31, None, None, None, 115.0, None, None),
    "Ar": (0.08, None, None, None, 92.0, None, None),
    "K":  (0.93, 3.1, 3.53, 2.30, 91.0, 13.9, 83.3),
    "Ca": (1.84, 17.0, 20.0, 2.87, 230.0, 29.8, 22.3),
    "Sc": (3.90, 57.0, 74.4, 3.50, 360.0, 1.78, 10.2),
    "Ti": (4.85, 110.0, 116.0, 4.33, 420.0, 2.38, 8.6),
    "V":  (5.31, 160.0, 128.0, 4.30, 380.0, 5.0, 8.4),
    "Cr": (4.10, 160.0, 279.0, 4.50, 630.0, 7.9, 4.9),
    "Mn": (2.92, 120.0, 198.0, 4.10, 410.0, 0.69, 21.7),
    "Fe": (4.28, 170.0, 211.0, 4.50, 470.0, 10.4, 11.8),
    "Co": (4.39, 180.0, 209.0, 5.00, 445.0, 16.0, 13.0),
    "Ni": (4.44, 180.0, 200.0, 5.15, 450.0, 14.4, 13.4),
    "Cu": (3.49, 140.0, 130.0, 4.65, 343.0, 59.6, 16.5),
    "Zn": (1.35, 70.0, 108.0, 4.33, 327.0, 16.9, 30.2),
    "Ga": (2.81, 56.0, 9.8, 4.20, 320.0, 7.1, 18.0),
    "Ge": (3.85, 75.0, 103.0, 5.00, 374.0, 0.002, 6.0),
    "As": (2.96, 22.0, 8.0, 3.75, 282.0, 3.0, 4.7),
    "Se": (2.46, 8.3, 10.0, 5.90, 90.0, None, 37.0),
    "Br": (0.24, 1.9, None, None, None, None, None),
    "Kr": (0.12, None, None, None, 72.0, None, None),
    "Rb": (0.85, 2.5, 2.4, 2.16, 56.0, 7.8, 90.0),
    "Sr": (1.72, 12.0, 15.7, 2.59, 147.0, 7.6, 22.5),
    "Y":  (4.37, 41.0, 63.5, 3.10, 280.0, 1.68, 10.6),
    "Zr": (6.25, 91.0, 68.0, 4.05, 291.0, 2.38, 5.7),
    "Nb": (7.57, 170.0, 105.0, 4.30, 275.0, 6.58, 7.3),
    "Mo": (6.82, 230.0, 329.0, 4.60, 450.0, 18.7, 4.8),
    "Tc": (6.85, 297.0, None, 4.80, 454.0, 5.0, 7.2),
    "Ru": (6.74, 220.0, 447.0, 4.71, 600.0, 14.1, 6.4),
    "Rh": (5.75, 275.0, 380.0, 4.98, 480.0, 23.3, 8.2),
    "Pd": (3.89, 180.0, 121.0, 5.12, 274.0, 9.5, 11.8),
    "Ag": (2.95, 100.0, 83.0, 4.26, 225.0, 63.0, 18.9),
    "Cd": (1.16, 42.0, 50.0, 4.22, 209.0, 13.8, 30.8),
    "In": (2.52, 41.0, 11.0, 4.12, 108.0, 12.0, 32.1),
    "Sn": (3.14, 58.0, 50.0, 4.42, 200.0, 8.7, 22.0),
    "Sb": (2.75, 42.0, 55.0, 4.55, 211.0, 2.5, 11.0),
    "Te": (2.19, 65.0, 43.0, 4.95, 153.0, 0.0005, 18.0),
    "I":  (0.36, 7.7, None, None, 109.0, None, None),
    "Xe": (0.16, None, None, None, 64.0, None, None),
    "Cs": (0.80, 1.6, 1.7, 2.14, 38.0, 4.89, 97.0),
    "Ba": (1.90, 9.6, 13.0, 2.70, 110.0, 3.0, 20.6),
    "La": (4.47, 28.0, 36.6, 3.50, 142.0, 1.63, 12.1),
    "Ce": (4.32, 22.0, 33.6, 2.90, 139.0, 1.21, 6.3),
    "Pr": (3.70, 29.0, 37.3, 2.70, 152.0, 1.43, 6.7),
    "Nd": (3.40, 32.0, 41.4, 3.20, 163.0, 1.56, 9.6),
    "Pm": (2.75, 33.0, 46.0, 3.07, None, 1.33, 11.0),
    "Sm": (2.14, 38.0, 49.7, 2.70, 169.0, 1.06, 12.7),
    "Eu": (1.86, 8.3, 18.2, 2.50, 118.0, 1.11, 35.0),
    "Gd": (4.14, 38.0, 54.8, 3.10, 182.0, 0.76, 9.4),
    "Tb": (4.05, 38.7, 55.7, 3.00, 176.0, 0.87, 10.3),
    "Dy": (3.04, 41.0, 61.4, 3.10, 210.0, 1.08, 9.9),
    "Ho": (3.14, 40.0, 64.8, 3.10, 190.0, 1.23, 11.2),
    "Er": (3.29, 44.0, 69.9, 3.12, 188.0, 1.16, 12.2),
    "Tm": (2.42, 45.0, 74.0, 3.12, 200.0, 1.48, 13.3),
    "Yb": (1.60, 31.0, 23.9, 2.60, 120.0, 4.0, 26.3),
    "Lu": (4.43, 48.0, 68.6, 3.30, 210.0, 1.72, 9.9),
    "Hf": (6.44, 110.0, 78.0, 3.90, 252.0, 3.02, 5.9),
    "Ta": (8.10, 200.0, 186.0, 4.25, 240.0, 7.63, 6.3),
    "W":  (8.90, 310.0, 411.0, 4.55, 400.0, 18.9, 4.5),
    "Re": (8.03, 370.0, 463.0, 4.96, 430.0, 5.18, 6.2),
    "Os": (8.17, 462.0, 550.0, 4.83, 500.0, 12.3, 5.1),
    "Ir": (6.94, 320.0, 528.0, 5.27, 420.0, 21.2, 6.4),
    "Pt": (5.84, 230.0, 168.0, 5.65, 240.0, 9.52, 8.8),
    "Au": (3.81, 180.0, 79.0, 5.10, 165.0, 45.2, 14.2),
    "Hg": (0.67, 25.0, None, 4.49, 71.9, 1.04, 60.4),
    "Tl": (1.88, 43.0, 8.0, 3.84, 78.5, 5.56, 29.9),
    "Pb": (2.03, 46.0, 16.0, 4.25, 105.0, 4.81, 28.9),
    "Bi": (2.18, 31.0, 32.0, 4.22, 119.0, 0.77, 13.4),
    "Po": (1.50, None, None, None, None, 2.5, 23.5),
    "Fr": (0.75, None, None, None, None, None, None),
    "Ra": (1.65, None, None, None, None, 1.0, None),
    "Ac": (4.25, None, None, None, 124.0, None, None),
    "Th": (6.20, 54.0, 79.0, 3.40, 163.0, 6.76, 11.0),
    "Pa": (5.90, 157.0, None, None, 185.0, 5.65, None),
    "U":  (5.55, 100.0, 208.0, 3.63, 207.0, 3.57, 13.9),
    "Np": (4.83, 118.0, None, None, 259.0, 0.82, None),
    "Pu": (3.57, None, 96.0, None, 160.0, 0.68, 46.7),
    "Am": (2.94, None, None, None, None, None, None),
}

_SUPPLEMENT_FIELDS: List[Tuple[str, str, str]] = [
    ("cohesive_energy", "Cohesive Energy", "eV/atom"),
    ("bulk_modulus", "Bulk Modulus", "GPa"),
    ("youngs_modulus", "Young's Modulus", "GPa"),
    ("work_function", "Work Function", "eV"),
    ("debye_temperature", "Debye Temperature", "K"),
    ("electrical_conductivity", "Electrical Conductivity", "MS/m"),
    ("thermal_expansion", "Linear Thermal Expansion", "10⁻⁶ K⁻¹"),
]

_EXCLUDED_DB_COLUMNS = {
    "atomic_number", "symbol", "name", "description", "sources", "uses",
    "discoverers", "discovery_location", "cpk_color", "jmol_color",
    "molcas_gv_color", "cas", "inchi", "econf", "electronic_configuration",
    "group_id", "series_id", "annotation", "atomic_weight_uncertainty",
    "dipole_polarizability_unc", "geochemical_class", "goldschmidt_class",
    "glawe_number", "pettifor_scale", "mendeleev_number",
}

_PROPERTY_HINTS: Dict[str, Tuple[str, str, str]] = {
    "atomic_weight": ("Atomic Weight", "u", "Atomic"),
    "atomic_volume": ("Atomic Volume", "cm³/mol", "Solid-State"),
    "atomic_radius": ("Atomic Radius", "pm", "Radii"),
    "atomic_radius_rahm": ("Atomic Radius (Rahm)", "pm", "Radii"),
    "covalent_radius_pyykko": ("Covalent Radius (Pyykko)", "pm", "Radii"),
    "covalent_radius_pyykko_double": ("Covalent Radius (Double)", "pm", "Radii"),
    "covalent_radius_pyykko_triple": ("Covalent Radius (Triple)", "pm", "Radii"),
    "covalent_radius_bragg": ("Covalent Radius (Bragg)", "pm", "Radii"),
    "covalent_radius_slater": ("Covalent Radius (Slater)", "pm", "Radii"),
    "metallic_radius": ("Metallic Radius", "pm", "Radii"),
    "metallic_radius_c12": ("Metallic Radius (CN=12)", "pm", "Radii"),
    "vdw_radius": ("van der Waals Radius", "pm", "Radii"),
    "vdw_radius_alvarez": ("vdW Radius (Alvarez)", "pm", "Radii"),
    "vdw_radius_batsanov": ("vdW Radius (Batsanov)", "pm", "Radii"),
    "vdw_radius_bondi": ("vdW Radius (Bondi)", "pm", "Radii"),
    "vdw_radius_dreiding": ("vdW Radius (Dreiding)", "pm", "Radii"),
    "vdw_radius_mm3": ("vdW Radius (MM3)", "pm", "Radii"),
    "vdw_radius_rt": ("vdW Radius (RT)", "pm", "Radii"),
    "vdw_radius_uff": ("vdW Radius (UFF)", "pm", "Radii"),
    "en_pauling": ("Electronegativity (Pauling)", "", "Electronic"),
    "en_allen": ("Electronegativity (Allen)", "", "Electronic"),
    "en_ghosh": ("Electronegativity (Ghosh)", "", "Electronic"),
    "en_miedema": ("Electronegativity (Miedema)", "", "Alloying / Miedema"),
    "en_mulliken": ("Electronegativity (Mulliken)", "", "Electronic"),
    "en_nagle": ("Electronegativity (Nagle)", "", "Electronic"),
    "en_robles_bartolotti": ("Electronegativity (Robles-Bartolotti)", "", "Electronic"),
    "electron_affinity": ("Electron Affinity", "eV", "Electronic"),
    "dipole_polarizability": ("Dipole Polarizability", "a.u.", "Electronic"),
    "c6": ("Dispersion C6", "a.u.", "Electronic"),
    "c6_gb": ("Dispersion C6 (Gould-Bučko)", "a.u.", "Electronic"),
    "ie_1": ("1st Ionization Energy", "eV", "Electronic"),
    "ie_2": ("2nd Ionization Energy", "eV", "Electronic"),
    "ie_3": ("3rd Ionization Energy", "eV", "Electronic"),
    "density": ("Density (STP)", "g/cm³", "Solid-State"),
    "melting_point": ("Melting Point", "K", "Solid-State"),
    "boiling_point": ("Boiling Point", "K", "Solid-State"),
    "thermal_conductivity": ("Thermal Conductivity", "W/(m·K)", "Solid-State"),
    "specific_heat": ("Specific Heat", "J/(g·K)", "Solid-State"),
    "specific_heat_capacity": ("Specific Heat Capacity", "J/(g·K)", "Solid-State"),
    "heat_of_formation": ("Heat of Formation", "kJ/mol", "Solid-State"),
    "fusion_heat": ("Heat of Fusion", "kJ/mol", "Solid-State"),
    "evaporation_heat": ("Heat of Vaporization", "kJ/mol", "Solid-State"),
    "lattice_constant": ("Lattice Constant a", "Å", "Solid-State"),
    "lattice_structure": ("Lattice Structure", "", "Solid-State"),
    "miedema_molar_volume": ("Miedema Molar Volume", "cm³/mol", "Alloying / Miedema"),
    "miedema_electron_density": ("Miedema Electron Density", "d.u.", "Alloying / Miedema"),
    "miedema_chemical_potential": ("Miedema Chemical Potential", "V", "Alloying / Miedema"),
    "abundance_crust": ("Crustal Abundance", "mg/kg", "Abundance"),
    "abundance_sea": ("Oceanic Abundance", "mg/L", "Abundance"),
    "block": ("Orbital Block", "", "Atomic"),
    "period": ("Period", "", "Atomic"),
    "proton_affinity": ("Proton Affinity", "kJ/mol", "Electronic"),
    "gas_basicity": ("Gas Basicity", "kJ/mol", "Electronic"),
    "discovery_year": ("Discovery Year", "yr", "Atomic"),
    "cohesive_energy": ("Cohesive Energy", "eV/atom", "Solid-State"),
    "bulk_modulus": ("Bulk Modulus", "GPa", "Solid-State"),
    "youngs_modulus": ("Young's Modulus", "GPa", "Solid-State"),
    "work_function": ("Work Function", "eV", "Solid-State"),
    "debye_temperature": ("Debye Temperature", "K", "Solid-State"),
    "electrical_conductivity": ("Electrical Conductivity", "MS/m", "Solid-State"),
    "thermal_expansion": ("Linear Thermal Expansion", "10⁻⁶ K⁻¹", "Solid-State"),
}


def _classify_column(col: str) -> Tuple[str, str, str]:
    if col in _PROPERTY_HINTS:
        return _PROPERTY_HINTS[col]
    nice = col.replace("_", " ").title()
    low = col.lower()
    if any(k in low for k in ("radius", "radii")):
        grp = "Radii"
    elif "miedema" in low:
        grp = "Alloying / Miedema"
    elif any(k in low for k in ("en_", "electron", "ion", "polariz", "c6", "affinity", "valence", "dipole")):
        grp = "Electronic"
    elif any(k in low for k in ("heat", "melt", "boil", "dens", "lattice", "thermal", "cond", "modulus", "debye", "work", "cohes", "volume")):
        grp = "Solid-State"
    elif "abundance" in low:
        grp = "Abundance"
    else:
        grp = "Other"
    return nice, "", grp


def extract_dataset(db_path: Path) -> Dict[str, Any]:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        tables = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        col_info = cur.execute("PRAGMA table_info(elements)").fetchall()
        raw_cols = [r["name"] for r in col_info]

        series_map: Dict[int, str] = {}
        if "series" in tables:
            for r in cur.execute("SELECT id, name FROM series").fetchall():
                series_map[r["id"]] = r["name"]

        rows = cur.execute("SELECT * FROM elements ORDER BY atomic_number").fetchall()
        elements: List[Dict[str, Any]] = []
        by_z: Dict[int, Dict[str, Any]] = {}
        for r in rows:
            z = int(r["atomic_number"])
            if not (1 <= z <= 118):
                continue
            d: Dict[str, Any] = dict(r)
            d["z"] = z
            d["category"] = series_map.get(d.get("series_id"), d.get("block", ""))
            ss = _SOLID_STATE_SUPPLEMENT.get(d["symbol"], (None,) * len(_SUPPLEMENT_FIELDS))
            for idx, (fkey, _, _) in enumerate(_SUPPLEMENT_FIELDS):
                if fkey not in d or d[fkey] is None:
                    d[fkey] = ss[idx]
            elements.append(d)
            by_z[z] = d

        ie_keys: List[str] = []
        ie_table = "ionizationenergies" if "ionizationenergies" in tables else ("ionenergies" if "ionenergies" in tables else None)
        if ie_table:
            ie_cols = {r["name"] for r in cur.execute(f"PRAGMA table_info({ie_table})").fetchall()}
            if {"atomic_number", "degree", "energy"}.issubset(ie_cols):
                for r in cur.execute(f"SELECT atomic_number, degree, energy FROM {ie_table} WHERE degree IN (1, 2, 3)").fetchall():
                    z = int(r["atomic_number"])
                    deg = int(r["degree"])
                    if z in by_z and r["energy"] is not None:
                        by_z[z][f"ie_{deg}"] = float(r["energy"])
                ie_keys = ["ie_1", "ie_2", "ie_3"]
    finally:
        conn.close()

    properties: List[Dict[str, Any]] = []
    seen = set()

    def register_prop(key: str) -> None:
        if key in seen or key in _EXCLUDED_DB_COLUMNS:
            return
        vals = [e.get(key) for e in elements if e.get(key) is not None and e.get(key) != ""]
        if len(vals) < 10:
            return

        numeric_vals: List[float] = []
        is_numeric = True
        for v in vals:
            if isinstance(v, bool):
                is_numeric = False
                break
            try:
                fv = float(v)
                if not math.isnan(fv):
                    numeric_vals.append(fv)
            except (TypeError, ValueError):
                is_numeric = False
                break

        if not is_numeric:
            uniq = {str(v) for v in vals}
            if not (2 <= len(uniq) <= 16):
                return
            ptype = "categorical"
            signed = False
        else:
            if len(numeric_vals) < 10:
                return
            for e in elements:
                if e.get(key) is not None and not isinstance(e[key], (int, float)):
                    try:
                        e[key] = float(e[key])
                    except (TypeError, ValueError):
                        e[key] = None
            ptype = "numeric"
            signed = any(v < 0 for v in numeric_vals) and any(v > 0 for v in numeric_vals)

        nice, unit, grp = _classify_column(key)
        unit_suffix = f" ({unit})" if unit else ""
        label = f"[{grp}] {nice}{unit_suffix}"
        default_cmap = "bwr" if signed else ("plasma" if grp == "Solid-State" else "viridis")
        properties.append({
            "key": key,
            "short": nice,
            "unit": unit,
            "group": grp,
            "label": label,
            "type": ptype,
            "signed": signed,
            "decimals": 2,
            "default_cmap": default_cmap,
            "count": len(vals),
        })
        seen.add(key)

    for col_name in raw_cols:
        register_prop(col_name)
    for k in ie_keys:
        register_prop(k)
    for fkey, _, _ in _SUPPLEMENT_FIELDS:
        register_prop(fkey)

    group_order = {"Solid-State": 0, "Electronic": 1, "Radii": 2, "Alloying / Miedema": 3, "Atomic": 4, "Abundance": 5, "Other": 6}
    properties.sort(key=lambda p: (group_order.get(p["group"], 9), p["short"].lower()))

    keep_keys = {"z", "symbol", "name", "category"} | {p["key"] for p in properties}
    slim_elements = [
        {k: v for k, v in e.items() if k in keep_keys and v is not None and v != ""}
        for e in elements
    ]

    return {
        "schema_version": 1,
        "elements": slim_elements,
        "properties": properties,
    }


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Generate compact elements.json.gz for litept")
    parser.add_argument("--db", type=Path, default=None, help="Path to mendeleev elements.db")
    parser.add_argument("--deb", type=Path, default=None, help="Extract elements.db from an existing .deb")
    parser.add_argument(
        "--out",
        type=Path,
        default=root / "src" / "litept" / "resources" / "elements.json.gz",
        help="Output .json.gz path",
    )
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as td:
        db_path = args.db
        if db_path is None and args.deb is not None:
            raw_tar = subprocess.check_output(["dpkg-deb", "--fsys-tarfile", str(args.deb)])
            with tarfile.open(fileobj=io.BytesIO(raw_tar)) as tf:
                member = next((m for m in tf.getmembers() if m.name.endswith("elements.db")), None)
                if member is None:
                    raise SystemExit(f"No elements.db found inside {args.deb}")
                db_path = Path(td) / "elements.db"
                db_path.write_bytes(tf.extractfile(member).read())  # type: ignore[union-attr]
        elif db_path is None:
            spec = importlib.util.find_spec("mendeleev")
            if spec and spec.origin:
                db_path = Path(spec.origin).resolve().parent / "elements.db"

        if db_path is None or not db_path.is_file():
            raise SystemExit("Could not locate elements.db. Pass --db or --deb, or install mendeleev.")

        payload = extract_dataset(db_path)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(raw)
    args.out.write_bytes(buf.getvalue())

    print(f"Wrote {args.out}")
    print(f"  Elements:   {len(payload['elements'])}")
    print(f"  Properties: {len(payload['properties'])}")
    print(f"  Raw JSON:   {len(raw):,} bytes")
    print(f"  Gzipped:    {args.out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
