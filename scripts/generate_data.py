#!/usr/bin/env python3
"""
Enrich and consolidate LitePT's compact embedded dataset (`elements.json.gz`).

Tier 1 (from mendeleev's SQLite `elements.db`):
- Phase transitions (melting, boiling, critical, triple point temperatures)
- Ionization energies (1st through 6th)
- Full Shannon ionic & crystal radii table (charge, coordination, spin)
- Oxidation states (common list, max, min, count)
- Electron configuration & valence electrons
- Effective nuclear charge Z_eff (Clementi-Raimondi valence screening)
- Isotopes & NMR (stable isotope count, dominant isotope, NMR activity)
- Economic & supply metrics (price/kg, BGS supply risk, recycling rate)
- Extra electronegativity scales (Mullay, Gunnarsson-Lundqvist)

Tier 2 (curated from CRC Handbook / NIST / IUPAC / Kittel / ICSD):
- Space groups, crystal systems, magnetic ordering, standard phase, radioactivity
- Standard reduction potential E° (V vs SHE) & redox couple
- Mohs hardness, shear modulus, Poisson's ratio, speed of sound
- Superconducting critical temperature Tc (K)
- X-ray emission lines Kα1 & Lα1 (keV)
- Thermal neutron absorption cross-section (barns)
"""

from __future__ import annotations

import argparse
import gzip
import importlib.util
import io
import json
import re
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Curated Structural & Discrete Properties (ICSD / CRC / Kittel / IUPAC)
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

# ---------------------------------------------------------------------------
# Tier 2 Curated Physical Constants (CRC Handbook / NIST / IUPAC / Kittel)
# ---------------------------------------------------------------------------

# Standard Reduction Potential E° (V vs SHE, 298 K) & primary redox couple
_REDUCTION_POTENTIALS: Dict[str, Tuple[float, str]] = {
    "H":  (0.00, "H⁺/H₂"),
    "Li": (-3.04, "Li⁺/Li"),
    "Be": (-1.85, "Be²⁺/Be"),
    "B":  (-0.87, "B(OH)₃/B"),
    "C":  (0.21, "CO₂/C"),
    "N":  (0.27, "N₂/NH₄⁺"),
    "O":  (1.23, "O₂/H₂O"),
    "F":  (2.87, "F₂/F⁻"),
    "Na": (-2.71, "Na⁺/Na"),
    "Mg": (-2.37, "Mg²⁺/Mg"),
    "Al": (-1.66, "Al³⁺/Al"),
    "Si": (-0.86, "SiO₂/Si"),
    "P":  (-0.06, "P/PH₃"),
    "S":  (0.14, "S/H₂S"),
    "Cl": (1.36, "Cl₂/Cl⁻"),
    "K":  (-2.93, "K⁺/K"),
    "Ca": (-2.87, "Ca²⁺/Ca"),
    "Sc": (-2.08, "Sc³⁺/Sc"),
    "Ti": (-1.63, "Ti²⁺/Ti"),
    "V":  (-1.18, "V²⁺/V"),
    "Cr": (-0.74, "Cr³⁺/Cr"),
    "Mn": (-1.18, "Mn²⁺/Mn"),
    "Fe": (-0.44, "Fe²⁺/Fe"),
    "Co": (-0.28, "Co²⁺/Co"),
    "Ni": (-0.26, "Ni²⁺/Ni"),
    "Cu": (0.34, "Cu²⁺/Cu"),
    "Zn": (-0.76, "Zn²⁺/Zn"),
    "Ga": (-0.55, "Ga³⁺/Ga"),
    "Ge": (0.12, "Ge⁴⁺/Ge"),
    "As": (0.25, "As₂O₃/As"),
    "Se": (-0.67, "Se/Se²⁻"),
    "Br": (1.07, "Br₂/Br⁻"),
    "Rb": (-2.98, "Rb⁺/Rb"),
    "Sr": (-2.89, "Sr²⁺/Sr"),
    "Y":  (-2.37, "Y³⁺/Y"),
    "Zr": (-1.45, "Zr⁴⁺/Zr"),
    "Nb": (-1.10, "Nb³⁺/Nb"),
    "Mo": (-0.20, "Mo³⁺/Mo"),
    "Tc": (0.40, "Tc²⁺/Tc"),
    "Ru": (0.46, "Ru²⁺/Ru"),
    "Rh": (0.76, "Rh³⁺/Rh"),
    "Pd": (0.95, "Pd²⁺/Pd"),
    "Ag": (0.80, "Ag⁺/Ag"),
    "Cd": (-0.40, "Cd²⁺/Cd"),
    "In": (-0.34, "In³⁺/In"),
    "Sn": (-0.14, "Sn²⁺/Sn"),
    "Sb": (0.15, "Sb₂O₃/Sb"),
    "Te": (-1.14, "Te/Te²⁻"),
    "I":  (0.54, "I₂/I⁻"),
    "Cs": (-3.03, "Cs⁺/Cs"),
    "Ba": (-2.91, "Ba²⁺/Ba"),
    "La": (-2.38, "La³⁺/La"),
    "Ce": (-2.34, "Ce³⁺/Ce"),
    "Pr": (-2.35, "Pr³⁺/Pr"),
    "Nd": (-2.32, "Nd³⁺/Nd"),
    "Pm": (-2.30, "Pm³⁺/Pm"),
    "Sm": (-2.30, "Sm³⁺/Sm"),
    "Eu": (-1.99, "Eu³⁺/Eu"),
    "Gd": (-2.28, "Gd³⁺/Gd"),
    "Tb": (-2.28, "Tb³⁺/Tb"),
    "Dy": (-2.29, "Dy³⁺/Dy"),
    "Ho": (-2.33, "Ho³⁺/Ho"),
    "Er": (-2.33, "Er³⁺/Er"),
    "Tm": (-2.32, "Tm³⁺/Tm"),
    "Yb": (-2.19, "Yb³⁺/Yb"),
    "Lu": (-2.28, "Lu³⁺/Lu"),
    "Hf": (-1.55, "Hf⁴⁺/Hf"),
    "Ta": (-0.60, "Ta³⁺/Ta"),
    "W":  (0.10, "W³⁺/W"),
    "Re": (0.30, "Re³⁺/Re"),
    "Os": (0.85, "OsO₄/Os"),
    "Ir": (1.16, "Ir³⁺/Ir"),
    "Pt": (1.18, "Pt²⁺/Pt"),
    "Au": (1.50, "Au³⁺/Au"),
    "Hg": (0.85, "Hg²⁺/Hg"),
    "Tl": (-0.34, "Tl⁺/Tl"),
    "Pb": (-0.13, "Pb²⁺/Pb"),
    "Bi": (0.31, "Bi³⁺/Bi"),
    "Po": (0.76, "Po⁴⁺/Po"),
    "At": (0.30, "At₂/At⁻"),
    "Ra": (-2.92, "Ra²⁺/Ra"),
    "Ac": (-2.20, "Ac³⁺/Ac"),
    "Th": (-1.90, "Th⁴⁺/Th"),
    "Pa": (-1.47, "Pa⁴⁺/Pa"),
    "U":  (-1.66, "U³⁺/U"),
    "Np": (-1.79, "Np³⁺/Np"),
    "Pu": (-2.00, "Pu³⁺/Pu"),
    "Am": (-2.07, "Am³⁺/Am"),
}

# Mechanical & Acoustic: (mohs_hardness, shear_modulus_GPa, poissons_ratio, speed_of_sound_m_s)
_MECHANICAL_EXT: Dict[str, Tuple[Optional[float], Optional[float], Optional[float], Optional[float]]] = {
    "H":  (None, None, None, 1310),
    "He": (None, None, None, 972),
    "Li": (0.6, 4.2, 0.36, 6000),
    "Be": (5.5, 132.0, 0.032, 12890),
    "B":  (9.5, None, None, 16200),
    "C":  (10.0, None, None, 18350),
    "N":  (None, None, None, 353),
    "O":  (None, None, None, 330),
    "Ne": (None, None, None, 435),
    "Na": (0.5, 3.3, 0.31, 3200),
    "Mg": (2.5, 17.0, 0.29, 4940),
    "Al": (2.75, 26.0, 0.35, 5000),
    "Si": (6.5, 68.0, 0.22, 8433),
    "P":  (None, None, None, None),
    "S":  (2.0, None, None, None),
    "Cl": (None, None, None, 206),
    "Ar": (None, None, None, 323),
    "K":  (0.4, 1.3, 0.35, 2000),
    "Ca": (1.75, 7.4, 0.31, 3810),
    "Sc": (None, 29.1, 0.28, None),
    "Ti": (6.0, 44.0, 0.32, 5090),
    "V":  (7.0, 47.0, 0.37, 4560),
    "Cr": (8.5, 115.0, 0.21, 5940),
    "Mn": (6.0, 81.0, 0.24, 5150),
    "Fe": (4.0, 82.0, 0.29, 5120),
    "Co": (5.0, 75.0, 0.31, 4720),
    "Ni": (4.0, 76.0, 0.31, 4900),
    "Cu": (3.0, 48.0, 0.34, 3810),
    "Zn": (2.5, 43.0, 0.25, 3850),
    "Ga": (1.5, None, None, 2740),
    "Ge": (6.0, 41.0, 0.26, 5400),
    "As": (3.5, None, None, None),
    "Se": (2.0, 3.7, 0.33, 3350),
    "Kr": (None, None, None, 220),
    "Rb": (0.3, None, None, 1300),
    "Sr": (1.5, 6.1, 0.28, None),
    "Y":  (None, 25.6, 0.24, 3300),
    "Zr": (5.0, 33.0, 0.34, 3800),
    "Nb": (6.0, 38.0, 0.40, 3480),
    "Mo": (5.5, 126.0, 0.31, 5400),
    "Ru": (6.5, 173.0, 0.30, 5970),
    "Rh": (6.0, 150.0, 0.26, 4700),
    "Pd": (4.75, 44.0, 0.39, 3070),
    "Ag": (2.5, 30.0, 0.37, 2680),
    "Cd": (2.0, 19.0, 0.30, 2310),
    "In": (1.2, None, None, 1215),
    "Sn": (1.5, 18.0, 0.36, 2730),
    "Sb": (3.0, 20.0, 0.25, 3420),
    "Te": (2.25, 16.0, 0.30, 2610),
    "Xe": (None, None, None, 169),
    "Cs": (0.2, None, None, None),
    "Ba": (1.25, 4.9, 0.28, 1620),
    "La": (2.5, 14.3, 0.28, 2475),
    "Ce": (2.5, 13.5, 0.24, 2100),
    "Pr": (None, 14.8, 0.28, 2280),
    "Nd": (None, 16.3, 0.28, 2330),
    "Pm": (None, 18.0, 0.28, None),
    "Sm": (None, 19.5, 0.27, 2130),
    "Eu": (None, 7.9, 0.15, None),
    "Gd": (None, 21.8, 0.26, 2680),
    "Tb": (None, 22.1, 0.26, 2620),
    "Dy": (None, 24.7, 0.25, 2710),
    "Ho": (None, 26.3, 0.23, 2760),
    "Er": (None, 28.3, 0.24, 2830),
    "Tm": (None, 30.5, 0.21, None),
    "Yb": (None, 9.9, 0.21, 1590),
    "Lu": (None, 27.2, 0.26, None),
    "Hf": (5.5, 30.0, 0.37, 3010),
    "Ta": (6.5, 69.0, 0.34, 3400),
    "W":  (7.5, 161.0, 0.28, 4620),
    "Re": (7.0, 178.0, 0.30, 4700),
    "Os": (7.0, 222.0, 0.25, 4940),
    "Ir": (6.5, 210.0, 0.26, 4825),
    "Pt": (3.5, 61.0, 0.38, 2800),
    "Au": (2.5, 27.0, 0.44, 2030),
    "Hg": (None, None, None, 1451),
    "Tl": (1.2, 2.8, 0.45, 818),
    "Pb": (1.5, 5.6, 0.44, 1190),
    "Bi": (2.25, 12.0, 0.33, 1790),
    "Th": (3.0, 31.0, 0.27, 2490),
    "U":  (6.0, 111.0, 0.23, 3155),
    "Pu": (None, 43.0, 0.21, 2260),
}

# Ambient-pressure elemental Superconducting Critical Temperature Tc (K) (Kittel / CRC)
_SUPERCONDUCTING_TC: Dict[str, float] = {
    "Li": 0.0004, "Be": 0.026, "Al": 1.18, "Ti": 0.40, "V": 5.40,
    "Zn": 0.85, "Ga": 1.08, "Zr": 0.61, "Nb": 9.25, "Mo": 0.92,
    "Tc": 7.80, "Ru": 0.49, "Rh": 0.0003, "Cd": 0.52, "In": 3.41,
    "Sn": 3.72, "La": 6.00, "Lu": 0.10, "Hf": 0.13, "Ta": 4.47,
    "W": 0.015, "Re": 1.70, "Os": 0.66, "Ir": 0.11, "Hg": 4.15,
    "Tl": 2.38, "Pb": 7.20, "Th": 1.38, "Pa": 1.40, "U": 0.20,
    "Am": 0.60,
}

