"""Elemental dataset loader, colormaps, scaling math, CSV export, and data citations."""

from __future__ import annotations

import csv
import gzip
import importlib.resources as pkg_resources
import io
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Perceptual & Scientific Colormaps (RGB 0..255 control stops)
# ---------------------------------------------------------------------------

COLORMAP_STOPS: Dict[str, List[Tuple[float, Tuple[int, int, int]]]] = {
    "viridis": [
        (0.00, (68, 1, 84)),
        (0.25, (59, 82, 139)),
        (0.50, (33, 145, 140)),
        (0.75, (94, 201, 98)),
        (1.00, (253, 231, 37)),
    ],
    "plasma": [
        (0.00, (13, 8, 135)),
        (0.25, (126, 3, 168)),
        (0.50, (204, 71, 120)),
        (0.75, (248, 149, 64)),
        (1.00, (240, 249, 33)),
    ],
    "cividis": [
        (0.00, (0, 32, 77)),
        (0.25, (65, 77, 107)),
        (0.50, (124, 123, 120)),
        (0.75, (188, 175, 111)),
        (1.00, (253, 234, 69)),
    ],
    "inferno": [
        (0.00, (0, 0, 4)),
        (0.25, (87, 16, 110)),
        (0.50, (188, 55, 84)),
        (0.75, (249, 142, 9)),
        (1.00, (252, 255, 164)),
    ],
    "YlGnBu": [
        (0.00, (255, 255, 217)),
        (0.25, (199, 233, 180)),
        (0.50, (65, 182, 196)),
        (0.75, (34, 94, 168)),
        (1.00, (8, 29, 88)),
    ],
    "bwr": [
        (0.00, (0, 0, 255)),
        (0.25, (128, 128, 255)),
        (0.50, (255, 255, 255)),
        (0.75, (255, 128, 128)),
        (1.00, (255, 0, 0)),
    ],
    "coolwarm": [
        (0.00, (59, 76, 192)),
        (0.25, (141, 176, 254)),
        (0.50, (221, 221, 221)),
        (0.75, (244, 154, 123)),
        (1.00, (180, 4, 38)),
    ],
}

PRESET_GROUPS: Dict[str, List[int]] = {
    "3d TM": list(range(21, 31)),
    "4d TM": list(range(39, 49)),
    "5d TM": list(range(72, 81)),
    "Alkali": [3, 11, 19, 37, 55, 87],
    "Alk. Earth": [4, 12, 20, 38, 56, 88],
    "Metalloids": [5, 14, 32, 33, 51, 52],
    "Halogens": [9, 17, 35, 53, 85, 117],
    "Noble Gases": [2, 10, 18, 36, 54, 86, 118],
    "Lanthanides": list(range(57, 72)),
    "Actinides": list(range(89, 104)),
}

