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
    "abundance_crust",
    "abundance_sea",
    "neutron_cross_section",
    "price_per_kg",
    "electrical_conductivity",
    "thermal_conductivity",
    "c6",
    "c6_gb",
    "superconducting_tc",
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
        "oxidation_state_metric",
        "Oxidation State",
        "",
        "Electronic",
        "metric",
        "Metric",
        [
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
}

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
            stable = [r for r in rows if not r["is_radioactive"]]
            e["stable_isotopes_count"] = len(stable)
            nat = [r for r in rows if r["abundance"] is not None and float(r["abundance"]) > 0]
            if nat:
                dom = max(nat, key=lambda r: float(r["abundance"]))
                e["dominant_isotope"] = f"{dom['mass_number']}{e['symbol']} ({round(float(dom['abundance']), 1)}%)"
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
            "short": "Ionic / Crystal Radius (Shannon)",
            "unit": "pm",
            "group": "Radii",
            "label": "[Radii] Ionic / Crystal Radius (Shannon) (pm)",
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
            "short": "Effective Nuclear Charge (Zeff)",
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
        "space_group", "crystal_system", "magnetic_ordering", "standard_phase",
        "phase_at_temp", "pourbaix_diagram", "alloy_compatibility", "radioactivity",
        "is_radioactive", "std_reduction_potential", "mohs_hardness",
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
            "key": "alloy_compatibility",
            "short": "Alloy Compatibility (Binary)",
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
            "short": "Pourbaix Diagram (E–pH)",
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
            "short": "Phase at Temperature (T)",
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
                available_opts.append({"value": vkey, "label": vlabel})
                consumed_keys.add(vkey)
                max_count = max(max_count, cnt)
        if not available_opts:
            continue
        default_vkey = available_opts[0]["value"]
        default_meta = existing_by_key.get(default_vkey, {})
        unit_suffix = f" ({unit})" if unit else ""
        # Check signedness on default variant
        vals = [float(e[default_vkey]) for e in elements if e.get(default_vkey) is not None]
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

    group_order = {
        "Radii": 0,
        "Electronic": 1,
        "Solid-State": 2,
        "Nuclear & Spectroscopy": 3,
        "Structural": 4,
        "Alloying": 5,
        "Abundance & Economics": 6,
        "Atomic": 7,
        "Other": 8,
    }
    kept.sort(key=lambda p: (group_order.get(p["group"], 9), p["short"].lower()))
    for p in kept:
        p["default_log"] = p["key"] in _LOG_DEFAULT_KEYS
    payload["properties"] = kept
    payload["schema_version"] = 4
    return payload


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
    enriched = apply_mendeleev_tables(payload, db_path=args.db)
    enriched = apply_tier2_datasets(enriched)
    enriched = apply_property_consolidations(enriched)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(enriched, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(raw)
    args.out.write_bytes(buf.getvalue())

    print(f"Wrote {args.out}")
    print(f"  Schema:     v{enriched['schema_version']}")
    print(f"  Elements:   {len(enriched['elements'])}")
    print(f"  Properties: {len(enriched['properties'])} ({sum(1 for p in enriched['properties'] if p.get('params'))} parameterized)")
    print(f"  Raw JSON:   {len(raw):,} bytes")
    print(f"  Gzipped:    {args.out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