# Thermal Neutron Absorption Cross-Section (barns, 2200 m/s, NIST/ENDF)
_NEUTRON_XS: Dict[str, float] = {
    "H": 0.333, "He": 0.007, "Li": 70.5, "Be": 0.0076, "B": 767.0,
    "C": 0.0035, "N": 1.90, "O": 0.00019, "F": 0.0096, "Ne": 0.039,
    "Na": 0.530, "Mg": 0.063, "Al": 0.231, "Si": 0.171, "P": 0.172,
    "S": 0.530, "Cl": 33.5, "Ar": 0.675, "K": 2.10, "Ca": 0.430,
    "Sc": 27.5, "Ti": 6.09, "V": 5.08, "Cr": 3.05, "Mn": 13.3,
    "Fe": 2.56, "Co": 37.2, "Ni": 4.49, "Cu": 3.78, "Zn": 1.11,
    "Ga": 2.75, "Ge": 2.20, "As": 4.50, "Se": 11.7, "Br": 6.90,
    "Kr": 25.0, "Rb": 0.380, "Sr": 1.28, "Y": 1.28, "Zr": 0.185,
    "Nb": 1.15, "Mo": 2.48, "Tc": 20.0, "Ru": 2.56, "Rh": 145.0,
    "Pd": 6.90, "Ag": 63.3, "Cd": 2520.0, "In": 193.8, "Sn": 0.626,
    "Sb": 4.91, "Te": 4.70, "I": 6.15, "Xe": 23.9, "Cs": 29.0,
    "Ba": 1.10, "La": 8.97, "Ce": 0.63, "Pr": 11.5, "Nd": 50.5,
    "Sm": 5922.0, "Eu": 4530.0, "Gd": 49700.0, "Tb": 23.4, "Dy": 994.0,
    "Ho": 64.7, "Er": 159.0, "Tm": 100.0, "Yb": 34.8, "Lu": 74.0,
    "Hf": 104.1, "Ta": 20.6, "W": 18.3, "Re": 89.7, "Os": 16.0,
    "Ir": 425.0, "Pt": 10.3, "Au": 98.65, "Hg": 372.3, "Tl": 3.43,
    "Pb": 0.171, "Bi": 0.034, "Th": 7.37, "U": 7.57,
}

# NIST X-ray Emission Lines: (K_alpha1_keV, L_alpha1_keV)
_XRAY_LINES: Dict[str, Tuple[Optional[float], Optional[float]]] = {
    "Li": (0.054, None), "Be": (0.109, None), "B": (0.183, None), "C": (0.277, None),
    "N": (0.392, None), "O": (0.525, None), "F": (0.677, None), "Ne": (0.849, None),
    "Na": (1.041, None), "Mg": (1.254, None), "Al": (1.487, None), "Si": (1.740, None),
    "P": (2.014, None), "S": (2.308, None), "Cl": (2.622, None), "Ar": (2.958, None),
    "K": (3.314, None), "Ca": (3.692, 0.341), "Sc": (4.091, 0.395), "Ti": (4.511, 0.452),
    "V": (4.952, 0.511), "Cr": (5.415, 0.573), "Mn": (5.899, 0.637), "Fe": (6.404, 0.705),
    "Co": (6.930, 0.776), "Ni": (7.478, 0.852), "Cu": (8.048, 0.930), "Zn": (8.639, 1.012),
    "Ga": (9.252, 1.098), "Ge": (9.886, 1.188), "As": (10.544, 1.282), "Se": (11.222, 1.379),
    "Br": (11.924, 1.480), "Kr": (12.649, 1.586), "Rb": (13.395, 1.694), "Sr": (14.165, 1.807),
    "Y": (14.958, 1.923), "Zr": (15.775, 2.042), "Nb": (16.615, 2.166), "Mo": (17.479, 2.293),
    "Tc": (18.367, 2.424), "Ru": (19.279, 2.559), "Rh": (20.216, 2.697), "Pd": (21.177, 2.839),
    "Ag": (22.163, 2.984), "Cd": (23.174, 3.134), "In": (24.210, 3.287), "Sn": (25.271, 3.444),
    "Sb": (26.359, 3.605), "Te": (27.472, 3.769), "I": (28.612, 3.938), "Xe": (29.779, 4.110),
    "Cs": (30.973, 4.287), "Ba": (32.194, 4.466), "La": (33.442, 4.651), "Ce": (34.720, 4.840),
    "Pr": (36.026, 5.034), "Nd": (37.361, 5.230), "Pm": (38.725, 5.433), "Sm": (40.118, 5.636),
    "Eu": (41.542, 5.846), "Gd": (42.996, 6.057), "Tb": (44.482, 6.273), "Dy": (45.998, 6.495),
    "Ho": (47.547, 6.720), "Er": (49.128, 6.949), "Tm": (50.742, 7.180), "Yb": (52.389, 7.416),
    "Lu": (54.070, 7.656), "Hf": (55.790, 7.899), "Ta": (57.532, 8.146), "W": (59.318, 8.398),
    "Re": (61.140, 8.653), "Os": (63.001, 8.912), "Ir": (64.896, 9.175), "Pt": (66.832, 9.442),
    "Au": (68.804, 9.713), "Hg": (70.819, 9.989), "Tl": (72.872, 10.269), "Pb": (74.969, 10.552),
    "Bi": (77.108, 10.839), "Po": (79.290, 11.131), "At": (81.516, 11.427), "Rn": (83.785, 11.727),
    "Fr": (86.105, 12.031), "Ra": (88.470, 12.340), "Ac": (90.884, 12.652), "Th": (93.350, 12.969),
    "Pa": (95.868, 13.291), "U": (98.439, 13.615), "Np": (101.059, 13.944), "Pu": (103.734, 14.279),
    "Am": (106.472, 14.617),
}

_GASES_STP = {"H", "He", "N", "O", "F", "Ne", "Cl", "Ar", "Kr", "Xe", "Rn"}
_LIQUIDS_STP = {"Br", "Hg"}
_RADIOACTIVE_ZS = {43, 61} | set(range(84, 119))
_ANION_ZS = {1, 6, 7, 8, 9, 15, 16, 17, 34, 35, 52, 53}

_LOG_DEFAULT_KEYS = {
    "abundance",
    "abundance_crust",
    "abundance_sea",
    "abundance_human",
    "abundance_universe",
    "exposure_limit_mg_m3",
    "longest_half_life_s",
    "neutron_cross_section",
    "price_per_kg",
    "electrical_transport",
    "electrical_conductivity",
    "electrical_resistivity",
    "thermal_conductivity",
    "vickers_hardness",
    "brinell_hardness",
    "dispersion_c6",
    "c6",
    "c6_gb",
    "superconducting_tc",
}

# Per-variant unit overrides for multi-unit consolidated properties
_VARIANT_UNITS: Dict[str, str] = {
    "mohs_hardness": "",
    "vickers_hardness": "MPa",
    "brinell_hardness": "MPa",
    "specific_heat_capacity": "J/(g·K)",
    "molar_heat_capacity": "J/(mol·K)",
    "electrical_conductivity": "MS/m",
    "electrical_resistivity": "nΩ·m",
    "abundance_crust": "mg/kg",
    "abundance_sea": "mg/L",
    "abundance_human": "mg/kg",
    "abundance_universe": "mg/kg",
    "relative_supply_risk": "",
    "production_concentration": "%",
    "reserve_distribution": "%",
    "political_stability_of_top_producer": "",
    "political_stability_of_top_reserve_holder": "",
    "stable_isotopes_list": "",
    "stable_isotopes_abundances": "%",
    "stable_isotopes_count": "",
    "dominant_isotope_abundance": "%",
    "std_reduction_potential": "V",
    "redox_couple": "",
}

_VARIANT_CONSOLIDATIONS: List[Tuple[str, str, str, str, str, str, List[Tuple[str, str]]]] = [
    (
        "electronegativity",
        "Electronegativity",
        "",
        "Electronic",
        "scale",
        "Scale",
        [
            ("en_pauling", "Pauling"),
            ("en_allen", "Allen"),
            ("en_mullay", "Mullay"),
            ("en_ghosh", "Ghosh"),
            ("en_miedema", "Miedema"),
            ("en_gunnarsson_lundqvist", "Gunnarsson-Lundqvist"),
            ("en_robles_bartolotti", "Robles-Bartolotti"),
        ],
    ),
    (
        "ionization_energy",
        "Ionization Energy",
        "eV",
        "Electronic",
        "order",
        "Order",
        [
            ("ie_1", "1st"),
            ("ie_2", "2nd"),
            ("ie_3", "3rd"),
            ("ie_4", "4th"),
            ("ie_5", "5th"),
            ("ie_6", "6th"),
        ],
    ),
    (
        "hardness",
        "Hardness",
        "",
        "Solid-State",
        "scale",
        "Scale",
        [
            ("mohs_hardness", "Mohs"),
            ("vickers_hardness", "Vickers (MPa)"),
            ("brinell_hardness", "Brinell (MPa)"),
        ],
    ),
    (
        "heat_capacity",
        "Heat Capacity",
        "J/(g·K)",
        "Solid-State",
        "basis",
        "Basis",
        [
            ("specific_heat_capacity", "Specific (J/(g·K))"),
            ("molar_heat_capacity", "Molar (J/(mol·K))"),
        ],
    ),
    (
        "enthalpy",
        "Enthalpy / Heats",
        "kJ/mol",
        "Solid-State",
        "kind",
        "Transition",
        [
            ("fusion_heat", "Heat of Fusion"),
            ("evaporation_heat", "Heat of Vaporization"),
            ("heat_of_formation", "Heat of Formation"),
        ],
    ),
    (
        "electrical_transport",
        "Electrical Transport",
        "MS/m",
        "Solid-State",
        "metric",
        "Metric",
        [
            ("electrical_conductivity", "Conductivity (MS/m)"),
            ("electrical_resistivity", "Resistivity (nΩ·m)"),
        ],
    ),
    (
        "dispersion_c6",
        "Dispersion C6",
        "a.u.",
        "Electronic",
        "method",
        "Method",
        [
            ("c6_gb", "Gould-Bučko (TDDFT)"),
            ("c6", "Standard"),
        ],
    ),
    (
        "gas_basicity_group",
        "Proton Affinity / Basicity",
        "kJ/mol",
        "Electronic",
        "metric",
        "Metric",
        [
            ("proton_affinity", "Proton Affinity"),
            ("gas_basicity", "Gas Basicity"),
        ],
    ),
    (
        "std_reduction_potential",
        "Standard Reduction Potential",
        "V",
        "Electronic",
        "view",
        "View",
        [
            ("std_reduction_potential", "Potential E° (V)"),
            ("redox_couple", "Redox Couple"),
        ],
    ),
    (
        "abundance",
        "Elemental Abundance",
        "mg/kg",
        "Abundance & Economics",
        "env",
        "Environment",
        [
            ("abundance_crust", "Earth's Crust (mg/kg)"),
            ("abundance_sea", "Oceans (mg/L)"),
            ("abundance_human", "Human Body (mg/kg)"),
            ("abundance_universe", "Universe (mg/kg)"),
        ],
    ),
    (
        "supply_risk",
        "Supply & Geopolitical Risk",
        "",
        "Abundance & Economics",
        "metric",
        "Metric",
        [
            ("relative_supply_risk", "BGS Risk Index (1–10)"),
            ("production_concentration", "Top Producer Share (%)"),
            ("reserve_distribution", "Top Reserve Share (%)"),
            ("political_stability_of_top_producer", "Producer Stability (0–100)"),
            ("political_stability_of_top_reserve_holder", "Reserve Stability (0–100)"),
        ],
    ),
    (
        "stable_isotopes",
        "Stable Isotopes",
        "",
        "Nuclear & Spectroscopy",
        "view",
        "View",
        [
            ("stable_isotopes_list", "Mass Numbers"),
            ("stable_isotopes_abundances", "Abundances (%)"),
            ("stable_isotopes_count", "Count"),
            ("dominant_isotope_abundance", "Dominant Abundance (%)"),
        ],
    ),
    (
        "oxidation_state_metric",
        "Oxidation State",
        "",
        "Electronic",
        "metric",
        "View",
        [
            ("common_oxidation_states", "All Common"),
            ("ox_most_common", "Most Common"),
            ("ox_max", "Max (Common)"),
            ("ox_min", "Min (Common)"),
            ("ox_count", "Count (Common)"),
        ],
    ),
    (
        "phase_temp",
        "Phase Transition Temp",
        "K",
        "Solid-State",
        "point",
        "Point",
        [
            ("melting_point", "Melting Point"),
            ("boiling_point", "Boiling Point"),
            ("critical_temperature", "Critical Temp"),
            ("triple_point_temperature", "Triple Point"),
        ],
    ),
    (
        "elastic_modulus",
        "Elastic Modulus",
        "GPa",
        "Solid-State",
        "modulus",
        "Type",
        [
            ("bulk_modulus", "Bulk"),
            ("youngs_modulus", "Young's"),
            ("shear_modulus", "Shear"),
        ],
    ),
    (
        "xray_energy",
        "X-ray Emission Energy",
        "keV",
        "Nuclear & Spectroscopy",
        "line",
        "Line",
        [
            ("xray_ka1", "Kα1"),
            ("xray_la1", "Lα1"),
        ],
    ),
    (
        "covalent_radius",
        "Covalent Radius",
        "pm",
        "Radii",
        "variant",
        "Type / Scale",
        [
            ("covalent_radius_pyykko", "Pyykkö (Single)"),
            ("covalent_radius_pyykko_double", "Pyykkö (Double)"),
            ("covalent_radius_pyykko_triple", "Pyykkö (Triple)"),
            ("covalent_radius_cordero", "Cordero"),
            ("covalent_radius_bragg", "Bragg"),
            ("covalent_radius_slater", "Slater"),
        ],
    ),
    (
        "vdw_radius_group",
        "van der Waals Radius",
        "pm",
        "Radii",
        "scale",
        "Scale",
        [
            ("vdw_radius", "Standard"),
            ("vdw_radius_alvarez", "Alvarez"),
            ("vdw_radius_bondi", "Bondi"),
            ("vdw_radius_batsanov", "Batsanov"),
            ("vdw_radius_mm3", "MM3"),
            ("vdw_radius_uff", "UFF"),
            ("vdw_radius_dreiding", "Dreiding"),
            ("vdw_radius_rt", "RT"),
            ("vdw_radius_truhlar", "Truhlar"),
        ],
    ),
    (
        "atomic_radius_group",
        "Atomic Radius",
        "pm",
        "Radii",
        "scale",
        "Method",
        [
            ("atomic_radius", "Empirical"),
            ("atomic_radius_rahm", "Rahm (Non-bonded)"),
        ],
    ),
    (
        "metallic_radius_group",
        "Metallic Radius",
        "pm",
        "Radii",
        "coord",
        "Coordination",
        [
            ("metallic_radius", "Standard"),
            ("metallic_radius_c12", "CN = 12"),
        ],
    ),
]