DATA_REFERENCES: List[Dict[str, str]] = [
    {
        "category": "Core Elemental & Atomic Data",
        "title": "mendeleev — Python Resource for Properties of Chemical Elements, Ions, and Isotopes",
        "citation": "Mentel, Ł. (2014–2025). mendeleev: A Python resource for properties of chemical elements, ions and isotopes (MIT License).",
        "coverage": "Atomic weights, ionization energies, electronegativity scales, thermal/physical constants, abundances, and Miedema parameters.",
        "url": "https://github.com/lmmentel/mendeleev",
    },
    {
        "category": "Core Elemental & Atomic Data",
        "title": "IUPAC Standard Atomic Weights & CIAAW",
        "citation": "Prohaska, T. et al. (2022). Standard atomic weights of the elements 2021 (IUPAC Technical Report). Pure and Applied Chemistry, 94(5), 573–600.",
        "coverage": "Standard atomic weights, element symbols, names, periods, and orbital blocks.",
        "url": "https://doi.org/10.1515/pac-2019-0603",
    },
    {
        "category": "Electronic & Spectroscopic",
        "title": "NIST Atomic Spectra Database (ASD)",
        "citation": "Kramida, A., Ralchenko, Yu., Reader, J., and NIST ASD Team. NIST Atomic Spectra Database (ver. 5.11). National Institute of Standards and Technology, Gaithersburg, MD.",
        "coverage": "1st, 2nd, and 3rd ionization energies and electron affinities.",
        "url": "https://physics.nist.gov/asd",
    },
    {
        "category": "Solid-State & Mechanical",
        "title": "Introduction to Solid State Physics (Kittel)",
        "citation": "Kittel, C. (2005). Introduction to Solid State Physics (8th ed.). John Wiley & Sons, Hoboken, NJ.",
        "coverage": "Cohesive energies, bulk moduli, Debye temperatures, crystal lattice constants, and elemental crystal structures.",
        "url": "https://www.wiley.com/en-us/Introduction+to+Solid+State+Physics%2C+8th+Edition-p-9780471415268",
    },
    {
        "category": "Solid-State & Mechanical",
        "title": "CRC Handbook of Chemistry and Physics",
        "citation": "Rumble, J. R. (Ed.). CRC Handbook of Chemistry and Physics (104th ed.). CRC Press / Taylor & Francis.",
        "coverage": "Young's modulus, work functions (Michaelson), electrical conductivity, linear thermal expansion, melting/boiling points, density, and magnetic ordering at 298 K.",
        "url": "https://hbcp.chemnetbase.com/",
    },
    {
        "category": "Structural & Crystallography",
        "title": "International Tables for Crystallography & ICSD / Materials Project",
        "citation": "Aroyo, M. I. (Ed.) (2016). International Tables for Crystallography, Vol. A: Space-Group Symmetry (6th ed.). Wiley / IUCr; Jain, A. et al. (2013). APL Materials, 1(1), 011002.",
        "coverage": "Ambient-pressure Hermann–Mauguin space group symbols, ITA space group numbers (1–230), and parent crystal systems.",
        "url": "https://doi.org/10.1063/1.4812323",
    },
    {
        "category": "Atomic & Covalent Radii",
        "title": "Pyykkö Covalent Radii & Rahm Atomic Radii",
        "citation": "Pyykkö, P. & Atsumi, M. (2009). Chem. Eur. J., 15, 186–197; Rahm, M., Hoffmann, R., & Ashcroft, N. W. (2016). Chem. Eur. J., 22, 14625–14632.",
        "coverage": "Single, double, and triple covalent radii; non-bonded atomic radii; van der Waals radii (Alvarez, Bondi, Batsanov, UFF).",
        "url": "https://doi.org/10.1002/chem.200800987",
    },
    {
        "category": "Alloying & Miedema Model",
        "title": "Cohesion in Metals: Transition Metal Alloys",
        "citation": "de Boer, F. R., Boom, R., Mattens, W. C. M., Miedema, A. R., & Niessen, A. K. (1988). Cohesion in Metals: Transition Metal Alloys. North-Holland, Amsterdam.",
        "coverage": "Miedema molar volume, electron density at Wigner–Seitz cell boundary, and chemical potential.",
        "url": "https://www.sciencedirect.com/bookseries/cohesion-and-structure",
    },
]


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def interpolate_cmap(cmap_name: str, t: float) -> str:
    stops = COLORMAP_STOPS.get(cmap_name, COLORMAP_STOPS["viridis"])
    t = max(0.0, min(1.0, float(t)))
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            f = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            r = int(round(c0[0] + f * (c1[0] - c0[0])))
            g = int(round(c0[1] + f * (c1[1] - c0[1])))
            b = int(round(c0[2] + f * (c1[2] - c0[2])))
            return rgb_to_hex((r, g, b))
    return rgb_to_hex(stops[-1][1])


def contrast_text_color(bg_hex: str) -> str:
    r, g, b = hex_to_rgb(bg_hex)

    def lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    lum = 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)
    return "#0F172A" if lum > 0.36 else "#FFFFFF"


def compute_scale_bounds(
    values: Sequence[float],
    log_scale: bool = False,
    clip_outliers: bool = False,
    symmetric_zero: bool = False,
) -> Tuple[Optional[float], Optional[float]]:
    clean = [float(v) for v in values if v is not None and not math.isnan(float(v))]
    if log_scale:
        clean = [v for v in clean if v > 0]
    if not clean:
        return None, None

    clean.sort()
    if clip_outliers and len(clean) >= 10:
        lo_idx = max(0, int(0.02 * (len(clean) - 1)))
        hi_idx = min(len(clean) - 1, int(0.98 * (len(clean) - 1)))
        vmin, vmax = clean[lo_idx], clean[hi_idx]
    else:
        vmin, vmax = clean[0], clean[-1]

    if symmetric_zero and not log_scale:
        m = max(abs(vmin), abs(vmax))
        vmin, vmax = -m, m

    if vmin == vmax:
        if log_scale and vmin > 0:
            vmin, vmax = vmin * 0.5, vmax * 2.0
        else:
            pad = abs(vmin) * 0.1 if vmin != 0 else 1.0
            vmin, vmax = vmin - pad, vmax + pad
    return vmin, vmax