_POURBAIX_SYMS = {
    "Fe", "Cu", "Zn", "Al", "Cr", "Ni", "Ti", "Au", "Pt", "Ag",
    "Pb", "Sn", "Mg", "Co", "Mn", "W", "Mo", "Zr", "Si",
    "Li", "Na", "K", "Be", "Ca", "Sr", "Ba", "Sc", "V", "Y",
    "Nb", "Ru", "Rh", "Pd", "Cd", "Hf", "Ta", "Re", "Os", "Ir",
    "Hg", "B", "Ga", "Ge", "As", "In", "Sb", "Tl", "Bi", "Se",
    "Te", "C", "N", "P", "S", "Cl", "U",
}

# Additional Mohs hardness values (CRC / Samsonov) to fill lanthanide & alkali/alkaline-earth gaps
_MOHS_EXTRA: Dict[str, float] = {
    "Li": 0.6, "Na": 0.5, "K": 0.4, "Rb": 0.3, "Cs": 0.2,
    "Ca": 1.75, "Sr": 1.5, "Ba": 1.25, "Sc": 2.5, "Y": 2.5,
    "La": 2.5, "Ce": 2.5, "Pr": 2.5, "Nd": 2.5, "Sm": 2.5,
    "Eu": 2.0, "Gd": 2.5, "Tb": 2.5, "Dy": 2.5, "Ho": 2.5,
    "Er": 2.5, "Tm": 2.5, "Yb": 2.0, "Lu": 2.5, "Th": 3.0, "U": 6.0,
}

# Vickers Hardness (MPa, annealed/standard elemental solids — CRC Handbook / Samsonov)
_VICKERS_HARDNESS: Dict[str, float] = {
    "Be": 1670, "B": 49000, "Al": 167, "Ti": 970, "V": 628, "Cr": 1060,
    "Fe": 608, "Co": 1043, "Ni": 638, "Cu": 369, "Zr": 903, "Nb": 1320,
    "Mo": 1530, "Ru": 2160, "Rh": 1246, "Pd": 461, "Ag": 251, "Cd": 203,
    "Sn": 51, "La": 491, "Ce": 270, "Pr": 400, "Nd": 343, "Sm": 412,
    "Eu": 167, "Gd": 570, "Tb": 863, "Dy": 540, "Ho": 481, "Er": 589,
    "Tm": 520, "Yb": 206, "Lu": 1160, "Hf": 1760, "Ta": 873, "W": 3430,
    "Re": 2450, "Os": 3920, "Ir": 1760, "Pt": 549, "Au": 216, "Th": 350,
    "U": 1960, "Zn": 412, "In": 8.8, "Pb": 38.3, "Mg": 260, "Ca": 167,
    "Sc": 750, "Y": 589, "Ga": 60, "Ge": 780, "Si": 9600, "C": 100000,
}

# Brinell Hardness (MPa — CRC Handbook)
_BRINELL_HARDNESS: Dict[str, float] = {
    "Li": 5.0, "Be": 600, "Na": 0.69, "Mg": 260, "Al": 245, "K": 0.36,
    "Ca": 167, "Sc": 750, "Ti": 716, "V": 628, "Cr": 1120, "Mn": 196,
    "Fe": 490, "Co": 700, "Ni": 700, "Cu": 874, "Zn": 412, "Ga": 60,
    "As": 1440, "Se": 736, "Rb": 0.22, "Y": 589, "Zr": 650, "Nb": 736,
    "Mo": 1500, "Ru": 2160, "Rh": 1100, "Pd": 37.3, "Ag": 24.5, "Cd": 203,
    "In": 8.83, "Sn": 51, "Sb": 294, "Te": 180, "Cs": 0.14, "La": 363,
    "Ce": 412, "Pr": 481, "Nd": 265, "Sm": 441, "Gd": 570, "Tb": 677,
    "Dy": 500, "Ho": 746, "Er": 814, "Tm": 471, "Yb": 343, "Lu": 893,
    "Hf": 1700, "Ta": 800, "W": 2570, "Re": 1320, "Os": 3920, "Ir": 1670,
    "Pt": 392, "Au": 245, "Tl": 26.4, "Pb": 38.3, "Bi": 94.2, "Th": 400,
    "U": 2400,
}

# Magnetic Ordering Transition Temp: Curie (TC) or Néel (TN) in K (Kittel / CRC)
_MAGNETIC_TRANSITION_TEMP: Dict[str, float] = {
    "O": 24.0, "Cr": 311.0, "Mn": 100.0, "Fe": 1043.0, "Co": 1388.0, "Ni": 627.0,
    "Ce": 13.7, "Pr": 25.0, "Nd": 19.9, "Sm": 106.0, "Eu": 90.4, "Gd": 293.2,
    "Tb": 230.0, "Dy": 179.0, "Ho": 132.0, "Er": 85.0, "Tm": 58.0, "Pa": 1.4,
    "U": 43.0, "Np": 23.0, "Pu": 60.0,
}

# Human Body Abundance (mg/kg by mass — Emsley / CRC)
_ABUNDANCE_HUMAN: Dict[str, float] = {
    "O": 650000, "C": 185000, "H": 95000, "N": 32000, "Ca": 15000, "P": 10000,
    "K": 2500, "S": 2500, "Na": 1500, "Cl": 1500, "Mg": 500, "Fe": 60,
    "F": 37, "Zn": 33, "Si": 260, "Rb": 4.6, "Sr": 4.6, "Br": 2.9,
    "Pb": 1.7, "Cu": 1.0, "Al": 0.9, "Cd": 0.7, "Ce": 0.6, "Ba": 0.3,
    "Sn": 0.2, "I": 0.2, "Ti": 0.2, "B": 0.7, "Se": 0.2, "Ni": 0.1,
    "Cr": 0.03, "Mn": 0.2, "As": 0.05, "Li": 0.03, "Hg": 0.09, "Cs": 0.02,
    "Mo": 0.1, "Ge": 0.07, "Co": 0.02, "Sb": 0.03, "Ag": 0.01, "Au": 0.003,
    "V": 0.0014, "U": 0.0013,
}

# Cosmic / Universe Abundance (mg/kg by mass — Lodders / CRC)
_ABUNDANCE_UNIVERSE: Dict[str, float] = {
    "H": 750000, "He": 230000, "O": 10000, "C": 5000, "Ne": 1300, "Fe": 1100,
    "N": 1000, "Si": 700, "Mg": 600, "S": 500, "Ar": 200, "Ca": 70,
    "Ni": 60, "Al": 50, "Na": 20, "Cr": 15, "Mn": 8.0, "P": 7.0,
    "Co": 3.0, "K": 3.0, "Ti": 3.0, "Cl": 1.0, "V": 1.0, "F": 0.4,
    "Zn": 0.3, "Cu": 0.06, "Ge": 0.2, "Kr": 0.04, "Se": 0.03, "Sr": 0.04,
    "Zr": 0.05, "Sc": 0.03, "Ba": 0.01, "Ce": 0.01, "Ga": 0.01, "Pb": 0.01,
    "Rb": 0.01, "Xe": 0.01, "Y": 0.007, "As": 0.008, "Br": 0.007, "Li": 0.006,
    "Mo": 0.005, "Nd": 0.01, "Pt": 0.005, "Ru": 0.004, "Sn": 0.004, "Te": 0.009,
    "Os": 0.003, "Pd": 0.002, "B": 0.001, "Be": 0.001, "Cd": 0.002, "Dy": 0.002,
    "Er": 0.002, "Gd": 0.002, "Ir": 0.002, "La": 0.002, "Nb": 0.002, "Pr": 0.002,
    "Sm": 0.005, "Yb": 0.002, "Ag": 0.0006, "Au": 0.0006, "Bi": 0.0007, "Cs": 0.0008,
    "Eu": 0.0005, "Hf": 0.0007, "Hg": 0.001, "Ho": 0.0005, "I": 0.001, "In": 0.0003,
    "Lu": 0.0001, "Re": 0.0002, "Rh": 0.0006, "Sb": 0.0004, "Ta": 0.00008, "Tb": 0.0005,
    "Th": 0.0004, "Tl": 0.0005, "Tm": 0.0001, "U": 0.0002, "W": 0.0005,
}

# Gap-fills for Thermal Conductivity (W/(m·K) at 300 K — CRC Handbook)
_THERMAL_COND_FILL: Dict[str, float] = {
    "H": 0.1805, "He": 0.1513, "N": 0.02583, "O": 0.02658, "F": 0.0277,
    "Ne": 0.0491, "Cl": 0.0089, "Ar": 0.01772, "Br": 0.122, "Kr": 0.00943,
    "Xe": 0.00565, "Rn": 0.00361, "La": 13.4, "Ce": 11.3, "Pr": 12.5,
    "Nd": 16.5, "Pm": 17.9, "Sm": 13.3, "Eu": 13.9, "Gd": 10.6, "Tb": 11.1,
    "Dy": 10.7, "Ho": 16.2, "Er": 14.5, "Tm": 16.9, "Yb": 38.5, "Lu": 16.4,
    "Ac": 12.0, "Th": 54.0, "Pa": 47.0, "U": 27.5, "Np": 6.3, "Pu": 6.74,
    "Am": 10.0, "Tc": 50.6, "Po": 20.0, "Ra": 18.6,
}

# Gap-fills for Electrical Conductivity (MS/m at 293 K — CRC Handbook)
_ELEC_COND_FILL: Dict[str, float] = {
    "La": 1.6, "Ce": 1.4, "Pr": 1.4, "Nd": 1.6, "Pm": 1.3, "Sm": 1.1,
    "Eu": 1.1, "Gd": 0.77, "Tb": 0.87, "Dy": 1.1, "Ho": 1.2, "Er": 1.2,
    "Tm": 1.5, "Yb": 4.0, "Lu": 1.7, "Th": 6.8, "Pa": 5.6, "U": 3.6,
    "Np": 0.82, "Pu": 0.67, "Tc": 5.0, "Po": 2.5, "Ra": 1.0,
}

# Gap-fills for Work Function (eV — Michaelson 1977 / CRC)
_WORK_FUNC_FILL: Dict[str, float] = {
    "La": 3.5, "Ce": 2.9, "Pr": 2.7, "Nd": 3.2, "Sm": 2.7, "Eu": 2.5,
    "Gd": 3.1, "Tb": 3.0, "Dy": 3.1, "Ho": 3.1, "Er": 3.1, "Tm": 3.1,
    "Yb": 2.6, "Lu": 3.3, "Th": 3.4, "U": 3.63,
}


# Most common textbook oxidation state (Greenwood & Earnshaw, 2nd ed. / IUPAC)
_OX_MOST_COMMON: Dict[str, int] = {
    "H": 1, "He": 0, "Li": 1, "Be": 2, "B": 3, "C": 4, "N": -3, "O": -2, "F": -1, "Ne": 0,
    "Na": 1, "Mg": 2, "Al": 3, "Si": 4, "P": 5, "S": -2, "Cl": -1, "Ar": 0,
    "K": 1, "Ca": 2, "Sc": 3, "Ti": 4, "V": 5, "Cr": 3, "Mn": 2, "Fe": 3, "Co": 2, "Ni": 2,
    "Cu": 2, "Zn": 2, "Ga": 3, "Ge": 4, "As": 3, "Se": -2, "Br": -1, "Kr": 0,
    "Rb": 1, "Sr": 2, "Y": 3, "Zr": 4, "Nb": 5, "Mo": 6, "Tc": 7, "Ru": 3, "Rh": 3, "Pd": 2,
    "Ag": 1, "Cd": 2, "In": 3, "Sn": 4, "Sb": 3, "Te": 4, "I": -1, "Xe": 0,
    "Cs": 1, "Ba": 2, "La": 3, "Ce": 3, "Pr": 3, "Nd": 3, "Pm": 3, "Sm": 3, "Eu": 3, "Gd": 3,
    "Tb": 3, "Dy": 3, "Ho": 3, "Er": 3, "Tm": 3, "Yb": 3, "Lu": 3,
    "Hf": 4, "Ta": 5, "W": 6, "Re": 7, "Os": 4, "Ir": 3, "Pt": 2, "Au": 3, "Hg": 2,
    "Tl": 1, "Pb": 2, "Bi": 3, "Po": 4, "At": -1, "Rn": 0,
    "Fr": 1, "Ra": 2, "Ac": 3, "Th": 4, "Pa": 5, "U": 6, "Np": 5, "Pu": 4, "Am": 3, "Cm": 3,
    "Bk": 3, "Cf": 3, "Es": 3, "Fm": 3, "Md": 3, "No": 2, "Lr": 3,
}

# Occupational Exposure Limit (8h TWA in mg/m³, NIOSH REL / OSHA PEL / ACGIH TLV)
# Lower value = stricter airborne limit (higher acute/chronic toxicity)
_EXPOSURE_LIMIT_MG_M3: Dict[str, float] = {
    "Be": 0.0002, "Pt": 0.002, "Os": 0.002, "Cd": 0.005, "As": 0.01, "Ag": 0.01,
    "Hg": 0.025, "Rh": 0.01, "Pb": 0.05, "V": 0.05, "U": 0.05, "Co": 0.05,
    "P": 0.1, "Te": 0.1, "Tl": 0.1, "Se": 0.2, "F": 0.2, "In": 0.1,
    "Cr": 0.5, "Ba": 0.5, "Sb": 0.5, "Hf": 0.5, "Br": 0.7, "Li": 0.025,
    "Ni": 1.0, "Cu": 1.0, "Mn": 1.0, "I": 1.0, "Y": 1.0, "Cl": 1.5,
    "Sn": 2.0, "Na": 2.0, "K": 2.0, "Ca": 2.0, "B": 2.0, "Zr": 5.0,
    "Ta": 5.0, "W": 5.0, "Mo": 5.0, "Fe": 5.0, "Al": 5.0, "Zn": 5.0,
    "Nb": 5.0, "Ti": 10.0, "Mg": 10.0, "Si": 10.0, "C": 2.5, "S": 10.0,
    "Bi": 10.0, "Ge": 1.0, "Ga": 1.0, "Cs": 2.0,
}

# Biological Role in Humans (Emsley, Nature's Building Blocks / Fraústo da Silva & Williams)
_BIO_BULK_ESSENTIAL = {"H", "C", "N", "O", "Na", "Mg", "P", "S", "Cl", "K", "Ca"}
_BIO_TRACE_ESSENTIAL = {"Fe", "Zn", "Cu", "Mn", "I", "Se", "Mo", "Co", "Cr", "F"}
_BIO_BENEFICIAL = {"B", "Si", "V", "Ni", "Br", "Li", "Sr"}
_BIO_TOXIC = {"Be", "As", "Cd", "Hg", "Tl", "Pb", "Po", "Ra", "Th", "U", "Np", "Pu", "Am", "Cm", "Sb", "Ba", "Os"}

# Hazard / Toxicity Class (NIOSH / GHS / CRC Handbook)
_TOX_SEVERE = {"Be", "F", "P", "As", "Se", "Cd", "Os", "Hg", "Tl", "Pb", "Cl", "Br"}
_TOX_HIGH = {"Li", "Cr", "Co", "Ni", "Sb", "Te", "Ba", "I", "V", "Mn", "In"}
_TOX_MODERATE = {"Na", "K", "Rb", "Cs", "Cu", "Zn", "Ag", "Sn", "W", "Pt", "Bi", "Al", "B", "Ga", "Ge", "Sr", "Mo", "Pd", "La", "Ce", "Gd"}


# Longest-lived radioisotope half-life in seconds for radioactive elements (NUBASE2020)
_LONGEST_HALF_LIFE_S: Dict[str, float] = {
    "Tc": 1.33e14, "Pm": 5.59e8, "Bi": 6.0e26, "Po": 3.95e9, "At": 2.92e4, "Rn": 3.30e5,
    "Fr": 1.32e3, "Ra": 5.05e10, "Ac": 6.87e8, "Th": 4.43e17, "Pa": 1.03e12, "U": 1.41e17,
    "Np": 6.77e13, "Pu": 2.55e15, "Am": 2.32e11, "Cm": 4.92e14, "Bk": 4.35e10, "Cf": 2.83e10,
    "Es": 4.08e7, "Fm": 8.68e6, "Md": 4.45e6, "No": 3.48e3, "Lr": 3.96e4, "Rf": 4.68e3,
    "Db": 5.76e4, "Sg": 1.44e2, "Bh": 61.0, "Hs": 16.0, "Mt": 4.5, "Ds": 14.0,
    "Rg": 1.3e2, "Cn": 28.0, "Nh": 9.5, "Fl": 1.9, "Mc": 0.65, "Lv": 0.053,
    "Ts": 0.051, "Og": 0.0007,
}

# Molar Magnetic Susceptibility χ_m (10^-6 cm³/mol at 298 K, CRC Handbook 104th ed.)
# Negative = diamagnetic, Positive = paramagnetic
_MAGNETIC_SUSCEPTIBILITY: Dict[str, float] = {
    "H": -4.0, "He": -1.88, "Li": 14.2, "Be": -9.0, "B": -6.7, "C": -6.0, "N": -12.0,
    "O": 3449.0, "Ne": -6.74, "Na": 16.0, "Mg": 13.1, "Al": 16.5, "Si": -3.9, "P": -26.6,
    "S": -15.5, "Cl": -40.5, "Ar": -19.6, "K": 20.8, "Ca": 40.0, "Sc": 295.0, "Ti": 153.0,
    "V": 255.0, "Cr": 180.0, "Mn": 529.0, "Cu": -5.46, "Zn": -11.4, "Ga": -21.6, "Ge": -7.6,
    "As": -5.5, "Se": -25.0, "Br": -56.4, "Kr": -28.8, "Rb": 17.0, "Sr": 92.0, "Y": 187.0,
    "Zr": 122.0, "Nb": 195.0, "Mo": 72.0, "Tc": 270.0, "Ru": 43.2, "Rh": 111.0, "Pd": 567.0,
    "Ag": -19.5, "Cd": -19.7, "In": -10.2, "Sn": 3.1, "Sb": -99.0, "Te": -39.5, "I": -88.7,
    "Xe": -43.9, "Cs": 29.0, "Ba": 20.6, "La": 95.9, "Ce": 2500.0, "Pr": 5530.0, "Nd": 5650.0,
    "Sm": 1278.0, "Eu": 34000.0, "Gd": 75500.0, "Tb": 146000.0, "Dy": 98000.0, "Ho": 72900.0,
    "Er": 48000.0, "Tm": 24700.0, "Yb": 71.0, "Lu": 183.0, "Hf": 75.0, "Ta": 154.0, "W": 59.0,
    "Re": 67.6, "Os": 9.9, "Ir": 25.6, "Pt": 193.0, "Au": -28.0, "Hg": -33.4, "Tl": -50.9,
    "Pb": -23.0, "Bi": -280.1, "Th": 132.0, "U": 409.0,
}

# Standard Molar Entropy S° at 298.15 K (J/(mol·K), NIST-JANAF / CRC Handbook)
_STANDARD_MOLAR_ENTROPY: Dict[str, float] = {
    "H": 65.34, "He": 126.15, "Li": 29.12, "Be": 9.50, "B": 5.90, "C": 5.74, "N": 95.81,
    "O": 102.57, "F": 101.40, "Ne": 146.33, "Na": 51.30, "Mg": 32.67, "Al": 28.30, "Si": 18.81,
    "P": 41.09, "S": 32.05, "Cl": 111.54, "Ar": 154.84, "K": 64.68, "Ca": 41.59, "Sc": 34.64,
    "Ti": 30.72, "V": 28.91, "Cr": 23.77, "Mn": 32.01, "Fe": 27.28, "Co": 30.04, "Ni": 29.87,
    "Cu": 33.15, "Zn": 41.63, "Ga": 40.88, "Ge": 31.09, "As": 35.10, "Se": 42.44, "Br": 76.10,
    "Kr": 164.08, "Rb": 76.78, "Sr": 55.70, "Y": 44.43, "Zr": 38.99, "Nb": 36.40, "Mo": 28.66,
    "Tc": 33.47, "Ru": 28.53, "Rh": 31.51, "Pd": 37.57, "Ag": 42.55, "Cd": 51.80, "In": 57.82,
    "Sn": 51.18, "Sb": 45.69, "Te": 49.71, "I": 58.07, "Xe": 169.68, "Cs": 85.23, "Ba": 62.50,
    "La": 56.90, "Ce": 72.00, "Pr": 73.20, "Nd": 71.50, "Sm": 69.58, "Eu": 77.78, "Gd": 68.07,
    "Tb": 73.22, "Dy": 75.60, "Ho": 75.30, "Er": 73.18, "Tm": 74.01, "Yb": 59.87, "Lu": 50.96,
    "Hf": 43.56, "Ta": 41.51, "W": 32.64, "Re": 36.86, "Os": 32.60, "Ir": 35.48, "Pt": 41.63,
    "Au": 47.40, "Hg": 75.90, "Tl": 64.18, "Pb": 64.80, "Bi": 56.74, "Rn": 176.21, "Ra": 71.0,
    "Th": 51.80, "Pa": 51.90, "U": 50.20, "Np": 50.50, "Pu": 54.46,
}

# Fermi Energy E_F for metallic elements (eV, Ashcroft & Mermin / Kittel)
_FERMI_ENERGY: Dict[str, float] = {
    "Li": 4.74, "Be": 14.3, "Na": 3.24, "Mg": 7.08, "Al": 11.7, "K": 2.12, "Ca": 4.69,
    "Sc": 6.2, "Ti": 8.2, "V": 9.3, "Cr": 10.6, "Mn": 10.9, "Fe": 11.1, "Co": 7.38, "Ni": 7.34,
    "Cu": 7.00, "Zn": 9.47, "Ga": 10.4, "Rb": 1.85, "Sr": 3.93, "Y": 5.5, "Zr": 7.9, "Nb": 5.32,
    "Mo": 6.8, "Ru": 9.1, "Rh": 8.2, "Pd": 6.9, "Ag": 5.49, "Cd": 7.47, "In": 8.63, "Sn": 10.2,
    "Sb": 10.9, "Cs": 1.59, "Ba": 3.64, "Hf": 7.8, "Ta": 5.3, "W": 9.8, "Re": 10.3, "Os": 10.8,
    "Ir": 9.6, "Pt": 8.8, "Au": 5.53, "Hg": 7.13, "Tl": 8.15, "Pb": 9.47, "Bi": 9.90,
}

# Optical Refractive Index n (gases at STP 589 nm; transparent/semiconductor solids/liquids — CRC)
_REFRACTIVE_INDEX: Dict[str, float] = {
    "H": 1.000132, "He": 1.000035, "B": 3.2, "C": 2.417, "N": 1.000298, "O": 1.000271,
    "F": 1.000195, "Ne": 1.000067, "Si": 3.42, "P": 2.144, "S": 1.957, "Cl": 1.000773,
    "Ar": 1.000281, "Ge": 4.01, "Se": 2.61, "Br": 1.661, "Kr": 1.000427, "Te": 4.9,
    "I": 3.34, "Xe": 1.000702,
}


_SUBSHELL_CAP = {"s": 2, "p": 6, "d": 10, "f": 14, "g": 18}


def _compute_unpaired_electrons(econf: Optional[str]) -> Optional[int]:
    """Compute ground-state unpaired electrons (Hund's rule) from electron configuration."""
    if not econf:
        return None
    tail = re.sub(r"\[[A-Za-z]+\]\s*", "", econf).strip()
    unpaired = 0
    for token in tail.split():
        m = re.match(r"(\d+)([spdfg])(\d*)", token)
        if not m:
            continue
        sub = m.group(2)
        cnt = int(m.group(3)) if m.group(3) else 1
        cap = _SUBSHELL_CAP.get(sub, 0)
        if cap:
            unpaired += min(cnt, max(0, cap - cnt))
    return unpaired

_NOBLE_CORE_SHELLS: Dict[str, List[int]] = {
    "He": [2],
    "Ne": [2, 8],
    "Ar": [2, 8, 8],
    "Kr": [2, 8, 18, 8],
    "Xe": [2, 8, 18, 18, 8],
    "Rn": [2, 8, 18, 32, 18, 8],
}


def _compute_electron_shells(econf: Optional[str]) -> Optional[List[int]]:
    """Compute electrons per principal shell (n = 1..7) from ground-state configuration."""
    if not econf:
        return None
    shells: Dict[int, int] = {}
    core_m = re.match(r"\[([A-Za-z]+)\]", econf.strip())
    if core_m and core_m.group(1) in _NOBLE_CORE_SHELLS:
        for idx, cnt in enumerate(_NOBLE_CORE_SHELLS[core_m.group(1)], start=1):
            shells[idx] = cnt
    tail = re.sub(r"\[[A-Za-z]+\]\s*", "", econf).strip()
    for token in tail.split():
        m = re.match(r"(\d+)([spdfg])(\d*)", token)
        if not m:
            continue
        n = int(m.group(1))
        cnt = int(m.group(3)) if m.group(3) else 1
        shells[n] = shells.get(n, 0) + cnt
    if not shells:
        return None
    max_n = max(shells.keys())
    return [shells.get(i, 0) for i in range(1, max_n + 1)]


def _parse_valence_electrons(econf: Optional[str]) -> Optional[int]:
    """Compute valence electron count from mendeleev's ground-state configuration string."""
    if not econf:
        return None
    # Strip noble gas core like "[Ar] "
    tail = re.sub(r"\[[A-Za-z]+\]\s*", "", econf).strip()
    total = 0
    for token in tail.split():
        m = re.match(r"(\d+)([spdfg])(\d*)", token)
        if not m:
            continue
        sub = m.group(2)
        cnt = int(m.group(3)) if m.group(3) else 1
        # Exclude filled inner d10/f14 shells from main-group valence counts when p electrons are present
        if sub == "f" and cnt == 14:
            continue
        if sub == "d" and cnt == 10 and "p" in tail:
            continue
        total += cnt
    return total if total > 0 else None