def normalize_value(
    val: Optional[float],
    vmin: Optional[float],
    vmax: Optional[float],
    log_scale: bool = False,
) -> Optional[float]:
    if val is None or vmin is None or vmax is None:
        return None
    if log_scale:
        if val <= 0 or vmin <= 0 or vmax <= 0:
            return None
        lv, lmin, lmax = math.log10(val), math.log10(vmin), math.log10(vmax)
        return 0.5 if lmax == lmin else max(0.0, min(1.0, (lv - lmin) / (lmax - lmin)))
    return 0.5 if vmax == vmin else max(0.0, min(1.0, (val - vmin) / (vmax - vmin)))


def format_number(val: Any, decimals: int = 2) -> str:
    if val is None:
        return "—"
    if isinstance(val, bool):
        return "Yes" if val else "No"
    if isinstance(val, str):
        return val
    if isinstance(val, int):
        return str(val)
    fval = float(val)
    if math.isnan(fval):
        return "—"
    if fval == 0:
        return "0"
    av = abs(fval)
    if av >= 1e5 or (av > 0 and av < 1e-3):
        return f"{fval:.2e}"
    if av >= 1000:
        return f"{fval:.0f}"
    if av >= 100:
        return f"{fval:.1f}"
    if av >= 1:
        return f"{fval:.{decimals}f}".rstrip("0").rstrip(".")
    return f"{fval:.3g}"


def grid_coords_for_z(z: int) -> Tuple[int, int]:
    """Return standard 18-column (row, col) for any Z in 1..118."""
    if z == 1:
        return 0, 0
    if z == 2:
        return 0, 17
    if 3 <= z <= 4:
        return 1, z - 3
    if 5 <= z <= 10:
        return 1, z + 7
    if 11 <= z <= 12:
        return 2, z - 11
    if 13 <= z <= 18:
        return 2, z - 1
    if 19 <= z <= 36:
        return 3, z - 19
    if 37 <= z <= 54:
        return 4, z - 37
    if 55 <= z <= 56:
        return 5, z - 55
    if 57 <= z <= 71:
        return 8, 3 + (z - 57)
    if 72 <= z <= 86:
        return 5, 3 + (z - 72)
    if 87 <= z <= 88:
        return 6, z - 87
    if 89 <= z <= 103:
        return 9, 3 + (z - 89)
    if 104 <= z <= 118:
        return 6, 3 + (z - 104)
    raise ValueError(f"Atomic number out of range: {z}")


def _read_embedded_payload() -> bytes:
    """Read the bundled elements.json.gz from package resources or PyInstaller bundle."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidate = Path(meipass) / "litept" / "resources" / "elements.json.gz"
        if candidate.is_file():
            return candidate.read_bytes()

    res_file = pkg_resources.files("litept.resources").joinpath("elements.json.gz")
    return res_file.read_bytes()


def load_element_database() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Load all 118 elements and curated properties from the embedded gzipped JSON."""
    raw_gz = _read_embedded_payload()
    payload = json.loads(gzip.decompress(raw_gz).decode("utf-8"))

    elements: List[Dict[str, Any]] = payload["elements"]
    properties: List[Dict[str, Any]] = payload["properties"]

    for elem in elements:
        row_idx, col_idx = grid_coords_for_z(int(elem["z"]))
        elem["row"] = row_idx
        elem["col"] = col_idx

    return elements, properties


def export_selection_csv(
    selected_zs: Sequence[int],
    by_z: Dict[int, Dict[str, Any]],
    properties: Sequence[Dict[str, Any]],
) -> str:
    buf = io.StringIO()
    cols = ["z", "symbol", "name", "category"] + [p["key"] for p in properties]
    writer = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
    writer.writeheader()
    for z in sorted(selected_zs):
        elem = by_z.get(z)
        if elem:
            writer.writerow(elem)
    return buf.getvalue()