def apply_mendeleev_tables(payload: Dict[str, Any], db_path: Optional[Path] = None) -> Dict[str, Any]:
    """Extract all Tier 1 datasets from mendeleev's SQLite elements.db."""
    if db_path is None:
        spec = importlib.util.find_spec("mendeleev")
        if spec and spec.origin:
            db_path = Path(spec.origin).resolve().parent / "elements.db"
    if db_path is None or not db_path.is_file():
        return payload

    by_z = {int(e["z"]): e for e in payload["elements"]}

    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        # 1. Extra columns from elements table (econf, group_id, economics, extra EN scales)
        for r in conn.execute(
            "SELECT atomic_number, group_id, electronic_configuration, price_per_kg, relative_supply_risk, "
            "recycling_rate, en_mullay, en_gunnarsson_lundqvist FROM elements"
        ).fetchall():
            e = by_z.get(int(r["atomic_number"]))
            if not e:
                continue
            if r["group_id"] is not None:
                e["group_id"] = int(r["group_id"])
            if r["electronic_configuration"]:
                e["electronic_configuration"] = str(r["electronic_configuration"])
                shells = _compute_electron_shells(e["electronic_configuration"])
                if shells:
                    e["electron_shells"] = shells
                ve = _parse_valence_electrons(e["electronic_configuration"])
                if ve is not None:
                    e["valence_electrons"] = ve
            for col in ("price_per_kg", "relative_supply_risk", "en_mullay", "en_gunnarsson_lundqvist"):
                if r[col] is not None:
                    e[col] = round(float(r[col]), 3)
            if r["recycling_rate"] is not None:
                m = re.search(r"(\d+(?:\.\d+)?)", str(r["recycling_rate"]))
                if m:
                    e["recycling_rate"] = float(m.group(1))

        # 2. Phase transitions (melting, boiling, critical, triple point T & P)
        pt_seen: Dict[int, Dict[str, Any]] = {}
        for r in conn.execute(
            "SELECT atomic_number, boiling_point, melting_point, critical_temperature, "
            "critical_pressure, triple_point_temperature, triple_point_pressure, allotrope "
            "FROM phasetransitions"
        ).fetchall():
            z = int(r["atomic_number"])
            if z not in pt_seen or r["allotrope"] is None:
                pt_seen[z] = dict(r)
        for z, r in pt_seen.items():
            e = by_z.get(z)
            if not e:
                continue
            for col in ("melting_point", "boiling_point", "critical_temperature", "triple_point_temperature"):
                if r[col] is not None:
                    e[col] = round(float(r[col]), 2)
            # Store pressures in bar (mendeleev stores kPa -> divide by 100)
            if r["critical_pressure"] is not None and float(r["critical_pressure"]) > 0:
                e["critical_pressure_bar"] = round(float(r["critical_pressure"]) / 100.0, 4)
            if r["triple_point_pressure"] is not None and float(r["triple_point_pressure"]) > 0:
                e["triple_point_pressure_bar"] = round(float(r["triple_point_pressure"]) / 100.0, 6)

        # 3. Ionization energies (1st through 6th: ion_charge 0..5)
        for r in conn.execute(
            "SELECT atomic_number, ion_charge, ionization_energy FROM ionizationenergies "
            "WHERE ion_charge BETWEEN 0 AND 5 AND ionization_energy IS NOT NULL"
        ).fetchall():
            e = by_z.get(int(r["atomic_number"]))
            if e:
                order = int(r["ion_charge"]) + 1
                e[f"ie_{order}"] = round(float(r["ionization_energy"]), 3)

        # 4. Oxidation states (common / 'main' category)
        ox_by_z: Dict[int, List[int]] = {}
        for r in conn.execute(
            "SELECT atomic_number, oxidation_state FROM oxidationstates WHERE category = 'main'"
        ).fetchall():
            ox_by_z.setdefault(int(r["atomic_number"]), []).append(int(r["oxidation_state"]))
        for z, states in ox_by_z.items():
            e = by_z.get(z)
            if e and states:
                uniq = sorted(set(states))
                e["ox_max"] = max(uniq)
                e["ox_min"] = min(uniq)
                e["ox_count"] = len(uniq)
                e["common_oxidation_states"] = ", ".join(f"{s:+d}" if s != 0 else "0" for s in uniq)

        # 5. Effective Nuclear Charge Z_eff (valence orbital from Clementi-Raimondi screening)
        sub_ord = {"s": 0, "p": 1, "d": 2, "f": 3}
        scr_by_z: Dict[int, Tuple[Tuple[int, int], float]] = {}
        for r in conn.execute("SELECT atomic_number, n, s, screening FROM screeningconstants").fetchall():
            z = int(r["atomic_number"])
            rank = (int(r["n"]), sub_ord.get(str(r["s"]), 0))
            if z not in scr_by_z or rank > scr_by_z[z][0]:
                scr_by_z[z] = (rank, float(r["screening"]))
        for z, (_, sigma) in scr_by_z.items():
            e = by_z.get(z)
            if e:
                e["z_eff"] = round(z - sigma, 2)

        # 6. Isotopes & NMR activity
        iso_by_z: Dict[int, List[Dict[str, Any]]] = {}
        for r in conn.execute(
            "SELECT atomic_number, mass_number, abundance, is_radioactive, spin FROM isotopes"
        ).fetchall():
            iso_by_z.setdefault(int(r["atomic_number"]), []).append(dict(r))
        for z, rows in iso_by_z.items():
            e = by_z.get(z)
            if not e:
                continue
            nat = [r for r in rows if r["abundance"] is not None and float(r["abundance"]) > 0]
            stable = sorted([r for r in nat if not r["is_radioactive"]], key=lambda r: int(r["mass_number"]))
            e["stable_isotopes_count"] = len(stable)
            if stable:
                e["stable_isotopes_list"] = ", ".join(str(int(r["mass_number"])) for r in stable)
                by_ab = sorted(stable, key=lambda r: float(r["abundance"]), reverse=True)
                e["stable_isotopes_abundances"] = ", ".join(
                    f"{int(r['mass_number'])} ({round(float(r['abundance']), 1) if float(r['abundance']) >= 0.1 else round(float(r['abundance']), 2)}%)"
                    for r in by_ab
                )
            else:
                e.pop("stable_isotopes_list", None)
                e.pop("stable_isotopes_abundances", None)
            if nat:
                dom = max(nat, key=lambda r: float(r["abundance"]))
                e["dominant_isotope"] = f"{dom['mass_number']}{e['symbol']} ({round(float(dom['abundance']), 1)}%)"
                e["dominant_isotope_abundance"] = round(float(dom["abundance"]), 2)
                spin_half = [r for r in nat if str(r.get("spin") or "").strip() == "1/2"]
                quad = [r for r in nat if str(r.get("spin") or "").strip() not in ("", "0", "None", "1/2")]
                if spin_half:
                    best_nmr = max(spin_half, key=lambda r: float(r["abundance"]))
                    e["nmr_active"] = "Spin-1/2"
                    e["nmr_isotope"] = f"{best_nmr['mass_number']}{e['symbol']} (I=1/2, {round(float(best_nmr['abundance']), 2)}%)"
                elif quad:
                    best_nmr = max(quad, key=lambda r: float(r["abundance"]))
                    e["nmr_active"] = "Quadrupolar"
                    e["nmr_isotope"] = f"{best_nmr['mass_number']}{e['symbol']} (I={best_nmr['spin']}, {round(float(best_nmr['abundance']), 2)}%)"
                else:
                    e["nmr_active"] = "None"
            else:
                e["nmr_active"] = "None"

        # 7. Full Shannon ionic & crystal radii table
        ir_rows = conn.execute(
            "SELECT atomic_number, charge, coordination, spin, ionic_radius, crystal_radius, most_reliable "
            "FROM ionicradii WHERE ionic_radius IS NOT NULL "
            "ORDER BY atomic_number, charge, coordination, spin"
        ).fetchall()
    finally:
        conn.close()

    by_z_ir: Dict[int, List[Dict[str, Any]]] = {}
    for r in ir_rows:
        by_z_ir.setdefault(int(r["atomic_number"]), []).append(dict(r))

    def rank_ir(r: Dict[str, Any]) -> Tuple[int, int, int, int, int]:
        coord = str(r.get("coordination") or "")
        is_vi = 0 if coord == "VI" else (1 if coord in ("IV", "VIII") else 2)
        reliable = 0 if r.get("most_reliable") else 1
        spin = 0 if (r.get("spin") or "") in ("", "HS") else 1
        charge = int(r.get("charge") or 0)
        return (is_vi, reliable, spin, abs(charge), 0 if charge < 0 else 1)

    ir_count = 0
    for e in payload["elements"]:
        z = int(e["z"])
        cand = by_z_ir.get(z)
        if not cand:
            continue
        # Compact tuple: [charge, coord, spin, ionic_pm, crystal_pm, most_reliable]
        e["ionic_radii"] = [
            [
                int(r["charge"]),
                str(r["coordination"] or ""),
                str(r["spin"] or ""),
                round(float(r["ionic_radius"]), 1),
                round(float(r["crystal_radius"]), 1) if r["crystal_radius"] is not None else None,
                1 if r["most_reliable"] else 0,
            ]
            for r in cand
        ]
        pool = cand
        if z in _ANION_ZS:
            anions = [r for r in cand if int(r.get("charge") or 0) < 0]
            if anions:
                pool = anions
        best = min(pool, key=rank_ir)
        e["ionic_radius"] = round(float(best["ionic_radius"]), 1)
        chg = int(best["charge"])
        coord = str(best.get("coordination") or "")
        spin = f" {best['spin']}" if best.get("spin") else ""
        e["ionic_radius_state"] = f"{chg:+d} ({coord}{spin})"
        ir_count += 1

    # Register Tier 1 standalone & Shannon properties
    extra_keys = {
        "ionic_radius", "valence_electrons", "z_eff", "stable_isotopes_count",
        "nmr_active", "price_per_kg", "relative_supply_risk", "recycling_rate",
    }
    props = [p for p in payload["properties"] if p["key"] not in extra_keys]
    props.extend([
        {
            "key": "ionic_radius",
            "short": "Ionic / Crystal Radius",
            "unit": "pm",
            "group": "Radii",
            "label": "[Radii] Ionic / Crystal Radius (pm)",
            "type": "numeric",
            "signed": False,
            "decimals": 1,
            "default_cmap": "viridis",
            "count": ir_count,
            "param_kind": "ionic",
            "params": [
                {
                    "id": "kind",
                    "label": "Type",
                    "default": "ionic",
                    "options": [
                        {"value": "ionic", "label": "Ionic"},
                        {"value": "crystal", "label": "Crystal"},
                    ],
                },
                {
                    "id": "coord",
                    "label": "Coord",
                    "default": "auto",
                    "options": [
                        {"value": "auto", "label": "Auto (VI)"},
                        {"value": "II", "label": "II"},
                        {"value": "III", "label": "III"},
                        {"value": "IV", "label": "IV"},
                        {"value": "IVSQ", "label": "IV (Sq)"},
                        {"value": "V", "label": "V"},
                        {"value": "VI", "label": "VI"},
                        {"value": "VII", "label": "VII"},
                        {"value": "VIII", "label": "VIII"},
                        {"value": "IX", "label": "IX"},
                        {"value": "X", "label": "X"},
                        {"value": "XII", "label": "XII"},
                    ],
                },
                {
                    "id": "charge",
                    "label": "Charge",
                    "default": "common",
                    "options": [
                        {"value": "common", "label": "Common"},
                        {"value": "-3", "label": "-3"},
                        {"value": "-2", "label": "-2"},
                        {"value": "-1", "label": "-1"},
                        {"value": "+1", "label": "+1"},
                        {"value": "+2", "label": "+2"},
                        {"value": "+3", "label": "+3"},
                        {"value": "+4", "label": "+4"},
                        {"value": "+5", "label": "+5"},
                        {"value": "+6", "label": "+6"},
                        {"value": "+7", "label": "+7"},
                    ],
                },
                {
                    "id": "spin",
                    "label": "Spin",
                    "default": "HS",
                    "options": [
                        {"value": "HS", "label": "HS"},
                        {"value": "LS", "label": "LS"},
                    ],
                },
            ],
        },
        {
            "key": "valence_electrons",
            "short": "Valence Electrons",
            "unit": "",
            "group": "Electronic",
            "label": "[Electronic] Valence Electrons",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in payload["elements"] if e.get("valence_electrons") is not None),
        },
        {
            "key": "z_eff",
            "short": "Effective Nuclear Charge",
            "unit": "",
            "group": "Electronic",
            "label": "[Electronic] Effective Nuclear Charge (Zeff)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "viridis",
            "count": sum(1 for e in payload["elements"] if e.get("z_eff") is not None),
        },
        {
            "key": "stable_isotopes_count",
            "short": "Stable Isotopes",
            "unit": "",
            "group": "Nuclear & Spectroscopy",
            "label": "[Nuclear & Spectroscopy] Stable Isotopes",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in payload["elements"] if e.get("stable_isotopes_count") is not None),
        },
        {
            "key": "nmr_active",
            "short": "NMR Activity",
            "unit": "",
            "group": "Nuclear & Spectroscopy",
            "label": "[Nuclear & Spectroscopy] NMR Activity",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in payload["elements"] if e.get("nmr_active")),
        },
        {
            "key": "price_per_kg",
            "short": "Price",
            "unit": "USD/kg",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Price (USD/kg)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "inferno",
            "count": sum(1 for e in payload["elements"] if e.get("price_per_kg") is not None),
        },
        {
            "key": "relative_supply_risk",
            "short": "Supply Risk Index (BGS)",
            "unit": "",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Supply Risk Index (BGS)",
            "type": "numeric",
            "signed": False,
            "decimals": 1,
            "default_cmap": "plasma",
            "count": sum(1 for e in payload["elements"] if e.get("relative_supply_risk") is not None),
        },
        {
            "key": "recycling_rate",
            "short": "Recycling Rate",
            "unit": "%",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Recycling Rate (%)",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "YlGnBu",
            "count": sum(1 for e in payload["elements"] if e.get("recycling_rate") is not None),
        },
    ])
    payload["properties"] = props
    return payload


def apply_tier2_datasets(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Attach curated Tier 2 CRC / NIST / IUPAC / ICSD datasets."""
    elements: List[Dict[str, Any]] = payload["elements"]
    drop_keys = {
        "period", "group", "group_id", "block",
        "space_group", "crystal_system", "magnetic_ordering", "standard_phase",
        "phase_at_temp", "pourbaix_diagram", "alloy_compatibility", "radioactivity",
        "is_radioactive", "is_monoisotopic", "std_reduction_potential", "mohs_hardness",
        "vickers_hardness", "brinell_hardness", "molar_volume",
        "unpaired_electrons", "electronic_configuration", "electrical_resistivity",
        "magnetic_transition_temp", "abundance_human", "abundance_universe",
        "toxicity_class", "exposure_limit_mg_m3", "biological_role",
        "dominant_isotope_abundance", "longest_half_life_s",
        "magnetic_susceptibility", "standard_molar_entropy",
        "fermi_energy", "refractive_index",
        "poissons_ratio", "speed_of_sound", "superconducting_tc",
        "neutron_cross_section", "abundance_crust", "abundance_sea",
    }
    properties: List[Dict[str, Any]] = [p for p in payload["properties"] if p["key"] not in drop_keys]

    sg_count = cs_count = mag_count = 0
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

        rp = _REDUCTION_POTENTIALS.get(sym)
        if rp:
            e["std_reduction_potential"] = rp[0]
            e["redox_couple"] = rp[1]

        mech = _MECHANICAL_EXT.get(sym)
        if mech:
            if mech[0] is not None:
                e["mohs_hardness"] = mech[0]
            if mech[1] is not None:
                e["shear_modulus"] = mech[1]
            if mech[2] is not None:
                e["poissons_ratio"] = mech[2]
            if mech[3] is not None:
                e["speed_of_sound"] = mech[3]

        if sym in _MOHS_EXTRA and e.get("mohs_hardness") is None:
            e["mohs_hardness"] = _MOHS_EXTRA[sym]
        if sym in _VICKERS_HARDNESS:
            e["vickers_hardness"] = _VICKERS_HARDNESS[sym]
        if sym in _BRINELL_HARDNESS:
            e["brinell_hardness"] = _BRINELL_HARDNESS[sym]
        if sym in _THERMAL_COND_FILL and e.get("thermal_conductivity") is None:
            e["thermal_conductivity"] = _THERMAL_COND_FILL[sym]
        if sym in _ELEC_COND_FILL and e.get("electrical_conductivity") is None:
            e["electrical_conductivity"] = _ELEC_COND_FILL[sym]
        if sym in _WORK_FUNC_FILL and e.get("work_function") is None:
            e["work_function"] = _WORK_FUNC_FILL[sym]
        if e.get("electrical_conductivity") is not None and float(e["electrical_conductivity"]) > 0:
            e["electrical_resistivity"] = round(1000.0 / float(e["electrical_conductivity"]), 2)
        if sym in _MAGNETIC_TRANSITION_TEMP:
            e["magnetic_transition_temp"] = _MAGNETIC_TRANSITION_TEMP[sym]
        if sym in _ABUNDANCE_HUMAN:
            e["abundance_human"] = _ABUNDANCE_HUMAN[sym]
        if sym in _ABUNDANCE_UNIVERSE:
            e["abundance_universe"] = _ABUNDANCE_UNIVERSE[sym]

        unp = _compute_unpaired_electrons(e.get("electronic_configuration"))
        if unp is not None:
            e["unpaired_electrons"] = unp

        aw = e.get("atomic_weight")
        dens = e.get("density")
        if aw is not None and dens is not None and float(dens) > 0.05:
            e["molar_volume"] = round(float(aw) / float(dens), 2)

        if sym in _OX_MOST_COMMON:
            e["ox_most_common"] = _OX_MOST_COMMON[sym]

        if e.get("is_monoisotopic") in (1, True, "1", "Monoisotopic"):
            e["is_monoisotopic"] = "Monoisotopic"
        else:
            e.pop("is_monoisotopic", None)

        if sym in _EXPOSURE_LIMIT_MG_M3:
            e["exposure_limit_mg_m3"] = _EXPOSURE_LIMIT_MG_M3[sym]

        if z in _RADIOACTIVE_ZS:
            e["toxicity_class"] = "Radiotoxic"
        elif sym in _TOX_SEVERE:
            e["toxicity_class"] = "Severe"
        elif sym in _TOX_HIGH:
            e["toxicity_class"] = "High"
        elif sym in _TOX_MODERATE:
            e["toxicity_class"] = "Moderate"
        else:
            e["toxicity_class"] = "Low"

        if sym in _BIO_BULK_ESSENTIAL:
            e["biological_role"] = "Bulk Essential"
        elif sym in _BIO_TRACE_ESSENTIAL:
            e["biological_role"] = "Trace Essential"
        elif sym in _BIO_BENEFICIAL:
            e["biological_role"] = "Beneficial"
        elif sym in _BIO_TOXIC or z in _RADIOACTIVE_ZS:
            e["biological_role"] = "Toxic"
        else:
            e["biological_role"] = "Non-Essential"

        shells = e.get("electron_shells")
        if isinstance(shells, list) and shells:
            e["electron_shells_str"] = ", ".join(str(x) for x in shells)

        di = e.get("dominant_isotope")
        if di:
            m_ab = re.search(r"\(([0-9.]+)%\)", str(di))
            if m_ab:
                e["dominant_isotope_abundance"] = float(m_ab.group(1))

        if sym in _LONGEST_HALF_LIFE_S:
            e["longest_half_life_s"] = _LONGEST_HALF_LIFE_S[sym]
        if sym in _MAGNETIC_SUSCEPTIBILITY:
            e["magnetic_susceptibility"] = _MAGNETIC_SUSCEPTIBILITY[sym]
        if sym in _STANDARD_MOLAR_ENTROPY:
            e["standard_molar_entropy"] = _STANDARD_MOLAR_ENTROPY[sym]
        if sym in _FERMI_ENERGY:
            e["fermi_energy"] = _FERMI_ENERGY[sym]
        if sym in _REFRACTIVE_INDEX:
            e["refractive_index"] = _REFRACTIVE_INDEX[sym]

        if sym in _POURBAIX_SYMS:
            e["pourbaix_diagram"] = "Available"
        if e.get("en_miedema") is not None and e.get("melting_point") is not None:
            e["alloy_compatibility"] = "Miedema"
        elif e.get("metallic_radius") is not None and e.get("melting_point") is not None:
            e["alloy_compatibility"] = "Hume-Rothery"
        if sym in _SUPERCONDUCTING_TC:
            e["superconducting_tc"] = _SUPERCONDUCTING_TC[sym]
        if sym in _NEUTRON_XS:
            e["neutron_cross_section"] = _NEUTRON_XS[sym]
        xr = _XRAY_LINES.get(sym)
        if xr:
            if xr[0] is not None:
                e["xray_ka1"] = xr[0]
            if xr[1] is not None:
                e["xray_la1"] = xr[1]

    properties.extend([
        {
            "key": "electronic_configuration",
            "short": "Electron Configuration",
            "unit": "",
            "group": "Electronic",
            "label": "[Electronic] Electron Configuration (Ground State)",
            "type": "econf",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("electronic_configuration")),
            "param_kind": "variant",
            "params": [
                {
                    "id": "view",
                    "label": "View",
                    "default": "electronic_configuration",
                    "options": [
                        {"value": "electronic_configuration", "label": "Subshells"},
                        {"value": "electron_shells_str", "label": "Shells per n"},
                    ],
                }
            ],
        },
        {
            "key": "unpaired_electrons",
            "short": "Unpaired Electrons",
            "unit": "",
            "group": "Electronic",
            "label": "[Electronic] Unpaired Electrons (Ground State)",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("unpaired_electrons") is not None),
        },
        {
            "key": "molar_volume",
            "short": "Molar Volume",
            "unit": "cm³/mol",
            "group": "Solid-State",
            "label": "[Solid-State] Molar Volume (cm³/mol)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("molar_volume") is not None),
        },
        {
            "key": "vickers_hardness",
            "short": "Vickers Hardness",
            "unit": "MPa",
            "group": "Solid-State",
            "label": "[Solid-State] Vickers Hardness (MPa)",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("vickers_hardness") is not None),
        },
        {
            "key": "brinell_hardness",
            "short": "Brinell Hardness",
            "unit": "MPa",
            "group": "Solid-State",
            "label": "[Solid-State] Brinell Hardness (MPa)",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("brinell_hardness") is not None),
        },
        {
            "key": "electrical_resistivity",
            "short": "Electrical Resistivity",
            "unit": "nΩ·m",
            "group": "Solid-State",
            "label": "[Solid-State] Electrical Resistivity (nΩ·m)",
            "type": "numeric",
            "signed": False,
            "decimals": 1,
            "default_cmap": "inferno",
            "count": sum(1 for e in elements if e.get("electrical_resistivity") is not None),
        },
        {
            "key": "magnetic_transition_temp",
            "short": "Curie / Néel Temp",
            "unit": "K",
            "group": "Structural",
            "label": "[Structural] Magnetic Transition Temp (TC / TN) (K)",
            "type": "numeric",
            "signed": False,
            "decimals": 1,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("magnetic_transition_temp") is not None),
        },
        {
            "key": "abundance_human",
            "short": "Human Body Abundance",
            "unit": "mg/kg",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Human Body Abundance (mg/kg)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "YlGnBu",
            "count": sum(1 for e in elements if e.get("abundance_human") is not None),
        },
        {
            "key": "abundance_universe",
            "short": "Universe Abundance",
            "unit": "mg/kg",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Universe Abundance (mg/kg)",
            "type": "numeric",
            "signed": False,
            "decimals": 3,
            "default_cmap": "inferno",
            "count": sum(1 for e in elements if e.get("abundance_universe") is not None),
        },
        {
            "key": "longest_half_life_s",
            "short": "Longest Half-Life",
            "unit": "s",
            "group": "Nuclear & Spectroscopy",
            "label": "[Nuclear & Spectroscopy] Longest-Lived Radioisotope Half-Life",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("longest_half_life_s") is not None),
        },
        {
            "key": "magnetic_susceptibility",
            "short": "Magnetic Susceptibility",
            "unit": "10⁻⁶ cm³/mol",
            "group": "Structural",
            "label": "[Structural] Molar Magnetic Susceptibility (10⁻⁶ cm³/mol)",
            "type": "numeric",
            "signed": True,
            "decimals": 1,
            "default_cmap": "bwr",
            "count": sum(1 for e in elements if e.get("magnetic_susceptibility") is not None),
        },
        {
            "key": "standard_molar_entropy",
            "short": "Standard Molar Entropy",
            "unit": "J/(mol·K)",
            "group": "Solid-State",
            "label": "[Solid-State] Standard Molar Entropy S° (298 K, J/(mol·K))",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("standard_molar_entropy") is not None),
        },
        {
            "key": "fermi_energy",
            "short": "Fermi Energy",
            "unit": "eV",
            "group": "Solid-State",
            "label": "[Solid-State] Fermi Energy EF (eV)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("fermi_energy") is not None),
        },
        {
            "key": "refractive_index",
            "short": "Refractive Index",
            "unit": "",
            "group": "Solid-State",
            "label": "[Solid-State] Optical Refractive Index (n)",
            "type": "numeric",
            "signed": False,
            "decimals": 3,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("refractive_index") is not None),
        },
        {
            "key": "toxicity_class",
            "short": "Toxicity / Hazard Class",
            "unit": "",
            "group": "Health & Safety",
            "label": "[Health & Safety] Toxicity / Hazard Class",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("toxicity_class")),
        },
        {
            "key": "exposure_limit_mg_m3",
            "short": "Exposure Limit",
            "unit": "mg/m³",
            "group": "Health & Safety",
            "label": "[Health & Safety] Occupational Exposure Limit (NIOSH/OSHA TWA, mg/m³)",
            "type": "numeric",
            "signed": False,
            "decimals": 3,
            "default_cmap": "inferno",
            "count": sum(1 for e in elements if e.get("exposure_limit_mg_m3") is not None),
        },
        {
            "key": "biological_role",
            "short": "Biological Role",
            "unit": "",
            "group": "Health & Safety",
            "label": "[Health & Safety] Biological Role (Human)",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("biological_role")),
        },
        {
            "key": "is_monoisotopic",
            "short": "Monoisotopic",
            "unit": "",
            "group": "Nuclear & Spectroscopy",
            "label": "[Nuclear & Spectroscopy] Monoisotopic Elements",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("is_monoisotopic")),
        },
        {
            "key": "alloy_compatibility",
            "short": "Alloy Compatibility",
            "unit": "",
            "group": "Alloying",
            "label": "[Alloying] Alloy Compatibility (Hume-Rothery / Binary Phase)",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("alloy_compatibility")),
        },
        {
            "key": "pourbaix_diagram",
            "short": "Pourbaix Diagram",
            "unit": "",
            "group": "Electronic",
            "label": "[Electronic] Pourbaix Diagram (E–pH, 298 K)",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("pourbaix_diagram")),
        },
        {
            "key": "std_reduction_potential",
            "short": "Std Reduction Potential (E°)",
            "unit": "V",
            "group": "Electronic",
            "label": "[Electronic] Std Reduction Potential (E°) (V)",
            "type": "numeric",
            "signed": True,
            "decimals": 2,
            "default_cmap": "bwr",
            "count": sum(1 for e in elements if e.get("std_reduction_potential") is not None),
        },
        {
            "key": "mohs_hardness",
            "short": "Mohs Hardness",
            "unit": "",
            "group": "Solid-State",
            "label": "[Solid-State] Mohs Hardness",
            "type": "numeric",
            "signed": False,
            "decimals": 1,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("mohs_hardness") is not None),
        },
        {
            "key": "poissons_ratio",
            "short": "Poisson's Ratio",
            "unit": "",
            "group": "Solid-State",
            "label": "[Solid-State] Poisson's Ratio",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("poissons_ratio") is not None),
        },
        {
            "key": "speed_of_sound",
            "short": "Speed of Sound",
            "unit": "m/s",
            "group": "Solid-State",
            "label": "[Solid-State] Speed of Sound (m/s)",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("speed_of_sound") is not None),
        },
        {
            "key": "superconducting_tc",
            "short": "Superconducting Tc",
            "unit": "K",
            "group": "Solid-State",
            "label": "[Solid-State] Superconducting Tc (K)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("superconducting_tc") is not None),
        },
        {
            "key": "neutron_cross_section",
            "short": "Thermal Neutron Cross-Section",
            "unit": "b",
            "group": "Nuclear & Spectroscopy",
            "label": "[Nuclear & Spectroscopy] Thermal Neutron Cross-Section (b)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "inferno",
            "count": sum(1 for e in elements if e.get("neutron_cross_section") is not None),
        },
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
            "key": "phase_at_temp",
            "short": "Phase at Temperature",
            "unit": "",
            "group": "Solid-State",
            "label": "[Solid-State] Phase at Temperature (T)",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("melting_point") is not None or e.get("boiling_point") is not None),
            "param_kind": "temperature",
            "params": [
                {
                    "id": "temp_k",
                    "label": "T (K)",
                    "default": "298",
                    "min": 0,
                    "max": 6000,
                    "options": [],
                }
            ],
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
            "count": sum(1 for e in elements if e.get("standard_phase")),
        },
        {
            "key": "radioactivity",
            "short": "Radioactivity",
            "unit": "",
            "group": "Nuclear & Spectroscopy",
            "label": "[Nuclear & Spectroscopy] Radioactivity",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": len(elements),
        },
        {
            "key": "abundance_crust",
            "short": "Crustal Abundance",
            "unit": "mg/kg",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Crustal Abundance (mg/kg)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "YlGnBu",
            "count": sum(1 for e in elements if e.get("abundance_crust") is not None),
        },
        {
            "key": "abundance_sea",
            "short": "Oceanic Abundance",
            "unit": "mg/L",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Oceanic Abundance (mg/L)",
            "type": "numeric",
            "signed": False,
            "decimals": 3,
            "default_cmap": "YlGnBu",
            "count": sum(1 for e in elements if e.get("abundance_sea") is not None),
        },
    ])
    payload["properties"] = properties
    return payload


def apply_property_consolidations(payload: Dict[str, Any]) -> Dict[str, Any]:
    elements = payload["elements"]
    existing_by_key = {p["key"]: p for p in payload["properties"]}

    consumed_keys = set()
    consolidated_props: List[Dict[str, Any]] = []

    for key, short, unit, group, param_id, param_label, variants in _VARIANT_CONSOLIDATIONS:
        available_opts = []
        max_count = 0
        for vkey, vlabel in variants:
            cnt = sum(1 for e in elements if e.get(vkey) is not None and e.get(vkey) != "")
            if cnt >= 10:
                opt_entry: Dict[str, Any] = {"value": vkey, "label": vlabel}
                if vkey in _VARIANT_UNITS:
                    opt_entry["unit"] = _VARIANT_UNITS[vkey]
                available_opts.append(opt_entry)
                consumed_keys.add(vkey)
                max_count = max(max_count, cnt)
        if not available_opts:
            continue
        default_vkey = available_opts[0]["value"]
        default_meta = existing_by_key.get(default_vkey, {})
        unit_suffix = f" ({unit})" if unit else ""
        # Check signedness on default variant (or fallback numeric variant for mixed-type like oxidation_state_metric)
        num_vkey = next(
            (o["value"] for o in available_opts if any(isinstance(e.get(o["value"]), (int, float)) for e in elements)),
            default_vkey,
        )
        vals = [float(e[num_vkey]) for e in elements if isinstance(e.get(num_vkey), (int, float))]
        signed = any(v < 0 for v in vals) and any(v > 0 for v in vals)
        consolidated_props.append({
            "key": key,
            "short": short,
            "unit": unit,
            "group": group,
            "label": f"[{group}] {short}{unit_suffix}",
            "type": "numeric",
            "signed": signed,
            "decimals": int(default_meta.get("decimals", 2)),
            "default_cmap": "bwr" if signed else str(default_meta.get("default_cmap", "plasma" if group == "Solid-State" else "viridis")),
            "count": max_count,
            "param_kind": "variant",
            "params": [
                {
                    "id": param_id,
                    "label": param_label,
                    "default": default_vkey,
                    "options": available_opts,
                }
            ],
        })

    consolidated_keys = {p["key"] for p in consolidated_props}
    kept = [
        p for p in payload["properties"]
        if p["key"] not in consumed_keys and p["key"] not in consolidated_keys
    ]
    kept.extend(consolidated_props)

    for p in kept:
        if p.get("group") == "Alloying / Miedema":
            p["group"] = "Alloying"
            p["label"] = p["label"].replace("[Alloying / Miedema]", "[Alloying]")
        if p["key"] == "pettifor_number":
            p["group"] = "Alloying"
            p["label"] = "[Alloying] Pettifor Number"
        if p["key"] == "substitutability":
            p["group"] = "Abundance & Economics"
            p["label"] = "[Abundance & Economics] Substitutability"
        if p["key"] == "nmr_active":
            p["param_kind"] = "variant"
            p["params"] = [
                {
                    "id": "view",
                    "label": "View",
                    "default": "nmr_active",
                    "options": [
                        {"value": "nmr_active", "label": "Activity Class"},
                        {"value": "nmr_isotope", "label": "Active Isotope"},
                    ],
                }
            ]
        if p["key"] == "discovery_year":
            p["decimals"] = 0
        if p["key"] == "density":
            p["short"] = "Density"
        if p["key"] == "lattice_constant":
            p["short"] = "Lattice Constant"
        if p["key"] == "z_eff":
            p["short"] = "Effective Nuclear Charge"

    # Remove standard_phase (redundant with phase_at_temp which defaults to 298 K)
    kept = [p for p in kept if p["key"] != "standard_phase"]

    group_order = {
        "Radii": 0,
        "Electronic": 1,
        "Solid-State": 2,
        "Nuclear & Spectroscopy": 3,
        "Structural": 4,
        "Alloying": 5,
        "Health & Safety": 6,
        "Abundance & Economics": 7,
        "Atomic": 8,
        "Other": 9,
    }
    kept.sort(key=lambda p: (group_order.get(p["group"], 9), p["short"].lower()))
    for p in kept:
        p["default_log"] = p["key"] in _LOG_DEFAULT_KEYS
    payload["properties"] = kept
    payload["schema_version"] = 5
    return payload


# ---------------------------------------------------------------------------
# Static UI Metadata (Colormaps, Citations, Source Map) & Grid Coordinates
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

DATA_REFERENCES: List[Dict[str, str]] = [
    {
        "id": "mendeleev",
        "category": "Core Elemental & Atomic Data",
        "title": "mendeleev — Python Resource for Properties of Chemical Elements",
        "citation": "Mentel, Ł. (2014–2025). mendeleev: A Python resource for properties of chemical elements, ions and isotopes (MIT License).",
        "coverage": "Aggregated elemental constants, phase transitions, isotopes, ionization energies, and Miedema/electronegativity tables.",
        "url": "https://github.com/lmmentel/mendeleev",
    },
    {
        "id": "iupac",
        "category": "Core Elemental & Atomic Data",
        "title": "IUPAC Standard Atomic Weights & CIAAW",
        "citation": "Prohaska, T. et al. (2022). Standard atomic weights of the elements 2021 (IUPAC Technical Report). Pure Appl. Chem., 94(5), 573–600.",
        "coverage": "Standard atomic weights, symbols, periods, blocks, and natural isotopic abundances.",
        "url": "https://doi.org/10.1515/pac-2019-0603",
    },
    {
        "id": "shannon",
        "category": "Atomic, Covalent & Ionic Radii",
        "title": "Shannon Effective Ionic & Crystal Radii",
        "citation": "Shannon, R. D. (1976). Revised effective ionic radii and systematic studies of interatomic distances in halides and chalcogenides. Acta Cryst. A, 32(5), 751–767.",
        "coverage": "Effective ionic and crystal radii across oxidation states, coordination environments, and spin states.",
        "url": "https://doi.org/10.1107/S0567739476001551",
    },
    {
        "id": "pyykko",
        "category": "Atomic, Covalent & Ionic Radii",
        "title": "Pyykkö Additive Covalent Radii",
        "citation": "Pyykkö, P. & Atsumi, M. (2009). Molecular Single-Bond / Double-Bond / Triple-Bond Covalent Radii for Elements 1–118. Chem. Eur. J., 15, 186–197 & 12770–12779.",
        "coverage": "Single, double, and triple covalent radii (pm).",
        "url": "https://doi.org/10.1002/chem.200800987",
    },
    {
        "id": "cordero",
        "category": "Atomic, Covalent & Ionic Radii",
        "title": "Cordero Crystallographic Covalent Radii",
        "citation": "Cordero, B. et al. (2008). Covalent radii revisited. Dalton Trans., (21), 2832–2838.",
        "coverage": "Crystallographically derived covalent radii (pm).",
        "url": "https://doi.org/10.1039/B801115J",
    },
    {
        "id": "slater_bragg",
        "category": "Atomic, Covalent & Ionic Radii",
        "title": "Slater Empirical Atomic & Bragg Radii",
        "citation": "Slater, J. C. (1964). Atomic Radii in Crystals. J. Chem. Phys., 41(10), 3199–3204; Bragg, W. L. (1920). Phil. Mag., 40(236), 169–189.",
        "coverage": "Empirical atomic radii and Bragg covalent radii (pm).",
        "url": "https://doi.org/10.1063/1.1725697",
    },
    {
        "id": "rahm",
        "category": "Atomic, Covalent & Ionic Radii",
        "title": "Rahm Non-Bonded Atomic Radii",
        "citation": "Rahm, M., Hoffmann, R., & Ashcroft, N. W. (2016). Atomic and Ionic Radii of Elements 1–96. Chem. Eur. J., 22(41), 14625–14632.",
        "coverage": "Quantum-mechanical non-bonded atomic radii (0.001 e/bohr³ isosurface).",
        "url": "https://doi.org/10.1002/chem.201602949",
    },
    {
        "id": "vdw",
        "category": "Atomic, Covalent & Ionic Radii",
        "title": "van der Waals Radii (Alvarez, Bondi, Mantina, Batsanov, UFF/MM3)",
        "citation": "Alvarez, S. (2013). Dalton Trans., 42, 8617–8636; Bondi, A. (1964). J. Phys. Chem., 68(3), 441–451; Mantina, M. et al. (2009). J. Phys. Chem. A, 113, 5806–5812.",
        "coverage": "Standard, Alvarez, Bondi, Batsanov, MM3, UFF, Dreiding, and Truhlar van der Waals radii (pm).",
        "url": "https://doi.org/10.1039/C3DT50599E",
    },
    {
        "id": "pauling_allen",
        "category": "Electronic & Spectroscopic",
        "title": "Electronegativity Scales (Pauling, Allen, Ghosh, Mullay, Robles-Bartolotti)",
        "citation": "Pauling, L. (1960). The Nature of the Chemical Bond (3rd ed.); Allen, L. C. (1989). J. Am. Chem. Soc., 111(25), 9003–9014; Ghosh, D. C. (2005). J. Theor. Comput. Chem., 4, 21.",
        "coverage": "Thermochemical (Pauling), spectroscopic (Allen), and quantum-mechanical electronegativity scales.",
        "url": "https://doi.org/10.1021/ja00207a003",
    },
    {
        "id": "nist_asd",
        "category": "Electronic & Spectroscopic",
        "title": "NIST Atomic Spectra Database (ASD)",
        "citation": "Kramida, A., Ralchenko, Yu., Reader, J., & NIST ASD Team. NIST Atomic Spectra Database (ver. 5.11). National Institute of Standards and Technology, Gaithersburg, MD.",
        "coverage": "1st–6th ionization energies, ground-state electron configurations, and electron affinities.",
        "url": "https://physics.nist.gov/asd",
    },
    {
        "id": "clementi",
        "category": "Electronic & Spectroscopic",
        "title": "Clementi & Raimondi Atomic Screening Constants",
        "citation": "Clementi, E. & Raimondi, D. L. (1963). Atomic Screening Constants from SCF Functions. J. Chem. Phys., 38(11), 2686–2689.",
        "coverage": "Valence effective nuclear charge (Zeff) derived from SCF screening constants.",
        "url": "https://doi.org/10.1063/1.1733573",
    },
    {
        "id": "kittel",
        "category": "Solid-State & Mechanical",
        "title": "Introduction to Solid State Physics (Kittel)",
        "citation": "Kittel, C. (2005). Introduction to Solid State Physics (8th ed.). John Wiley & Sons, Hoboken, NJ.",
        "coverage": "Cohesive energies, bulk moduli, Debye temperatures, superconducting Tc, crystal lattice constants, and metallic radii.",
        "url": "https://www.wiley.com/en-us/Introduction+to+Solid+State+Physics%2C+8th+Edition-p-9780471415268",
    },
    {
        "id": "crc",
        "category": "Solid-State & Mechanical",
        "title": "CRC Handbook of Chemistry and Physics",
        "citation": "Rumble, J. R. (Ed.). CRC Handbook of Chemistry and Physics (104th ed.). CRC Press / Taylor & Francis; Bratsch, S. G. (1989). J. Phys. Chem. Ref. Data, 18, 1–21.",
        "coverage": "Standard reduction potentials (E°), Young's/shear moduli, Poisson's ratio, Mohs hardness, speed of sound, work functions, electrical/thermal conductivity, phase transitions, density, and magnetic ordering.",
        "url": "https://hbcp.chemnetbase.com/",
    },
    {
        "id": "icsd_mp",
        "category": "Structural & Crystallography",
        "title": "International Tables for Crystallography & ICSD / Materials Project",
        "citation": "Aroyo, M. I. (Ed.) (2016). International Tables for Crystallography, Vol. A: Space-Group Symmetry (6th ed.). Wiley / IUCr; Jain, A. et al. (2013). APL Materials, 1(1), 011002.",
        "coverage": "Ambient-pressure Hermann–Mauguin space group symbols, ITA space group numbers (1–230), and crystal systems.",
        "url": "https://doi.org/10.1063/1.4812323",
    },
    {
        "id": "nist_xray_neutron",
        "category": "Nuclear, X-ray & Spectroscopy",
        "title": "NIST X-ray Transition Energies & Neutron Scattering Lengths",
        "citation": "Deslattes, R. D. et al. (2003). X-ray transition energies: new approach to a comprehensive evaluation. Rev. Mod. Phys., 75, 35–99; Sears, V. F. (1992). Neutron News, 3(3), 26–37.",
        "coverage": "Kα1 and Lα1 characteristic X-ray emission energies (keV) and thermal neutron absorption cross-sections (barns).",
        "url": "https://physics.nist.gov/PhysRefData/XrayTrans/Html/search.html",
    },
    {
        "id": "nubase",
        "category": "Nuclear, X-ray & Spectroscopy",
        "title": "NUBASE / IAEA Nuclear Data & NMR Tables",
        "citation": "Kondev, F. G. et al. (2021). The NUBASE2020 evaluation of nuclear physics properties. Chinese Physics C, 45(3), 030001.",
        "coverage": "Stable isotope counts, dominant isotopic abundances, nuclear spins, NMR activity, and radioactivity.",
        "url": "https://doi.org/10.1088/1674-1137/abddae",
    },
    {
        "id": "pourbaix",
        "category": "Solid-State & Electrochemistry",
        "title": "Atlas of Electrochemical Equilibria in Aqueous Solutions (Pourbaix)",
        "citation": "Pourbaix, M. (1974). Atlas of Electrochemical Equilibria in Aqueous Solutions (2nd ed.). NACE International, Houston, TX.",
        "coverage": "Elemental E–pH (Pourbaix) immunity, corrosion, and passivation stability domains at 298 K.",
        "url": "https://www.ampp.org/",
    },
    {
        "id": "hume_rothery",
        "category": "Alloying & Miedema Model",
        "title": "Hume–Rothery Solid-Solution Rules & Regular-Solution Thermodynamics",
        "citation": "Hume-Rothery, W., Mabbott, G. W., & Channel Evans, K. M. (1934). Phil. Trans. R. Soc. A, 233, 1–97; Porter, D. A. & Easterling, K. E. Phase Transformations in Metals and Alloys.",
        "coverage": "Hume–Rothery size/electronegativity/crystal/valence alloy rules and regular-solution binary phase & convex-hull models.",
        "url": "https://doi.org/10.1098/rsta.1934.0014",
    },
    {
        "id": "miedema",
        "category": "Alloying & Miedema Model",
        "title": "Cohesion in Metals: Transition Metal Alloys",
        "citation": "de Boer, F. R., Boom, R., Mattens, W. C. M., Miedema, A. R., & Niessen, A. K. (1988). Cohesion in Metals: Transition Metal Alloys. North-Holland, Amsterdam.",
        "coverage": "Miedema electronegativity, molar volume, and electron density at the Wigner–Seitz cell boundary.",
        "url": "https://www.sciencedirect.com/bookseries/cohesion-and-structure",
    },
    {
        "id": "bgs",
        "category": "Abundance & Economics",
        "title": "British Geological Survey (BGS) Risk List",
        "citation": "British Geological Survey (2015). Risk List 2015: Current supply risk index for chemical elements or element groups of economic value.",
        "coverage": "Relative supply risk index, recycling rates, and reference elemental commodity pricing.",
        "url": "https://www.bgs.ac.uk/mineralsuk/statistics/risklist.html",
    },
    {
        "id": "greenwood",
        "category": "Electronic & Inorganic Chemistry",
        "title": "Chemistry of the Elements (Greenwood & Earnshaw)",
        "citation": "Greenwood, N. N. & Earnshaw, A. (1997). Chemistry of the Elements (2nd ed.). Butterworth-Heinemann, Oxford.",
        "coverage": "Most common and textbook oxidation states of the chemical elements.",
        "url": "https://www.sciencedirect.com/book/9780750633659/chemistry-of-the-elements",
    },
    {
        "id": "niosh",
        "category": "Health, Safety & Toxicology",
        "title": "NIOSH Pocket Guide to Chemical Hazards & OSHA PELs",
        "citation": "NIOSH (2024). NIOSH Pocket Guide to Chemical Hazards (DHHS/NIOSH Pub. 2005-149); OSHA 29 CFR 1910.1000 Table Z-1.",
        "coverage": "Occupational airborne exposure limits (8h TWA, mg/m³) and elemental hazard/toxicity classifications.",
        "url": "https://www.cdc.gov/niosh/npg/",
    },
    {
        "id": "emsley_bio",
        "category": "Health, Safety & Toxicology",
        "title": "Biological Chemistry of the Elements (Emsley; Fraústo da Silva & Williams)",
        "citation": "Emsley, J. (2011). Nature's Building Blocks (2nd ed.). Oxford University Press; Fraústo da Silva, J. J. R. & Williams, R. J. P. (2001). The Biological Chemistry of the Elements (2nd ed.).",
        "coverage": "Human body elemental abundance and essential/trace/beneficial/toxic biological roles.",
        "url": "https://global.oup.com/",
    },
]

PROPERTY_SOURCE_MAP: Dict[str, List[str]] = {
    "ionic_radius": ["shannon", "mendeleev"],
    "atomic_radius": ["slater_bragg", "mendeleev"],
    "atomic_radius_rahm": ["rahm", "mendeleev"],
    "atomic_radius_group": ["slater_bragg", "rahm"],
    "covalent_radius_pyykko": ["pyykko", "mendeleev"],
    "covalent_radius_pyykko_double": ["pyykko", "mendeleev"],
    "covalent_radius_pyykko_triple": ["pyykko", "mendeleev"],
    "covalent_radius_cordero": ["cordero", "mendeleev"],
    "covalent_radius_bragg": ["slater_bragg", "mendeleev"],
    "covalent_radius_slater": ["slater_bragg", "mendeleev"],
    "covalent_radius": ["pyykko", "cordero"],
    "metallic_radius": ["kittel", "crc"],
    "metallic_radius_c12": ["kittel", "crc"],
    "metallic_radius_group": ["kittel", "crc"],
    "vdw_radius": ["vdw", "mendeleev"],
    "vdw_radius_alvarez": ["vdw", "mendeleev"],
    "vdw_radius_bondi": ["vdw", "mendeleev"],
    "vdw_radius_batsanov": ["vdw", "mendeleev"],
    "vdw_radius_mm3": ["vdw", "mendeleev"],
    "vdw_radius_uff": ["vdw", "mendeleev"],
    "vdw_radius_dreiding": ["vdw", "mendeleev"],
    "vdw_radius_truhlar": ["vdw", "mendeleev"],
    "vdw_radius_group": ["vdw", "mendeleev"],
    "en_pauling": ["pauling_allen", "crc"],
    "en_allen": ["pauling_allen", "mendeleev"],
    "en_ghosh": ["pauling_allen", "mendeleev"],
    "en_mullay": ["pauling_allen", "mendeleev"],
    "en_miedema": ["miedema", "mendeleev"],
    "en_gunnarsson_lundqvist": ["pauling_allen", "mendeleev"],
    "en_robles_bartolotti": ["pauling_allen", "mendeleev"],
    "electronegativity": ["pauling_allen", "mendeleev"],
    "ionization_energy": ["nist_asd", "mendeleev"],
    "ie_1": ["nist_asd", "mendeleev"],
    "ie_2": ["nist_asd", "mendeleev"],
    "ie_3": ["nist_asd", "mendeleev"],
    "ie_4": ["nist_asd", "mendeleev"],
    "ie_5": ["nist_asd", "mendeleev"],
    "ie_6": ["nist_asd", "mendeleev"],
    "electron_affinity": ["nist_asd", "crc"],
    "electronic_configuration": ["nist_asd", "iupac"],
    "unpaired_electrons": ["nist_asd", "iupac"],
    "valence_electrons": ["nist_asd", "iupac"],
    "z_eff": ["clementi", "mendeleev"],
    "oxidation_state_metric": ["greenwood", "iupac", "crc"],
    "common_oxidation_states": ["greenwood", "iupac", "crc"],
    "ox_most_common": ["greenwood", "iupac"],
    "ox_max": ["iupac", "crc"],
    "ox_min": ["iupac", "crc"],
    "ox_count": ["iupac", "crc"],
    "toxicity_class": ["niosh", "crc"],
    "exposure_limit_mg_m3": ["niosh"],
    "biological_role": ["emsley_bio"],
    "alloy_compatibility": ["hume_rothery", "miedema"],
    "pourbaix_diagram": ["pourbaix", "crc"],
    "phase_at_temp": ["crc", "mendeleev"],
    "std_reduction_potential": ["crc", "iupac"],
    "dipole_polarizability": ["crc", "mendeleev"],
    "c6": ["mendeleev", "crc"],
    "c6_gb": ["mendeleev", "crc"],
    "proton_affinity": ["nist_asd", "mendeleev"],
    "gas_basicity": ["nist_asd", "mendeleev"],
    "cohesive_energy": ["kittel", "crc"],
    "debye_temperature": ["kittel", "crc"],
    "superconducting_tc": ["kittel", "crc"],
    "elastic_modulus": ["kittel", "crc"],
    "bulk_modulus": ["kittel", "crc"],
    "youngs_modulus": ["crc", "kittel"],
    "shear_modulus": ["crc", "kittel"],
    "poissons_ratio": ["crc"],
    "hardness": ["crc"],
    "heat_capacity": ["crc", "mendeleev"],
    "enthalpy": ["crc", "mendeleev"],
    "electrical_transport": ["crc"],
    "dispersion_c6": ["mendeleev", "crc"],
    "gas_basicity_group": ["nist_asd", "mendeleev"],
    "abundance": ["crc", "mendeleev", "emsley_bio"],
    "supply_risk": ["bgs", "mendeleev"],
    "mohs_hardness": ["crc"],
    "vickers_hardness": ["crc"],
    "brinell_hardness": ["crc"],
    "molar_volume": ["iupac", "crc"],
    "speed_of_sound": ["crc"],
    "work_function": ["crc"],
    "electrical_conductivity": ["crc"],
    "electrical_resistivity": ["crc"],
    "magnetic_transition_temp": ["kittel", "crc"],
    "thermal_expansion": ["crc"],
    "thermal_conductivity": ["crc", "mendeleev"],
    "density": ["crc", "mendeleev"],
    "phase_temp": ["crc", "mendeleev"],
    "melting_point": ["crc", "mendeleev"],
    "boiling_point": ["crc", "mendeleev"],
    "critical_temperature": ["crc", "mendeleev"],
    "triple_point_temperature": ["crc", "mendeleev"],
    "specific_heat_capacity": ["crc", "mendeleev"],
    "molar_heat_capacity": ["crc", "mendeleev"],
    "fusion_heat": ["crc", "mendeleev"],
    "evaporation_heat": ["crc", "mendeleev"],
    "heat_of_formation": ["crc", "mendeleev"],
    "lattice_constant": ["kittel", "icsd_mp"],
    "lattice_structure": ["kittel", "icsd_mp"],
    "space_group": ["icsd_mp", "kittel"],
    "crystal_system": ["icsd_mp", "kittel"],
    "magnetic_ordering": ["crc", "kittel"],
    "xray_energy": ["nist_xray_neutron"],
    "xray_ka1": ["nist_xray_neutron"],
    "xray_la1": ["nist_xray_neutron"],
    "neutron_cross_section": ["nist_xray_neutron"],
    "stable_isotopes": ["nubase", "iupac"],
    "stable_isotopes_count": ["nubase", "iupac"],
    "stable_isotopes_list": ["nubase", "iupac"],
    "stable_isotopes_abundances": ["nubase", "iupac"],
    "dominant_isotope_abundance": ["nubase", "iupac"],
    "longest_half_life_s": ["nubase"],
    "magnetic_susceptibility": ["crc", "kittel"],
    "standard_molar_entropy": ["crc", "nist_asd"],
    "fermi_energy": ["kittel"],
    "refractive_index": ["crc"],
    "nmr_active": ["nubase", "iupac"],
    "radioactivity": ["nubase", "iupac"],
    "miedema_molar_volume": ["miedema", "mendeleev"],
    "miedema_electron_density": ["miedema", "mendeleev"],
    "abundance_crust": ["crc", "mendeleev"],
    "abundance_sea": ["crc", "mendeleev"],
    "abundance_human": ["crc"],
    "abundance_universe": ["crc"],
    "price_per_kg": ["bgs", "mendeleev"],
    "relative_supply_risk": ["bgs", "mendeleev"],
    "recycling_rate": ["bgs", "mendeleev"],
    "production_concentration": ["bgs", "mendeleev"],
    "reserve_distribution": ["bgs", "mendeleev"],
    "political_stability_of_top_producer": ["bgs", "mendeleev"],
    "political_stability_of_top_reserve_holder": ["bgs", "mendeleev"],
    "substitutability": ["bgs", "mendeleev"],
    "is_monoisotopic": ["nubase", "iupac"],
    "pettifor_number": ["mendeleev", "kittel"],
    "atomic_weight": ["iupac", "mendeleev"],
    "standard_phase": ["iupac", "crc"],
    "discovery_year": ["mendeleev", "crc"],
}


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


def _unpack_elements(raw_elements: Any) -> List[Dict[str, Any]]:
    if isinstance(raw_elements, list):
        return raw_elements
    cols = raw_elements["c"]
    return [
        {col: val for col, val in zip(cols, row) if val is not None}
        for row in raw_elements["r"]
    ]


def _pack_elements_columnar(elements: List[Dict[str, Any]]) -> Dict[str, Any]:
    cols: List[str] = []
    seen: set[str] = set()
    for elem in elements:
        row_idx, col_idx = grid_coords_for_z(int(elem["z"]))
        elem["row"] = row_idx
        elem["col"] = col_idx
        for k in elem:
            if k not in seen:
                seen.add(k)
                cols.append(k)
    rows = [[elem.get(k) for k in cols] for elem in elements]
    return {"c": cols, "r": rows}


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    default_out = root / "src" / "litept" / "resources" / "elements.json.gz"

    parser = argparse.ArgumentParser(description="Enrich/consolidate LitePT compact elements.json.gz")
    parser.add_argument("--in", dest="in_path", type=Path, default=default_out, help="Existing elements.json.gz")
    parser.add_argument("--db", type=Path, default=None, help="Optional mendeleev elements.db")
    parser.add_argument("--out", type=Path, default=default_out, help="Output elements.json.gz path")
    args = parser.parse_args()

    if not args.in_path.is_file():
        raise SystemExit(f"Input dataset not found: {args.in_path}")

    payload = json.loads(gzip.decompress(args.in_path.read_bytes()).decode("utf-8"))
    payload["elements"] = _unpack_elements(payload["elements"])
    enriched = apply_mendeleev_tables(payload, db_path=args.db)
    enriched = apply_tier2_datasets(enriched)
    enriched = apply_property_consolidations(enriched)

    n_elements = len(enriched["elements"])
    enriched["elements"] = _pack_elements_columnar(enriched["elements"])
    enriched["colormaps"] = COLORMAP_STOPS
    enriched["references"] = DATA_REFERENCES
    enriched["propertySources"] = PROPERTY_SOURCE_MAP

    args.out.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(enriched, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(raw)
    args.out.write_bytes(buf.getvalue())

    print(f"Wrote {args.out}")
    print(f"  Schema:     v{enriched['schema_version']}")
    print(f"  Elements:   {n_elements} (columnar)")
    print(f"  Properties: {len(enriched['properties'])} ({sum(1 for p in enriched['properties'] if p.get('params'))} parameterized)")
    print(f"  Raw JSON:   {len(raw):,} bytes")
    print(f"  Gzipped:    {args.out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
