#!/usr/bin/env python3
"""
Enrich and consolidate PeriLens's compact embedded dataset (`elements.json.gz`).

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
from typing import Any, Callable, Dict, List, Optional, Tuple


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
    "Ge": (-0.15, "GeO₂/Ge"),
    "As": (0.25, "As₂O₃/As"),
    "Se": (-0.92, "Se/Se²⁻"),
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
    "Ta": (-0.75, "Ta₂O₅/Ta"),
    "W":  (-0.12, "WO₃/W"),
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
    "U":  (6.0, 84.0, 0.23, 3155),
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
    "abundance_soil",
    "abundance_earth",
    "abundance_core",
    "abundance_sea",
    "abundance_river",
    "abundance_air",
    "abundance_sun",
    "abundance_human",
    "abundance_universe",
    "abundance_mantle",
    "abundance_meteorite",
    "ocean_residence_time",
    "dietary_intake",
    "dietary_rda",
    "dietary_ul",
    "dietary_safety_margin",
    "nmr_receptivity",
    "thermal_diffusivity",
    "thermal_distortion_index",
    "exposure_limit_mg_m3",
    "longest_half_life_s",
    "neutron_cross_section",
    "neutron_xs_coh",
    "neutron_xs_inc",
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

# Per-variant signedness / log-scale defaults for mixed-scale consolidated groups
_VARIANT_SIGNED = {
    "neutron_b_coh",
    "nmr_gamma",
    "nmr_quadrupole",
    "std_reduction_potential",
    "ox_most_common",
    "ox_max",
    "ox_min",
}
_VARIANT_LOG = {
    "neutron_cross_section",
    "neutron_xs_coh",
    "neutron_xs_inc",
    "nmr_receptivity",
    "electrical_conductivity",
    "electrical_resistivity",
    "thermal_diffusivity",
    "thermal_distortion_index",
    "vickers_hardness",
    "brinell_hardness",
    "dietary_rda",
    "dietary_ul",
    "dietary_safety_margin",
    "ocean_residence_time",
    "abundance_crust",
    "abundance_soil",
    "abundance_earth",
    "abundance_core",
    "abundance_sea",
    "abundance_river",
    "abundance_air",
    "abundance_sun",
    "abundance_human",
    "abundance_universe",
    "abundance_mantle",
    "abundance_meteorite",
    "c6",
    "c6_gb",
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
    "specific_conductivity": "kS·m²/kg",
    "lorenz_number": "10⁻⁸ W·Ω/K²",
    "abundance_crust": "mg/kg",
    "abundance_soil": "mg/kg",
    "abundance_earth": "mg/kg",
    "abundance_core": "mg/kg",
    "abundance_sea": "mg/kg",
    "abundance_river": "mg/kg",
    "abundance_air": "mg/kg",
    "abundance_sun": "mg/kg",
    "abundance_human": "mg/kg",
    "abundance_universe": "mg/kg",
    "abundance_mantle": "mg/kg",
    "abundance_meteorite": "mg/kg",
    "ocean_residence_time": "yr",
    "ocean_profile": "",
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
    "en_mulliken": "eV",
    "chemical_hardness": "eV",
    "chemical_softness": "eV⁻¹",
    "electrophilicity": "eV",
    "lattice_constant": "Å",
    "lattice_c_over_a": "",
    "neutron_cross_section": "b",
    "neutron_b_coh": "fm",
    "neutron_xs_coh": "b",
    "neutron_xs_inc": "b",
    "nuclear_binding_energy": "MeV/nucleon",
    "neutron_proton_ratio": "",
    "nmr_gamma": "MHz/T",
    "nmr_larmor": "MHz",
    "nmr_receptivity": "",
    "nmr_quadrupole": "fm²",
    "emission_vis_nm": "nm",
    "emission_persistent_nm": "nm",
    "thermal_diffusivity": "mm²/s",
    "thermal_effusivity": "kJ/(m²·K·s½)",
    "volumetric_heat_capacity": "J/(cm³·K)",
    "thermal_distortion_index": "MW/m",
    "pugh_ratio": "",
    "specific_stiffness": "MN·m/kg",
    "beam_stiffness_index": "GPa½·cm³/g",
    "plate_stiffness_index": "GPa⅓·cm³/g",
    "acoustic_impedance": "MRayl",
    "dietary_rda": "mg/day",
    "dietary_ul": "mg/day",
    "dietary_safety_margin": "×",
    "allotrope_count": "",
    "allotrope_sequence": "",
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
            ("en_allred_rochow", "Allred-Rochow"),
            ("en_mulliken", "Mulliken (eV)"),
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
            ("specific_conductivity", "Specific Cond. (σ/ρ)"),
            ("lorenz_number", "Lorenz Number (WF)"),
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
            ("abundance_crust", "Earth's Crust"),
            ("abundance_soil", "World Soil"),
            ("abundance_mantle", "Bulk Silicate Earth"),
            ("abundance_core", "Earth's Core"),
            ("abundance_earth", "Whole Earth"),
            ("abundance_meteorite", "CI Chondrite"),
            ("abundance_sea", "Oceans"),
            ("abundance_river", "Freshwater (Rivers)"),
            ("abundance_air", "Atmosphere (Air)"),
            ("abundance_human", "Human Body"),
            ("abundance_sun", "Sun (Photosphere)"),
            ("abundance_universe", "Universe"),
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
        "X-ray Spectroscopy",
        "keV",
        "Nuclear & Spectroscopy",
        "line",
        "Line / Edge",
        [
            ("xray_ka1", "Kα1 Emission"),
            ("xray_kb1", "Kβ1 Emission"),
            ("xray_la1", "Lα1 Emission"),
            ("xray_k_edge", "K Absorption Edge"),
            ("xray_l3_edge", "L₃ Absorption Edge"),
        ],
    ),
    (
        "neutron_cross_section",
        "Neutron Scattering & Absorption",
        "b",
        "Nuclear & Spectroscopy",
        "metric",
        "Metric",
        [
            ("neutron_cross_section", "Absorption σ_abs (b)"),
            ("neutron_b_coh", "Coherent Length b_c (fm)"),
            ("neutron_xs_coh", "Coherent σ_coh (b)"),
            ("neutron_xs_inc", "Incoherent σ_inc (b)"),
        ],
    ),
    (
        "nuclear_binding_energy",
        "Nuclear Binding Energy",
        "MeV/nucleon",
        "Nuclear & Spectroscopy",
        "metric",
        "Metric",
        [
            ("nuclear_binding_energy", "Binding Energy (B/A)"),
            ("neutron_proton_ratio", "N/Z Ratio"),
        ],
    ),
    (
        "nmr_parameters",
        "NMR Parameters",
        "MHz/T",
        "Nuclear & Spectroscopy",
        "metric",
        "Metric",
        [
            ("nmr_gamma", "Gyromagnetic Ratio γ/2π"),
            ("nmr_larmor", "Larmor Freq (11.74 T)"),
            ("nmr_receptivity", "Receptivity (vs ¹³C)"),
            ("nmr_quadrupole", "Quadrupole Moment Q"),
        ],
    ),
    (
        "atomic_emission",
        "Atomic Emission Spectrum",
        "nm",
        "Nuclear & Spectroscopy",
        "line",
        "Line",
        [
            ("emission_vis_nm", "Strongest Visible"),
            ("emission_persistent_nm", "Primary Analytical"),
        ],
    ),
    (
        "lattice_constant",
        "Lattice Parameters",
        "Å",
        "Solid-State",
        "param",
        "Parameter",
        [
            ("lattice_constant", "Parameter a (Å)"),
            ("lattice_c_over_a", "Axial Ratio c/a"),
        ],
    ),
    (
        "chemical_hardness",
        "Chemical Reactivity Indices",
        "eV",
        "Electronic",
        "metric",
        "Index",
        [
            ("chemical_hardness", "Hardness η"),
            ("chemical_softness", "Softness S"),
            ("electrophilicity", "Electrophilicity ω"),
        ],
    ),
    (
        "thermal_transport",
        "Thermal Transport Indices",
        "mm²/s",
        "Solid-State",
        "metric",
        "Index",
        [
            ("thermal_diffusivity", "Diffusivity α"),
            ("thermal_effusivity", "Effusivity e"),
            ("volumetric_heat_capacity", "Volumetric C_v"),
            ("thermal_distortion_index", "Distortion (κ/α_L)"),
        ],
    ),
    (
        "mech_performance",
        "Mechanical Performance Indices",
        "",
        "Solid-State",
        "metric",
        "Index",
        [
            ("pugh_ratio", "Pugh Ductility (B/G)"),
            ("specific_stiffness", "Specific Stiffness (E/ρ)"),
            ("beam_stiffness_index", "Beam Index (E½/ρ)"),
            ("plate_stiffness_index", "Plate Index (E⅓/ρ)"),
            ("acoustic_impedance", "Acoustic Impedance Z"),
        ],
    ),
    (
        "allotropic_transitions",
        "Allotropic Transitions",
        "",
        "Structural",
        "view",
        "View",
        [
            ("allotrope_count", "Solid Allotropes (1 atm)"),
            ("allotrope_sequence", "Transition Sequence"),
        ],
    ),
    (
        "dietary_intake",
        "Dietary Reference Intake",
        "mg/day",
        "Health & Safety",
        "threshold",
        "Metric",
        [
            ("dietary_rda", "Adult RDA / AI"),
            ("dietary_ul", "Tolerable Upper Limit"),
            ("dietary_safety_margin", "Safety Margin (UL/RDA)"),
        ],
    ),
    (
        "ocean_residence_time",
        "Ocean Residence Time",
        "yr",
        "Abundance & Economics",
        "view",
        "View",
        [
            ("ocean_residence_time", "Residence Time (yr)"),
            ("ocean_profile", "Water-Column Profile"),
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
    "Sc": 750, "Y": 589, "Ga": 60, "Ge": 7800, "Si": 9600, "C": 100000,
}

# Brinell Hardness (MPa — CRC Handbook)
_BRINELL_HARDNESS: Dict[str, float] = {
    "Li": 5.0, "Be": 600, "Na": 0.69, "Mg": 260, "Al": 245, "K": 0.36,
    "Ca": 167, "Sc": 750, "Ti": 716, "V": 628, "Cr": 1120, "Mn": 1960,
    "Fe": 490, "Co": 700, "Ni": 700, "Cu": 343, "Zn": 412, "Ga": 60,
    "As": 1440, "Se": 736, "Rb": 0.22, "Y": 589, "Zr": 650, "Nb": 736,
    "Mo": 1500, "Ru": 2160, "Rh": 1100, "Pd": 373, "Ag": 245, "Cd": 203,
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
    "Tb": 230.0, "Dy": 179.0, "Ho": 132.0, "Er": 85.0, "Tm": 58.0,
}

# Solar Photosphere Abundance (log epsilon scale; Asplund, Amarsi & Grevesse 2021, A&A 653, A141)
# Converted to mg/kg via w_X = 1e6 * X_surf * (A_X / A_H) * 10^(log_eps - 12), X_surf=0.7438, Y_surf=0.2423
_SUN_LOG_EPS: Dict[str, float] = {
    "Li": 0.96, "Be": 1.38, "B": 2.70, "C": 8.46, "N": 7.83, "O": 8.69, "F": 4.40,
    "Ne": 8.04, "Na": 6.22, "Mg": 7.55, "Al": 6.43, "Si": 7.51, "P": 5.41, "S": 7.12,
    "Cl": 5.23, "Ar": 6.40, "K": 5.03, "Ca": 6.30, "Sc": 3.12, "Ti": 4.95, "V": 3.90,
    "Cr": 5.62, "Mn": 5.42, "Fe": 7.46, "Co": 4.93, "Ni": 6.22, "Cu": 4.19, "Zn": 4.56,
    "Sr": 2.87, "Y": 2.18, "Zr": 2.54, "Mo": 1.85, "Ru": 1.75, "Pd": 1.57, "Ag": 0.94,
    "Sn": 2.04, "Ba": 2.18, "La": 1.10, "Ce": 1.58, "Eu": 0.52, "Gd": 1.07, "W": 0.65,
    "Os": 1.40, "Ir": 1.34, "Pt": 1.62, "Au": 0.90, "Pb": 1.75, "Th": 0.03, "U": -0.54,
}

# Whole Earth (Bulk Earth) Abundance (mg/kg by mass — McDonough 2003, Treatise on Geochemistry Vol. 2)
_ABUNDANCE_EARTH: Dict[str, float] = {
    "Fe": 319000, "O": 297000, "Si": 161000, "Mg": 154000, "Ni": 18220, "Ca": 17100,
    "Al": 15900, "S": 6350, "Cr": 4700, "Na": 1800, "Mn": 1700, "P": 1210, "Co": 880,
    "Ti": 810, "C": 730, "H": 260, "K": 160, "V": 105, "Cl": 76, "Cu": 60, "Zn": 40,
    "F": 17, "Sr": 13.4, "Sc": 10.9, "Zr": 7.1, "Ba": 4.5, "Pt": 1.9, "Mo": 1.7,
    "Ru": 1.3, "Pd": 1.0, "Os": 0.90, "Ir": 0.90, "Sn": 0.25, "Rh": 0.24, "Pb": 0.23,
    "W": 0.17, "Au": 0.16, "Re": 0.075, "Th": 0.055, "Ag": 0.050, "U": 0.015,
}

# Earth's Core Abundance (mg/kg by mass, Si-bearing model — McDonough 2003, Treatise on Geochemistry Vol. 2)
_ABUNDANCE_CORE: Dict[str, float] = {
    "Fe": 855000, "Si": 60000, "Ni": 52000, "S": 19000, "Cr": 9000, "Co": 2500,
    "P": 2000, "C": 2000, "Mn": 300, "V": 150, "Cu": 125, "Ge": 20, "Se": 8.0,
    "Pt": 5.7, "As": 5.0, "Mo": 5.0, "Ru": 4.3, "Pd": 3.1, "Os": 2.8, "Ir": 2.6,
    "Te": 0.85, "Rh": 0.74, "Au": 0.50, "Sn": 0.50, "W": 0.47, "Pb": 0.40,
    "Re": 0.23, "Ag": 0.15, "Sb": 0.13, "Bi": 0.03,
}

# World Average Soil Abundance (mg/kg dry weight — Kabata-Pendias 2011; Bowen 1979)
_ABUNDANCE_SOIL: Dict[str, float] = {
    "O": 490000, "Si": 300000, "Al": 71000, "Fe": 40000, "C": 20000, "Ca": 15000,
    "K": 15000, "Mg": 10000, "Na": 5000, "Ti": 4500, "N": 2000, "P": 800, "Mn": 550,
    "Ba": 500, "S": 400, "Zr": 260, "F": 250, "Sr": 200, "Cl": 100, "V": 95, "Rb": 68,
    "Cr": 60, "Zn": 60, "Ce": 56, "Ni": 29, "La": 27, "Cu": 25, "Pb": 20, "Li": 20,
    "B": 15, "Ga": 15, "Br": 10, "Th": 9.4, "Co": 9.0, "As": 5.5, "Cs": 4.0, "I": 2.8,
    "U": 2.7, "Sn": 2.5, "Be": 1.8, "Mo": 1.5, "W": 1.5, "Sb": 1.0, "Se": 0.40,
    "Cd": 0.35, "Bi": 0.30, "Ag": 0.13, "Hg": 0.07,
}

# World Average Dissolved River Water Abundance (mg/kg — Gaillardet, Viers & Dupré 2003/2014)
_ABUNDANCE_RIVER: Dict[str, float] = {
    "O": 888000, "H": 111000, "Ca": 15.0, "C": 11.5, "Cl": 7.8, "Na": 6.3, "Si": 4.5,
    "Mg": 4.1, "S": 3.7, "K": 1.4, "N": 0.37, "F": 0.10, "Fe": 0.066, "Sr": 0.060,
    "Mn": 0.034, "Al": 0.032, "Ba": 0.023, "Br": 0.020, "B": 0.010, "Li": 0.00184,
    "Rb": 0.00163, "Cu": 0.00148, "Ni": 0.00080, "V": 0.00071, "Cr": 0.00070,
    "As": 0.00062, "Zn": 0.00060, "Mo": 0.00042, "U": 0.00037, "Ce": 0.00026,
    "Co": 0.00015, "La": 0.00012, "Cd": 0.00008, "Pb": 0.000079, "Sb": 0.00007,
    "Se": 0.00007, "Th": 0.000041, "Y": 0.00004, "Zr": 0.000039, "Ga": 0.00003,
    "Cs": 0.000011, "Be": 0.000009, "Ge": 0.000007,
}

# Dry Sea-Level Atmosphere (Air) Abundance (mg/kg by mass — CRC 104th ed. / NOAA / Warneck 2000)
_ABUNDANCE_AIR: Dict[str, float] = {
    "N": 755200, "O": 231900, "Ar": 12880, "C": 175.0, "Ne": 12.7, "Kr": 3.30,
    "He": 0.724, "Xe": 0.394, "H": 0.303, "Cl": 0.0031, "S": 0.00066, "F": 0.00066,
    "Br": 4.1e-5, "I": 1.0e-5, "Hg": 1.2e-6, "Rn": 5.0e-14,
}

# Human Body Abundance (mg/kg by mass — Emsley / ICRP / CRC)
_ABUNDANCE_HUMAN: Dict[str, float] = {
    "O": 650000, "C": 185000, "H": 95000, "N": 32000, "Ca": 15000, "P": 10000,
    "K": 2500, "S": 2500, "Na": 1500, "Cl": 1500, "Mg": 500, "Fe": 60,
    "F": 37, "Zn": 33, "Si": 18, "Rb": 4.6, "Sr": 4.6, "Br": 2.9,
    "Pb": 1.7, "Cu": 1.0, "Al": 0.9, "Cd": 0.7, "Ce": 0.005, "Ba": 0.3,
    "Sn": 0.2, "I": 0.2, "Ti": 0.2, "B": 0.7, "Se": 0.2, "Ni": 0.1,
    "Cr": 0.03, "Mn": 0.2, "As": 0.05, "Li": 0.03, "Hg": 0.09, "Cs": 0.02,
    "Mo": 0.1, "Ge": 0.07, "Co": 0.02, "Sb": 0.03, "Ag": 0.01, "Au": 0.003,
    "V": 0.0014, "U": 0.0013,
}

# Cosmic / Protosolar Abundance (mg/kg by mass — Lodders 2021, Space Sci. Rev. 217, 44)
_ABUNDANCE_UNIVERSE: Dict[str, float] = {
    "H": 711000, "He": 274000, "O": 6600, "C": 2900, "Ne": 1700, "Fe": 1200,
    "N": 800, "Si": 670, "Mg": 650, "S": 360, "Ar": 75, "Ca": 64,
    "Ni": 71, "Al": 56, "Na": 35, "Cr": 17, "Mn": 13, "P": 6.5,
    "Co": 3.5, "K": 3.5, "Ti": 3.1, "Cl": 4.5, "V": 0.33, "F": 0.45,
    "Zn": 1.8, "Cu": 0.70, "Ge": 0.22, "Kr": 0.11, "Se": 0.13, "Sr": 0.048,
    "Zr": 0.024, "Sc": 0.039, "Ba": 0.015, "Ce": 0.0038, "Ga": 0.066, "Pb": 0.016,
    "Rb": 0.015, "Xe": 0.017, "Y": 0.009, "As": 0.011, "Br": 0.021, "Li": 0.009,
    "Mo": 0.0056, "Nd": 0.0029, "Pt": 0.0058, "Ru": 0.0044, "Sn": 0.0095, "Te": 0.014,
    "Os": 0.0030, "Pd": 0.0034, "B": 0.0040, "Be": 0.00014, "Cd": 0.0041, "Dy": 0.0015,
    "Er": 0.00098, "Gd": 0.0013, "Ir": 0.0029, "La": 0.0015, "Nb": 0.0018, "Pr": 0.00056,
    "Sm": 0.00091, "Yb": 0.0010, "Ag": 0.0012, "Au": 0.00086, "Bi": 0.00067, "Cs": 0.0011,
    "Eu": 0.00035, "Hf": 0.00067, "Hg": 0.0021, "Ho": 0.00035, "I": 0.0036, "In": 0.00046,
    "Lu": 0.00015, "Re": 0.00024, "Rh": 0.00086, "Sb": 0.0019, "Ta": 0.00009, "Tb": 0.00023,
    "Th": 0.00021, "Tl": 0.00088, "Tm": 0.00015, "U": 0.00006, "W": 0.00056,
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
    "Mo": 138.0, "Os": 87.6, "Ca": 201.0, "As": 50.2, "Sr": 35.3,
    "Ba": 18.4, "Y": 17.2, "Mn": 7.81, "I": 0.449, "P": 0.236,
}

# Explicit thermal conductivity overrides fixing erroneous upstream mendeleev values
_THERMAL_COND_OVERRIDE: Dict[str, float] = {
    "Br": 0.122,   # liquid Br2 (upstream 0.005 is gaseous)
    "Te": 2.35,    # polycrystalline trigonal Te (upstream 14.3 ~6x high)
    "C": 129.0,    # polycrystalline graphite matching P63/mmc (upstream 1.59 amorphous)
    "Ga": 40.6,    # solid alpha-Ga at 298 K (upstream 28.1 liquid)
}

# Elastic modulus consistency overrides (CRC Handbook / ASM / Kittel)
_ELASTIC_OVERRIDE: Dict[str, Dict[str, float]] = {
    "U":  {"bulk_modulus": 111.0, "shear_modulus": 84.0},
    "Te": {"bulk_modulus": 23.0},
    "Ru": {"bulk_modulus": 310.0},
    "Yb": {"bulk_modulus": 15.0},
    "Li": {"youngs_modulus": 11.0},
    "Zr": {"youngs_modulus": 88.0},
    "Ga": {"youngs_modulus": 92.0},
    "Pu": {"bulk_modulus": 54.0},
}

# Electron Affinity patches (eV; NIST/Tang)
_EA_OVERRIDE: Dict[str, Optional[float]] = {
    "He": None, "Ar": None, "Be": None, "N": None, "Xe": None, "Yb": None,
    "Nd": 0.162, "Eu": 0.116, "Tb": 0.131,
}

# Seawater dissolved abundance overrides & gap-fills (mg/kg; Nozaki 1997 / Bruland & Lohan 2003)
_ABUNDANCE_SEA_OVERRIDE: Dict[str, float] = {
    "In": 1.0e-7, "Bi": 3.0e-8, "Hg": 1.4e-7, "Au": 2.0e-8, "Ta": 1.0e-8,
    "Ti": 6.5e-6, "Ru": 5.0e-9, "Fe": 3.0e-5, "Th": 2.0e-8, "Hf": 1.8e-7,
    "Nb": 3.0e-7, "Be": 2.1e-7, "Ga": 1.2e-6, "Ag": 2.0e-6, "Co": 1.2e-6,
    "Zn": 3.5e-4, "Pb": 2.7e-6, "Mn": 2.0e-5, "W": 1.0e-5, "Sn": 5.0e-7,
    "Al": 3.0e-4, "Pt": 5.0e-8, "Pd": 6.0e-8, "Rh": 8.0e-8, "Os": 1.0e-8,
    "Ir": 1.3e-10, "Te": 7.0e-8,
}

# Bulk Continental Crust overrides (mg/kg; Rudnick & Gao 2003)
_ABUNDANCE_CRUST_OVERRIDE: Dict[str, float] = {
    "Bi": 0.18, "Os": 4.1e-5, "Ir": 3.7e-5, "Pd": 0.0015, "Rh": 0.0002,
    "Re": 0.00019, "Pt": 0.0015, "Au": 0.0013, "Ru": 0.0006, "Te": 0.005,
}

# Crystallography alignment overrides for exact Powder XRD simulation
_LATTICE_OVERRIDE: Dict[str, Dict[str, Any]] = {
    "C":  {"lattice_structure": "HEX", "lattice_constant": 2.464},
    "In": {"lattice_constant": 3.252},
    "La": {"lattice_structure": "DHCP", "lattice_constant": 3.774},
    "Pr": {"lattice_structure": "DHCP"},
    "Nd": {"lattice_structure": "DHCP"},
    "Pm": {"lattice_structure": "DHCP", "lattice_constant": 3.65},
    "Am": {"lattice_structure": "DHCP", "lattice_constant": 3.468},
    "Cm": {"lattice_structure": "DHCP", "lattice_constant": 3.496},
    "Bk": {"lattice_structure": "DHCP", "lattice_constant": 3.416},
    "Cf": {"lattice_structure": "DHCP", "lattice_constant": 3.384},
    "Sn": {"lattice_constant": 5.832},
    "B":  {"lattice_structure": "RHL"},
    "O":  {"lattice_structure": "MCL"},
    "P":  {"lattice_structure": "ORC"},
    "Ra": {"lattice_constant": 5.148},
    "Es": {"lattice_constant": 5.75},
}

# Oxidation state internal consistency fixes (Greenwood & Earnshaw / IUPAC)
_OX_OVERRIDE: Dict[str, Tuple[str, int, int, int]] = {
    "Re": ("+4, +7", 4, 7, 2),
    "No": ("+2, +3", 2, 3, 2),
    "Os": ("+4, +8", 4, 8, 2),
    "Ru": ("+3, +4, +8", 3, 8, 3),
    "Au": ("+1, +3", 1, 3, 2),
    "Kr": ("0, +2", 0, 2, 2),
    "Xe": ("0, +2, +4, +6", 0, 6, 4),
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
    "Hg": 0.025, "Rh": 0.1, "Pb": 0.05, "V": 0.05, "U": 0.05, "Co": 0.05,
    "P": 0.1, "Te": 0.1, "Tl": 0.1, "Se": 0.2, "F": 0.2, "In": 0.1,
    "Cr": 0.5, "Ba": 0.5, "Sb": 0.5, "Hf": 0.5, "Br": 0.7,
    "Ni": 1.0, "Cu": 1.0, "Mn": 1.0, "I": 1.0, "Y": 1.0, "Cl": 1.5,
    "Sn": 2.0, "Na": 2.0, "K": 2.0, "Ca": 2.0, "B": 2.0, "Zr": 5.0,
    "Ta": 5.0, "W": 5.0, "Mo": 5.0, "Fe": 5.0, "Al": 5.0, "Zn": 5.0,
    "Nb": 5.0, "Ti": 10.0, "Mg": 10.0, "Si": 10.0, "C": 2.5,
    "Bi": 10.0, "Cs": 2.0,
}

# Biological Role in Humans (Emsley, Nature's Building Blocks / Fraústo da Silva & Williams / EFSA)
_BIO_BULK_ESSENTIAL = {"H", "C", "N", "O", "Na", "Mg", "P", "S", "Cl", "K", "Ca"}
_BIO_TRACE_ESSENTIAL = {"Fe", "Zn", "Cu", "Mn", "I", "Se", "Mo", "Co"}
_BIO_BENEFICIAL = {"B", "Si", "V", "Ni", "Br", "Li", "Sr", "Cr", "F"}
_BIO_TOXIC = {"Be", "As", "Cd", "Hg", "Tl", "Pb", "Po", "Ra", "Th", "U", "Np", "Pu", "Am", "Cm", "Sb", "Ba", "Os"}

# Hazard / Toxicity Class (NIOSH / GHS / CRC Handbook)
_TOX_SEVERE = {"Be", "F", "P", "As", "Se", "Cd", "Os", "Hg", "Tl", "Pb", "Cl", "Br"}
_TOX_HIGH = {"Cr", "Co", "Ni", "Sb", "Te", "Ba", "I", "V", "Mn", "In"}
_TOX_MODERATE = {"Li", "Na", "K", "Rb", "Cs", "Cu", "Zn", "Ag", "Sn", "W", "Pt", "Al", "B", "Ga", "Ge", "Sr", "Mo", "Pd", "La", "Ce", "Gd"}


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


# ---------------------------------------------------------------------------
# Expanded Curated Tables (Chemistry, Physics, Materials & Bio/Geo/Medicine)
# ---------------------------------------------------------------------------

# Allred-Rochow Electronegativity (Allred & Rochow 1958; Little & Jones 1960; Z=1..92 excl. noble gases)
_EN_ALLRED_ROCHOW: Dict[str, float] = {
    "H": 2.20, "Li": 0.97, "Be": 1.47, "B": 2.01, "C": 2.50, "N": 3.07, "O": 3.50, "F": 4.10,
    "Na": 1.01, "Mg": 1.23, "Al": 1.47, "Si": 1.74, "P": 2.06, "S": 2.44, "Cl": 2.83,
    "K": 0.91, "Ca": 1.04, "Sc": 1.20, "Ti": 1.32, "V": 1.45, "Cr": 1.56, "Mn": 1.60, "Fe": 1.64,
    "Co": 1.70, "Ni": 1.75, "Cu": 1.75, "Zn": 1.66, "Ga": 1.82, "Ge": 2.02, "As": 2.20, "Se": 2.48, "Br": 2.74,
    "Rb": 0.89, "Sr": 0.99, "Y": 1.11, "Zr": 1.22, "Nb": 1.23, "Mo": 1.30, "Tc": 1.36, "Ru": 1.42,
    "Rh": 1.45, "Pd": 1.35, "Ag": 1.42, "Cd": 1.46, "In": 1.49, "Sn": 1.72, "Sb": 1.82, "Te": 2.01, "I": 2.21,
    "Cs": 0.86, "Ba": 0.97, "La": 1.08, "Ce": 1.08, "Pr": 1.07, "Nd": 1.07, "Pm": 1.07, "Sm": 1.07,
    "Eu": 1.01, "Gd": 1.11, "Tb": 1.10, "Dy": 1.10, "Ho": 1.10, "Er": 1.11, "Tm": 1.11, "Yb": 1.06, "Lu": 1.14,
    "Hf": 1.23, "Ta": 1.33, "W": 1.40, "Re": 1.46, "Os": 1.52, "Ir": 1.55, "Pt": 1.44, "Au": 1.42,
    "Hg": 1.44, "Tl": 1.44, "Pb": 1.55, "Bi": 1.67, "Po": 1.76, "At": 1.90,
    "Fr": 0.86, "Ra": 0.97, "Ac": 1.00, "Th": 1.11, "Pa": 1.14, "U": 1.22, "Np": 1.22, "Pu": 1.22,
}

# Oxide Acid-Base Character: (primary_character, highest_oxide_character, primary_formula)
# Greenwood & Earnshaw (1997); Smith (1987) J. Chem. Educ. 64, 480
_OXIDE_CHARACTER: Dict[str, Tuple[str, str, str]] = {
    "H": ("Amphoteric", "Amphoteric", "H₂O"),
    "Li": ("Basic", "Basic", "Li₂O"), "Be": ("Amphoteric", "Amphoteric", "BeO"),
    "B": ("Acidic", "Acidic", "B₂O₃"), "C": ("Acidic", "Acidic", "CO₂"),
    "N": ("Acidic", "Acidic", "N₂O₅"), "O": ("Amphoteric", "Amphoteric", "O₂"),
    "F": ("Acidic", "Acidic", "OF₂"),
    "Na": ("Basic", "Basic", "Na₂O"), "Mg": ("Basic", "Basic", "MgO"),
    "Al": ("Amphoteric", "Amphoteric", "Al₂O₃"), "Si": ("Acidic", "Acidic", "SiO₂"),
    "P": ("Acidic", "Acidic", "P₄O₁₀"), "S": ("Acidic", "Acidic", "SO₃"),
    "Cl": ("Acidic", "Acidic", "Cl₂O₇"),
    "K": ("Basic", "Basic", "K₂O"), "Ca": ("Basic", "Basic", "CaO"),
    "Sc": ("Basic", "Basic", "Sc₂O₃"), "Ti": ("Amphoteric", "Amphoteric", "TiO₂"),
    "V": ("Amphoteric", "Acidic", "V₂O₅"), "Cr": ("Amphoteric", "Acidic", "Cr₂O₃"),
    "Mn": ("Basic", "Acidic", "MnO₂"), "Fe": ("Basic", "Amphoteric", "Fe₂O₃"),
    "Co": ("Basic", "Amphoteric", "CoO"), "Ni": ("Basic", "Basic", "NiO"),
    "Cu": ("Basic", "Basic", "CuO"), "Zn": ("Amphoteric", "Amphoteric", "ZnO"),
    "Ga": ("Amphoteric", "Amphoteric", "Ga₂O₃"), "Ge": ("Amphoteric", "Acidic", "GeO₂"),
    "As": ("Amphoteric", "Acidic", "As₂O₃"), "Se": ("Acidic", "Acidic", "SeO₂"),
    "Br": ("Acidic", "Acidic", "Br₂O"),
    "Rb": ("Basic", "Basic", "Rb₂O"), "Sr": ("Basic", "Basic", "SrO"),
    "Y": ("Basic", "Basic", "Y₂O₃"), "Zr": ("Amphoteric", "Amphoteric", "ZrO₂"),
    "Nb": ("Acidic", "Acidic", "Nb₂O₅"), "Mo": ("Acidic", "Acidic", "MoO₃"),
    "Tc": ("Acidic", "Acidic", "Tc₂O₇"), "Ru": ("Amphoteric", "Acidic", "RuO₂"),
    "Rh": ("Basic", "Amphoteric", "Rh₂O₃"), "Pd": ("Basic", "Basic", "PdO"),
    "Ag": ("Basic", "Basic", "Ag₂O"), "Cd": ("Basic", "Basic", "CdO"),
    "In": ("Amphoteric", "Amphoteric", "In₂O₃"), "Sn": ("Amphoteric", "Amphoteric", "SnO₂"),
    "Sb": ("Amphoteric", "Acidic", "Sb₂O₃"), "Te": ("Amphoteric", "Acidic", "TeO₂"),
    "I": ("Acidic", "Acidic", "I₂O₅"), "Xe": ("Acidic", "Acidic", "XeO₃"),
    "Cs": ("Basic", "Basic", "Cs₂O"), "Ba": ("Basic", "Basic", "BaO"),
    "La": ("Basic", "Basic", "La₂O₃"), "Ce": ("Basic", "Basic", "CeO₂"),
    "Pr": ("Basic", "Basic", "Pr₂O₃"), "Nd": ("Basic", "Basic", "Nd₂O₃"),
    "Pm": ("Basic", "Basic", "Pm₂O₃"), "Sm": ("Basic", "Basic", "Sm₂O₃"),
    "Eu": ("Basic", "Basic", "Eu₂O₃"), "Gd": ("Basic", "Basic", "Gd₂O₃"),
    "Tb": ("Basic", "Basic", "Tb₂O₃"), "Dy": ("Basic", "Basic", "Dy₂O₃"),
    "Ho": ("Basic", "Basic", "Ho₂O₃"), "Er": ("Basic", "Basic", "Er₂O₃"),
    "Tm": ("Basic", "Basic", "Tm₂O₃"), "Yb": ("Basic", "Basic", "Yb₂O₃"),
    "Lu": ("Basic", "Basic", "Lu₂O₃"),
    "Hf": ("Amphoteric", "Amphoteric", "HfO₂"), "Ta": ("Acidic", "Acidic", "Ta₂O₅"),
    "W": ("Acidic", "Acidic", "WO₃"), "Re": ("Acidic", "Acidic", "Re₂O₇"),
    "Os": ("Acidic", "Acidic", "OsO₄"), "Ir": ("Amphoteric", "Amphoteric", "IrO₂"),
    "Pt": ("Amphoteric", "Amphoteric", "PtO₂"), "Au": ("Amphoteric", "Amphoteric", "Au₂O₃"),
    "Hg": ("Basic", "Basic", "HgO"), "Tl": ("Basic", "Basic", "Tl₂O"),
    "Pb": ("Amphoteric", "Amphoteric", "PbO"), "Bi": ("Basic", "Amphoteric", "Bi₂O₃"),
    "Po": ("Amphoteric", "Amphoteric", "PoO₂"), "At": ("Acidic", "Acidic", "At₂O"),
    "Fr": ("Basic", "Basic", "Fr₂O"), "Ra": ("Basic", "Basic", "RaO"),
    "Ac": ("Basic", "Basic", "Ac₂O₃"), "Th": ("Basic", "Basic", "ThO₂"),
    "Pa": ("Amphoteric", "Amphoteric", "Pa₂O₅"), "U": ("Amphoteric", "Amphoteric", "UO₃"),
    "Np": ("Amphoteric", "Amphoteric", "NpO₂"), "Pu": ("Basic", "Amphoteric", "PuO₂"),
}

# Standard Ion Hydration Enthalpy ΔH°_hyd (kJ/mol) & reference ion (Marcus 1991; Smith 1977)
_HYDRATION_ENTHALPY: Dict[str, Tuple[float, str]] = {
    "H": (-1091, "H⁺"), "Li": (-520, "Li⁺"), "Be": (-2494, "Be²⁺"),
    "N": (-307, "NH₄⁺"), "F": (-505, "F⁻"),
    "Na": (-405, "Na⁺"), "Mg": (-1926, "Mg²⁺"), "Al": (-4665, "Al³⁺"),
    "S": (-1315, "S²⁻"), "Cl": (-363, "Cl⁻"),
    "K": (-321, "K⁺"), "Ca": (-1579, "Ca²⁺"), "Sc": (-3960, "Sc³⁺"),
    "Ti": (-1862, "Ti²⁺"), "V": (-1883, "V²⁺"), "Cr": (-4620, "Cr³⁺"),
    "Mn": (-1845, "Mn²⁺"), "Fe": (-4430, "Fe³⁺"), "Co": (-2010, "Co²⁺"),
    "Ni": (-2106, "Ni²⁺"), "Cu": (-2100, "Cu²⁺"), "Zn": (-2046, "Zn²⁺"),
    "Ga": (-4685, "Ga³⁺"), "Se": (-1100, "Se²⁻"), "Br": (-336, "Br⁻"),
    "Rb": (-296, "Rb⁺"), "Sr": (-1445, "Sr²⁺"), "Y": (-3620, "Y³⁺"),
    "Zr": (-6850, "Zr⁴⁺"), "Pd": (-2015, "Pd²⁺"), "Ag": (-475, "Ag⁺"),
    "Cd": (-1809, "Cd²⁺"), "In": (-4112, "In³⁺"), "Sn": (-1554, "Sn²⁺"),
    "I": (-295, "I⁻"), "Cs": (-263, "Cs⁺"), "Ba": (-1304, "Ba²⁺"),
    "La": (-3296, "La³⁺"), "Ce": (-3370, "Ce³⁺"), "Pr": (-3413, "Pr³⁺"),
    "Nd": (-3442, "Nd³⁺"), "Pm": (-3478, "Pm³⁺"), "Sm": (-3515, "Sm³⁺"),
    "Eu": (-3547, "Eu³⁺"), "Gd": (-3571, "Gd³⁺"), "Tb": (-3605, "Tb³⁺"),
    "Dy": (-3637, "Dy³⁺"), "Ho": (-3667, "Ho³⁺"), "Er": (-3691, "Er³⁺"),
    "Tm": (-3717, "Tm³⁺"), "Yb": (-3739, "Yb³⁺"), "Lu": (-3760, "Lu³⁺"),
    "Hf": (-6920, "Hf⁴⁺"), "Pt": (-2125, "Pt²⁺"), "Au": (-644, "Au⁺"),
    "Hg": (-1829, "Hg²⁺"), "Tl": (-326, "Tl⁺"), "Pb": (-1481, "Pb²⁺"),
    "Bi": (-3620, "Bi³⁺"), "Ra": (-1262, "Ra²⁺"), "Ac": (-3120, "Ac³⁺"),
    "Th": (-6180, "Th⁴⁺"), "U": (-6530, "U⁴⁺"), "Pu": (-6580, "Pu⁴⁺"),
    "Am": (-3420, "Am³⁺"),
}

# Open-circuit corrosion potential in flowing ambient seawater (25 °C, V vs SCE; ASTM G82-98 / MIL-STD-889D)
_GALVANIC_SEAWATER_SCE: Dict[str, float] = {
    "Mg": -1.60, "Zn": -1.03, "Be": -0.97, "Al": -0.79, "Cd": -0.70,
    "In": -0.62, "Fe": -0.61, "Pb": -0.50, "Sn": -0.49, "Cu": -0.36,
    "Co": -0.35, "Sb": -0.26, "Bi": -0.25, "Ni": -0.20, "W":  -0.20,
    "Cr": -0.18, "Mo": -0.15, "Ag": -0.13, "Zr": -0.12, "Nb": -0.08,
    "Ti": -0.05, "Ta": -0.02, "Pd":  0.10, "Rh":  0.12, "Ir":  0.15,
    "Au":  0.15, "Pt":  0.20, "C":   0.25,
}

# Temperature Coefficient of Electrical Resistance α_R at 293 K (10^-3 K^-1; CRC 104th / Matula 1979)
_TEMP_COEFF_RESISTANCE: Dict[str, float] = {
    "Li": 4.50, "Be": 9.00, "B": -7.0, "C": -0.50, "Na": 4.30, "Mg": 3.85,
    "Al": 4.29, "Si": -75.0, "K": 4.50, "Ca": 4.16, "Sc": 2.90, "Ti": 3.80,
    "V": 3.90, "Cr": 3.00, "Mn": 0.40, "Fe": 6.51, "Co": 6.04, "Ni": 6.90,
    "Cu": 3.93, "Zn": 4.19, "Ga": 4.00, "Ge": -48.0, "As": 4.20, "Se": -4.0,
    "Rb": 4.80, "Sr": 3.80, "Y": 2.70, "Zr": 4.40, "Nb": 3.95, "Mo": 4.35,
    "Ru": 4.10, "Rh": 4.57, "Pd": 3.77, "Ag": 3.80, "Cd": 4.20, "In": 4.90,
    "Sn": 4.50, "Sb": 4.70, "Te": -2.0, "Cs": 4.80, "Ba": 4.00, "La": 2.18,
    "Ce": 0.87, "Pr": 1.71, "Nd": 1.64, "Gd": 1.76, "Tb": 1.80, "Dy": 1.19,
    "Ho": 1.71, "Er": 2.01, "Tm": 1.95, "Yb": 1.30, "Lu": 2.40, "Hf": 4.40,
    "Ta": 3.83, "W": 4.50, "Re": 3.95, "Os": 4.20, "Ir": 3.92, "Pt": 3.92,
    "Au": 3.40, "Hg": 0.89, "Tl": 5.10, "Pb": 3.90, "Bi": 4.20, "Th": 3.80, "U": 2.10,
}

# Electronic Band Gap E_g (eV) for elemental semiconductors & molecular insulators (Madelung / Kittel / CRC)
_BAND_GAP: Dict[str, float] = {
    "H": 10.9, "B": 1.56, "C": 5.47, "N": 10.8, "O": 5.60, "F": 3.80, "Ne": 21.6,
    "Si": 1.12, "P": 0.33, "S": 2.61, "Cl": 2.50, "Ar": 14.2,
    "Ge": 0.67, "As": 1.20, "Se": 1.74, "Br": 2.10, "Kr": 11.6,
    "Sn": 0.08, "Te": 0.33, "I": 1.30, "Xe": 9.30,
}

# Axial Ratio c/a for non-cubic ambient crystal structures (verified vs unit-cell density; Kittel / Donohue / ICSD)
_LATTICE_C_OVER_A: Dict[str, float] = {
    "H": 1.632, "He": 1.633, "Be": 1.568, "N": 1.651, "Mg": 1.624,
    "Sc": 1.592, "Ti": 1.587, "Co": 1.623, "Zn": 1.856, "Y": 1.571,
    "Zr": 1.593, "Tc": 1.604, "Ru": 1.582, "Cd": 1.886, "Gd": 1.591,
    "Tb": 1.581, "Dy": 1.573, "Ho": 1.570, "Er": 1.570, "Tm": 1.570,
    "Lu": 1.584, "Hf": 1.581, "Re": 1.615, "Os": 1.579, "Tl": 1.598,
    "C": 2.724,
    "La": 3.225, "Pr": 3.224, "Nd": 3.226, "Pm": 3.192,
    "Am": 3.241, "Cm": 3.244, "Bk": 3.240, "Cf": 3.262,
    "In": 1.521, "Pa": 0.825, "Sn": 0.546,
    "Se": 1.136, "Te": 1.330,
}

# Equilibrium 1 atm Solid-State Allotropes: [[T_start_K, phase_label], ...] (Massalski 1990; Young 1991; CRC)
_ALLOTROPES: Dict[str, List[List[Any]]] = {
    "Li": [[0, "α-Rhom"], [78, "β-BCC"]],
    "Be": [[0, "α-HCP"], [1527, "β-BCC"]],
    "Na": [[0, "α-HCP"], [36, "β-BCC"]],
    "S":  [[0, "α-Ortho"], [369, "β-Mono"]],
    "Ca": [[0, "α-FCC"], [716, "β-BCC"]],
    "Sc": [[0, "α-HCP"], [1610, "β-BCC"]],
    "Ti": [[0, "α-HCP"], [1155, "β-BCC"]],
    "Mn": [[0, "α-Cubic"], [980, "β-Cubic"], [1360, "γ-FCC"], [1411, "δ-BCC"]],
    "Fe": [[0, "α-BCC"], [1185, "γ-FCC"], [1667, "δ-BCC"]],
    "Co": [[0, "ε-HCP"], [695, "α-FCC"]],
    "Sr": [[0, "α-FCC"], [820, "β-BCC"]],
    "Y":  [[0, "α-HCP"], [1751, "β-BCC"]],
    "Zr": [[0, "α-HCP"], [1136, "β-BCC"]],
    "Sn": [[0, "α-Diam"], [286, "β-Tet"]],
    "La": [[0, "α-DHCP"], [583, "β-FCC"], [1138, "γ-BCC"]],
    "Ce": [[0, "α-FCC"], [95, "β-DHCP"], [263, "γ-FCC"], [999, "δ-BCC"]],
    "Pr": [[0, "α-DHCP"], [1068, "β-BCC"]],
    "Nd": [[0, "α-DHCP"], [1136, "β-BCC"]],
    "Pm": [[0, "α-DHCP"], [1163, "β-BCC"]],
    "Sm": [[0, "α-Rhom"], [1007, "β-HCP"], [1195, "γ-BCC"]],
    "Gd": [[0, "α-HCP"], [1508, "β-BCC"]],
    "Tb": [[0, "α-HCP"], [1562, "β-BCC"]],
    "Dy": [[0, "α-HCP"], [1654, "β-BCC"]],
    "Yb": [[0, "α-HCP"], [270, "β-FCC"], [1068, "γ-BCC"]],
    "Hf": [[0, "α-HCP"], [2016, "β-BCC"]],
    "Tl": [[0, "α-HCP"], [503, "β-BCC"]],
    "Po": [[0, "α-SC"], [309, "β-Rhom"]],
    "Th": [[0, "α-FCC"], [1633, "β-BCC"]],
    "Pa": [[0, "α-Tet"], [1443, "β-BCC"]],
    "U":  [[0, "α-Ortho"], [942, "β-Tet"], [1049, "γ-BCC"]],
    "Np": [[0, "α-Ortho"], [553, "β-Tet"], [849, "γ-BCC"]],
    "Pu": [[0, "α-Mono"], [395, "β-Mono"], [480, "γ-Ortho"], [588, "δ-FCC"], [730, "δ'-Tet"], [752, "ε-BCC"]],
    "Am": [[0, "α-DHCP"], [1042, "β-FCC"], [1350, "γ-BCC"]],
}

# NIST X-ray Extended Energies (keV): (K_beta1, K_edge, L3_edge) — Deslattes et al. (2003) / LBNL X-Ray Data Booklet
_XRAY_LINES_EXT: Dict[str, Tuple[Optional[float], Optional[float], Optional[float]]] = {
    "Li": (None, 0.055, None), "Be": (None, 0.112, None), "B": (None, 0.188, None),
    "C": (None, 0.284, None), "N": (None, 0.410, None), "O": (None, 0.543, None),
    "F": (None, 0.697, None), "Ne": (None, 0.870, None), "Na": (1.071, 1.071, 0.031),
    "Mg": (1.302, 1.303, 0.050), "Al": (1.557, 1.560, 0.073), "Si": (1.836, 1.839, 0.099),
    "P": (2.139, 2.146, 0.135), "S": (2.464, 2.472, 0.163), "Cl": (2.816, 2.822, 0.200),
    "Ar": (3.190, 3.206, 0.248), "K": (3.590, 3.608, 0.295), "Ca": (4.013, 4.039, 0.346),
    "Sc": (4.461, 4.493, 0.399), "Ti": (4.932, 4.966, 0.454), "V": (5.427, 5.465, 0.512),
    "Cr": (5.947, 5.989, 0.574), "Mn": (6.490, 6.539, 0.639), "Fe": (7.058, 7.112, 0.707),
    "Co": (7.649, 7.709, 0.778), "Ni": (8.265, 8.333, 0.853), "Cu": (8.905, 8.979, 0.933),
    "Zn": (9.572, 9.659, 1.022), "Ga": (10.264, 10.367, 1.117), "Ge": (10.982, 11.103, 1.217),
    "As": (11.726, 11.867, 1.324), "Se": (12.496, 12.658, 1.434), "Br": (13.291, 13.474, 1.550),
    "Kr": (14.112, 14.327, 1.678), "Rb": (14.961, 15.200, 1.804), "Sr": (15.836, 16.105, 1.940),
    "Y": (16.738, 17.038, 2.080), "Zr": (17.668, 17.998, 2.223), "Nb": (18.623, 18.986, 2.371),
    "Mo": (19.608, 20.000, 2.520), "Tc": (20.619, 21.044, 2.677), "Ru": (21.657, 22.117, 2.838),
    "Rh": (22.724, 23.220, 3.004), "Pd": (23.819, 24.350, 3.173), "Ag": (24.942, 25.514, 3.351),
    "Cd": (26.096, 26.711, 3.538), "In": (27.276, 27.940, 3.730), "Sn": (28.486, 29.200, 3.929),
    "Sb": (29.726, 30.491, 4.132), "Te": (30.996, 31.814, 4.341), "I": (32.295, 33.169, 4.557),
    "Xe": (33.624, 34.561, 4.782), "Cs": (34.987, 35.985, 5.012), "Ba": (36.378, 37.441, 5.247),
    "La": (37.801, 38.925, 5.483), "Ce": (39.257, 40.443, 5.723), "Pr": (40.748, 41.991, 5.964),
    "Nd": (42.271, 43.569, 6.208), "Pm": (43.826, 45.184, 6.459), "Sm": (45.413, 46.834, 6.716),
    "Eu": (47.038, 48.519, 6.977), "Gd": (48.697, 50.239, 7.243), "Tb": (50.382, 51.996, 7.514),
    "Dy": (52.119, 53.789, 7.790), "Ho": (53.877, 55.618, 8.071), "Er": (55.681, 57.486, 8.358),
    "Tm": (57.517, 59.390, 8.648), "Yb": (59.374, 61.332, 8.944), "Lu": (61.283, 63.314, 9.244),
    "Hf": (63.234, 65.351, 9.561), "Ta": (65.223, 67.416, 9.881), "W": (67.244, 69.525, 10.207),
    "Re": (69.310, 71.676, 10.535), "Os": (71.413, 73.871, 10.871), "Ir": (73.561, 76.111, 11.215),
    "Pt": (75.748, 78.395, 11.564), "Au": (77.984, 80.725, 11.919), "Hg": (80.253, 83.102, 12.284),
    "Tl": (82.576, 85.530, 12.658), "Pb": (84.936, 88.005, 13.035), "Bi": (87.343, 90.524, 13.419),
    "Po": (89.800, 93.105, 13.814), "At": (92.300, 95.730, 14.214), "Rn": (94.870, 98.404, 14.619),
    "Fr": (97.470, 101.137, 15.031), "Ra": (100.130, 103.922, 15.444), "Ac": (102.850, 106.755, 15.871),
    "Th": (105.609, 109.651, 16.300), "Pa": (108.427, 112.601, 16.733), "U": (111.300, 115.606, 17.166),
    "Np": (114.234, 118.678, 17.610), "Pu": (117.228, 121.818, 18.057), "Am": (120.280, 125.027, 18.504),
}

# Thermal Neutron Scattering Lengths & Incoherent Cross-Sections: (b_coh_fm, xs_inc_b) — Sears (1992) / NIST NCNR
_NEUTRON_SCATTERING: Dict[str, Tuple[float, float]] = {
    "H": (-3.739, 80.27), "He": (3.26, 0.0), "Li": (-1.90, 0.92), "Be": (7.79, 0.002),
    "B": (5.30, 1.70), "C": (6.646, 0.001), "N": (9.36, 0.50), "O": (5.803, 0.0),
    "F": (5.654, 0.001), "Ne": (4.566, 0.008), "Na": (3.63, 1.62), "Mg": (5.375, 0.08),
    "Al": (3.449, 0.008), "Si": (4.149, 0.004), "P": (5.13, 0.005), "S": (2.847, 0.007),
    "Cl": (9.577, 5.3), "Ar": (1.909, 0.225), "K": (3.67, 0.27), "Ca": (4.70, 0.05),
    "Sc": (12.29, 4.5), "Ti": (-3.438, 2.87), "V": (-0.382, 5.08), "Cr": (3.635, 1.83),
    "Mn": (-3.73, 0.4), "Fe": (9.45, 0.4), "Co": (2.49, 4.8), "Ni": (10.3, 5.2),
    "Cu": (7.718, 0.55), "Zn": (5.68, 0.077), "Ga": (7.288, 0.16), "Ge": (8.185, 0.18),
    "As": (6.58, 0.06), "Se": (7.97, 0.32), "Br": (6.795, 0.1), "Kr": (7.81, 0.01),
    "Rb": (7.09, 0.5), "Sr": (7.02, 0.06), "Y": (7.75, 0.15), "Zr": (7.16, 0.02),
    "Nb": (7.054, 0.002), "Mo": (6.715, 0.04), "Tc": (6.8, 0.0), "Ru": (7.03, 0.4),
    "Rh": (5.88, 0.3), "Pd": (5.91, 0.093), "Ag": (5.922, 0.58), "Cd": (4.87, 3.46),
    "In": (4.065, 0.54), "Sn": (6.225, 0.022), "Sb": (5.57, 0.007), "Te": (5.80, 0.09),
    "I": (5.28, 0.31), "Xe": (4.92, 0.0), "Cs": (5.42, 0.21), "Ba": (5.07, 0.15),
    "La": (8.24, 1.13), "Ce": (4.84, 0.001), "Pr": (4.58, 0.015), "Nd": (7.69, 9.2),
    "Sm": (0.80, 5.0), "Eu": (7.22, 2.5), "Gd": (6.5, 151.0), "Tb": (7.38, 0.004),
    "Dy": (16.9, 54.4), "Ho": (8.01, 0.36), "Er": (7.79, 1.1), "Tm": (7.07, 0.1),
    "Yb": (12.43, 4.0), "Lu": (7.21, 0.7), "Hf": (7.77, 2.6), "Ta": (6.91, 0.01),
    "W": (4.86, 1.63), "Re": (9.2, 0.9), "Os": (10.7, 0.3), "Ir": (10.6, 0.0),
    "Pt": (9.60, 0.13), "Au": (7.63, 0.43), "Hg": (12.69, 6.6), "Tl": (8.776, 0.21),
    "Pb": (9.405, 0.003), "Bi": (8.532, 0.008), "Th": (10.31, 0.0), "U": (8.417, 0.005),
}

# Quantitative NMR Parameters matching PeriLens's exact stored nmr_isotope:
# (gamma_div_2pi_MHz_T, receptivity_Dc_vs_13C, quadrupole_moment_fm2_or_None) — Harris et al. (2001/2008) IUPAC; Pyykkö (2018)
_NMR_PARAMS: Dict[str, Tuple[float, float, Optional[float]]] = {
    "H": (42.577, 5870.0, None), "He": (-32.434, 0.0034, None), "Li": (16.548, 1540.0, -4.01),
    "Be": (-5.983, 81.9, 5.29), "B": (13.663, 783.0, 4.06), "C": (10.708, 1.00, None),
    "N": (-4.317, 0.022, None), "O": (-5.774, 0.063, -2.56), "F": (40.078, 4900.0, None),
    "Ne": (-3.363, 0.039, 10.2), "Na": (11.269, 545.0, 10.4), "Mg": (-2.608, 1.58, 19.9),
    "Al": (11.103, 1220.0, 14.7), "Si": (-8.465, 2.16, None), "P": (17.251, 391.0, None),
    "S": (3.272, 0.101, -6.78), "Cl": (4.177, 21.0, -8.17), "K": (1.989, 2.80, 5.85),
    "Ca": (-2.869, 0.051, -4.08), "Sc": (10.359, 1780.0, -22.0), "Ti": (-2.404, 0.92, 30.2),
    "V": (11.213, 2240.0, -5.2), "Cr": (-2.412, 0.506, -15.0), "Mn": (10.576, 1050.0, 33.0),
    "Fe": (1.382, 0.0042, None), "Co": (10.077, 1630.0, 42.0), "Ni": (-3.811, 0.24, 16.2),
    "Cu": (11.319, 382.0, -22.0), "Zn": (2.669, 0.685, 12.2), "Ga": (10.248, 246.0, 17.1),
    "Ge": (-1.490, 0.642, -19.6), "As": (7.315, 149.0, 31.4), "Se": (8.157, 3.15, None),
    "Br": (10.704, 236.0, 31.3), "Kr": (-1.644, 1.28, 25.9), "Rb": (4.125, 45.2, 27.6),
    "Sr": (-1.852, 1.11, 30.5), "Y": (-2.095, 0.70, None), "Zr": (-3.975, 6.26, -17.6),
    "Nb": (10.452, 2870.0, -32.0), "Mo": (-2.787, 3.04, -2.2), "Ru": (-2.194, 1.60, 45.7),
    "Rh": (-1.348, 0.186, None), "Pd": (-1.958, 1.48, 66.0), "Ag": (-1.733, 0.205, None),
    "Cd": (-9.069, 7.27, None), "In": (9.386, 1960.0, 77.0), "Sn": (-15.966, 26.6, None),
    "Sb": (10.255, 540.0, -54.3), "Te": (-13.545, 13.4, None), "I": (8.578, 560.0, -69.6),
    "Xe": (-11.860, 33.6, None), "Cs": (5.623, 284.0, -0.34), "Ba": (4.763, 4.60, 24.5),
    "La": (6.061, 356.0, 20.0), "Pr": (13.036, 1730.0, -7.7), "Nd": (-2.319, 2.42, -61.0),
    "Sm": (-1.775, 1.32, -25.9), "Eu": (4.675, 47.0, 241.0), "Gd": (-1.720, 0.50, 135.0),
    "Tb": (10.23, 405.0, 143.0), "Dy": (2.059, 1.64, 465.0), "Ho": (9.088, 1200.0, 358.0),
    "Er": (-1.228, 0.675, 357.0), "Tm": (-3.531, 3.34, None), "Yb": (-7.526, 4.64, None),
    "Lu": (4.862, 179.0, 349.0), "Hf": (1.728, 1.52, 336.0), "Ta": (5.143, 220.0, 317.0),
    "W": (1.796, 0.063, None), "Re": (9.683, 513.0, 207.0), "Os": (0.986, 0.0015, None),
    "Ir": (0.813, 0.123, 75.1), "Pt": (9.292, 20.7, None), "Au": (0.741, 0.16, 54.7),
    "Hg": (7.712, 5.79, None), "Tl": (24.732, 830.0, None), "Pb": (8.882, 11.9, None),
    "Bi": (6.963, 848.0, -42.0), "Pa": (10.2, 2.0, -172.0), "U": (-0.784, 0.005, 494.0),
}

# Atomic Emission Persistent Lines & Flame/Discharge Color (NIST ASD; Sansonetti & Martin 2005)
# Each int packs round(lambda_nm * 10) * 10 + rel_int (1..9), 5 lines per element
_EMISSION_LINES: Dict[str, Tuple[List[int], Optional[str]]] = {
    "H":  ([65639, 48617, 43405, 41023, 39701], "Violet-Pink"),
    "He": ([58769, 66786, 50165, 44715, 70654], "Peach-Gold"),
    "Li": ([67089, 61045, 46033, 32334, 81263], "Crimson"),
    "Be": ([23499, 31308, 45735, 33214, 26514], None),
    "B":  ([24989, 20896, 20885, 51804, 54764], "Green"),
    "C":  ([24799, 19318, 42675, 50524, 65884], "Blue-White"),
    "N":  ([74689, 74427, 49354, 57523, 86806], "Violet"),
    "O":  ([77729, 84468, 61585, 43683, 53303], "Blue-Green"),
    "F":  ([68569, 69027, 73986, 62404, 77554], "Pale Red"),
    "Ne": ([64029, 58528, 61437, 65067, 70326], "Red-Orange"),
    "Na": ([58909, 58968, 56883, 61612, 33024], "Yellow-Orange"),
    "Mg": ([28529, 51847, 51736, 38386, 27968], "Bright White"),
    "Al": ([39629, 39448, 30937, 30826, 25754], None),
    "Si": ([28829, 25168, 39066, 25075, 63474], None),
    "P":  ([21369, 25367, 25536, 54263, 60243], "Pale Green"),
    "S":  ([46956, 54545, 56404, 41634, 67573], "Blue"),
    "Cl": ([47956, 48105, 48195, 72574, 83767], "Pale Green"),
    "Ar": ([81159, 76358, 41597, 42016, 69656], "Lavender"),
    "K":  ([76659, 76998, 40446, 40475, 58022], "Lilac"),
    "Ca": ([42279, 39348, 39687, 61625, 64394], "Brick Red"),
    "Sc": ([39129, 40207, 40247, 36148, 53564], None),
    "Ti": ([36549, 49827, 49916, 33498, 45335], "Silver-White"),
    "V":  ([43799, 43857, 43906, 31858, 41125], "Yellow-Green"),
    "Cr": ([42549, 42758, 42907, 52086, 35797], "Yellow-Green"),
    "Mn": ([40319, 40338, 40347, 25768, 47545], "Yellow-Green"),
    "Fe": ([37209, 35818, 40467, 43846, 52705], "Gold Sparks"),
    "Co": ([34549, 35028, 34057, 39956, 41215], "Blue-White"),
    "Ni": ([34159, 35258, 36197, 54775, 50814], "Silver"),
    "Cu": ([32489, 32748, 51067, 52187, 57825], "Blue-Green"),
    "Zn": ([21399, 48118, 47227, 63626, 33457], "Blue-Green"),
    "Ga": ([41729, 40338, 29447, 28746, 63973], "Violet"),
    "Ge": ([26519, 30398, 27107, 42275, 46864], "Blue"),
    "As": ([22889, 23508, 19377, 27806, 28605], "Blue"),
    "Se": ([19619, 20408, 20637, 47314, 52283], "Blue"),
    "Br": ([44787, 47056, 47866, 48175, 63514], "Green-Blue"),
    "Kr": ([58719, 55708, 43197, 42746, 76028], "White-Violet"),
    "Rb": ([78009, 79488, 42027, 42166, 62983], "Red-Violet"),
    "Sr": ([46079, 40788, 42167, 49624, 64084], "Scarlet"),
    "Y":  ([41029, 40778, 37108, 41286, 43756], "Crimson"),
    "Zr": ([36019, 46887, 47106, 34388, 61274], None),
    "Nb": ([40599, 40808, 41017, 30947, 41246], None),
    "Mo": ([37989, 38648, 39037, 55066, 55336], "Yellow-Green"),
    "Ru": ([34999, 37288, 37997, 45555, 47094], None),
    "Rh": ([34359, 36928, 33977, 43756, 42114], None),
    "Pd": ([34059, 36358, 36107, 42135, 32437], None),
    "Ag": ([32819, 33838, 52096, 54656, 40554], "Blue-Green"),
    "Cd": ([22889, 50868, 48007, 64387, 46786], "Blue-Green"),
    "In": ([45119, 41028, 32567, 30396, 68473], "Indigo"),
    "Sn": ([28409, 31758, 32627, 45255, 24307], "Blue-White"),
    "Sb": ([25989, 25298, 23117, 32686, 40344], "Pale Green"),
    "Te": ([21439, 23868, 22597, 27705, 51343], "Pale Green"),
    "I":  ([20629, 51195, 54655, 62134, 59504], "Violet"),
    "Xe": ([46719, 46248, 45017, 47346, 82328], "Blue"),
    "Cs": ([85219, 45558, 45937, 89438, 69734], "Blue-Violet"),
    "Ba": ([55369, 45548, 49347, 61426, 64975], "Apple Green"),
    "La": ([55017, 40878, 39499, 62495, 49216], None),
    "Ce": ([41878, 41387, 56995, 44606, 52745], "Yellow"),
    "Pr": ([49518, 41807, 42257, 41436, 51105], "Green"),
    "Nd": ([43049, 40128, 49257, 49596, 53195], None),
    "Sm": ([42979, 44248, 44347, 38857, 47606], None),
    "Eu": ([45949, 46278, 46627, 38208, 60184], "Red"),
    "Gd": ([42268, 36469, 34227, 50155, 51034], None),
    "Tb": ([43269, 43198, 35098, 43387, 53405], None),
    "Dy": ([42129, 40468, 41877, 35327, 59744], None),
    "Ho": ([41049, 40548, 41637, 34568, 59834], None),
    "Er": ([40089, 38638, 41517, 33738, 58274], None),
    "Tm": ([37189, 40948, 41067, 41886, 56314], None),
    "Yb": ([39889, 36948, 55567, 32897, 64894], "Green"),
    "Lu": ([33598, 45198, 26159, 54035, 62224], None),
    "Hf": ([28669, 30738, 27737, 40935, 55524], None),
    "Ta": ([27159, 30138, 26367, 54034, 48133], None),
    "W":  ([40099, 42957, 40747, 25518, 43026], "Green"),
    "Re": ([34609, 34658, 48897, 52766, 34257], "Green"),
    "Os": ([29099, 30598, 22567, 44206, 42615], None),
    "Ir": ([25449, 26408, 32217, 28506, 35145], None),
    "Pt": ([26599, 30658, 29987, 30436, 44424], None),
    "Au": ([24289, 26768, 31237, 47935, 58374], None),
    "Hg": ([54619, 43588, 25379, 57707, 57917], "Blue-Violet"),
    "Tl": ([53509, 37768, 35197, 27687, 65503], "Pure Green"),
    "Pb": ([40589, 28338, 22047, 36846, 36406], "Blue-White"),
    "Bi": ([30689, 28988, 22317, 47236, 30256], "Azure Blue"),
    "Po": ([24509, 25588, 30037, 41706, 44935], None),
    "Ra": ([48269, 38148, 46827, 71415, 64464], "Crimson"),
    "Th": ([40199, 28378, 37417, 43826, 49205], None),
    "U":  ([38599, 36708, 35857, 40906, 59155], "Green-Yellow"),
}

# Nuclear Binding Energy per Nucleon B/A (MeV/nucleon) for dominant/longest-lived isotope — AME2020 (Wang et al. 2021)
_NUCLEAR_BINDING_ENERGY: Dict[str, float] = {
    "H": 0.000, "He": 7.074, "Li": 5.606, "Be": 6.463, "B": 6.928, "C": 7.680,
    "N": 7.476, "O": 7.976, "F": 7.779, "Ne": 8.032, "Na": 8.111, "Mg": 8.261,
    "Al": 8.332, "Si": 8.448, "P": 8.481, "S": 8.493, "Cl": 8.520, "Ar": 8.595,
    "K": 8.557, "Ca": 8.551, "Sc": 8.619, "Ti": 8.711, "V": 8.742, "Cr": 8.776,
    "Mn": 8.765, "Fe": 8.790, "Co": 8.768, "Ni": 8.781, "Cu": 8.752, "Zn": 8.736,
    "Ga": 8.725, "Ge": 8.700, "As": 8.701, "Se": 8.702, "Br": 8.696, "Kr": 8.718,
    "Rb": 8.697, "Sr": 8.733, "Y": 8.714, "Zr": 8.710, "Nb": 8.664, "Mo": 8.662,
    "Tc": 8.616, "Ru": 8.587, "Rh": 8.584, "Pd": 8.580, "Ag": 8.579, "Cd": 8.571,
    "In": 8.517, "Sn": 8.504, "Sb": 8.496, "Te": 8.463, "I": 8.445, "Xe": 8.419,
    "Cs": 8.410, "Ba": 8.394, "La": 8.378, "Ce": 8.376, "Pr": 8.354, "Nd": 8.336,
    "Pm": 8.308, "Sm": 8.299, "Eu": 8.268, "Gd": 8.252, "Tb": 8.235, "Dy": 8.218,
    "Ho": 8.202, "Er": 8.191, "Tm": 8.170, "Yb": 8.151, "Lu": 8.126, "Hf": 8.111,
    "Ta": 8.091, "W": 8.081, "Re": 8.059, "Os": 8.046, "Ir": 8.027, "Pt": 8.015,
    "Au": 7.916, "Hg": 7.901, "Tl": 7.882, "Pb": 7.867, "Bi": 7.848, "Po": 7.834,
    "At": 7.807, "Rn": 7.694, "Fr": 7.674, "Ra": 7.662, "Ac": 7.651, "Th": 7.615,
    "Pa": 7.615, "U": 7.570, "Np": 7.561, "Pu": 7.530, "Am": 7.508, "Cm": 7.479,
    "Bk": 7.460, "Cf": 7.434, "Es": 7.402, "Fm": 7.369, "Md": 7.339, "No": 7.314,
    "Lr": 7.285, "Rf": 7.258, "Db": 7.234, "Sg": 7.213, "Bh": 7.194, "Hs": 7.185,
    "Mt": 7.163, "Ds": 7.152, "Rg": 7.136, "Cn": 7.129, "Nh": 7.120, "Fl": 7.118,
    "Mc": 7.115, "Lv": 7.110, "Ts": 7.110, "Og": 7.113,
}

# Goldschmidt Geochemical Classification (Goldschmidt 1937; White 2013 Geochemistry)
_GOLDSCHMIDT_CLASS: Dict[str, str] = {
    "H": "Atmophile", "He": "Atmophile", "C": "Atmophile", "N": "Atmophile",
    "Ne": "Atmophile", "Ar": "Atmophile", "Kr": "Atmophile", "Xe": "Atmophile", "Rn": "Atmophile",
    "Li": "Lithophile", "Be": "Lithophile", "B": "Lithophile", "O": "Lithophile", "F": "Lithophile",
    "Na": "Lithophile", "Mg": "Lithophile", "Al": "Lithophile", "Si": "Lithophile", "P": "Lithophile",
    "Cl": "Lithophile", "K": "Lithophile", "Ca": "Lithophile", "Sc": "Lithophile", "Ti": "Lithophile",
    "V": "Lithophile", "Cr": "Lithophile", "Mn": "Lithophile", "Br": "Lithophile", "Rb": "Lithophile",
    "Sr": "Lithophile", "Y": "Lithophile", "Zr": "Lithophile", "Nb": "Lithophile", "I": "Lithophile",
    "Cs": "Lithophile", "Ba": "Lithophile", "La": "Lithophile", "Ce": "Lithophile", "Pr": "Lithophile",
    "Nd": "Lithophile", "Sm": "Lithophile", "Eu": "Lithophile", "Gd": "Lithophile", "Tb": "Lithophile",
    "Dy": "Lithophile", "Ho": "Lithophile", "Er": "Lithophile", "Tm": "Lithophile", "Yb": "Lithophile",
    "Lu": "Lithophile", "Hf": "Lithophile", "Ta": "Lithophile", "W": "Lithophile", "Ra": "Lithophile",
    "Th": "Lithophile", "U": "Lithophile",
    "Fe": "Siderophile", "Co": "Siderophile", "Ni": "Siderophile", "Mo": "Siderophile",
    "Ru": "Siderophile", "Rh": "Siderophile", "Pd": "Siderophile", "Re": "Siderophile",
    "Os": "Siderophile", "Ir": "Siderophile", "Pt": "Siderophile", "Au": "Siderophile",
    "S": "Chalcophile", "Cu": "Chalcophile", "Zn": "Chalcophile", "Ga": "Chalcophile",
    "Ge": "Chalcophile", "As": "Chalcophile", "Se": "Chalcophile", "Ag": "Chalcophile",
    "Cd": "Chalcophile", "In": "Chalcophile", "Sn": "Chalcophile", "Sb": "Chalcophile",
    "Te": "Chalcophile", "Hg": "Chalcophile", "Tl": "Chalcophile", "Pb": "Chalcophile", "Bi": "Chalcophile",
}

# Bulk Silicate Earth (Primitive Mantle) Abundance (mg/kg; McDonough & Sun 1995 Chem. Geol. 120, 223)
_ABUNDANCE_MANTLE: Dict[str, float] = {
    "H": 100, "Li": 1.6, "Be": 0.068, "B": 0.30, "C": 120, "N": 2.0, "O": 440000, "F": 25,
    "Na": 2670, "Mg": 228000, "Al": 23500, "Si": 210000, "P": 90, "S": 250, "Cl": 17,
    "K": 240, "Ca": 25300, "Sc": 16.2, "Ti": 1205, "V": 82, "Cr": 2625, "Mn": 1045,
    "Fe": 62600, "Co": 105, "Ni": 1960, "Cu": 30, "Zn": 55, "Ga": 4.0, "Ge": 1.1,
    "As": 0.05, "Se": 0.075, "Br": 0.05, "Rb": 0.60, "Sr": 19.9, "Y": 4.3, "Zr": 10.5,
    "Nb": 0.658, "Mo": 0.05, "Ru": 0.005, "Rh": 0.0009, "Pd": 0.0039, "Ag": 0.008,
    "Cd": 0.04, "In": 0.011, "Sn": 0.13, "Sb": 0.0055, "Te": 0.012, "I": 0.01, "Cs": 0.021,
    "Ba": 6.6, "La": 0.648, "Ce": 1.675, "Pr": 0.254, "Nd": 1.25, "Sm": 0.406, "Eu": 0.154,
    "Gd": 0.544, "Tb": 0.099, "Dy": 0.674, "Ho": 0.149, "Er": 0.438, "Tm": 0.068,
    "Yb": 0.441, "Lu": 0.0675, "Hf": 0.283, "Ta": 0.037, "W": 0.029, "Re": 0.00028,
    "Os": 0.0034, "Ir": 0.0032, "Pt": 0.0071, "Au": 0.001, "Hg": 0.01, "Tl": 0.0035,
    "Pb": 0.15, "Bi": 0.0025, "Th": 0.0795, "U": 0.0203,
}

# CI Chondrite Meteorite Abundance (mg/kg; Lodders 2021 Space Sci. Rev. 217, 44)
_ABUNDANCE_METEORITE: Dict[str, float] = {
    "H": 20200, "He": 0.009, "Li": 1.49, "Be": 0.022, "B": 0.78, "C": 34800, "N": 2950,
    "O": 465000, "F": 60.0, "Na": 5100, "Mg": 95800, "Al": 8450, "Si": 107000, "P": 968,
    "S": 53500, "Cl": 700, "K": 544, "Ca": 9220, "Sc": 5.9, "Ti": 447, "V": 54.3,
    "Cr": 2650, "Mn": 1930, "Fe": 185000, "Co": 513, "Ni": 10900, "Cu": 131, "Zn": 312,
    "Ga": 9.6, "Ge": 32.6, "As": 1.74, "Se": 20.3, "Br": 3.57, "Rb": 2.31, "Sr": 7.8,
    "Y": 1.56, "Zr": 3.62, "Nb": 0.279, "Mo": 0.96, "Ru": 0.683, "Rh": 0.134, "Pd": 0.56,
    "Ag": 0.20, "Cd": 0.675, "In": 0.078, "Sn": 1.65, "Sb": 0.145, "Te": 2.32, "I": 0.53,
    "Cs": 0.188, "Ba": 2.41, "La": 0.237, "Ce": 0.613, "Pr": 0.0928, "Nd": 0.457,
    "Sm": 0.148, "Eu": 0.0563, "Gd": 0.199, "Tb": 0.0361, "Dy": 0.246, "Ho": 0.0546,
    "Er": 0.160, "Tm": 0.0247, "Yb": 0.161, "Lu": 0.0246, "Hf": 0.103, "Ta": 0.015,
    "W": 0.093, "Re": 0.039, "Os": 0.493, "Ir": 0.469, "Pt": 0.925, "Au": 0.148,
    "Hg": 0.35, "Tl": 0.142, "Pb": 2.62, "Bi": 0.11, "Th": 0.0298, "U": 0.0081,
}

# Ocean Residence Time (yr) & Water-Column Profile — Bruland & Lohan (2003); Nozaki (1997)
_OCEAN_RESIDENCE: Dict[str, Tuple[float, str]] = {
    "H": 3.2e8, "Li": 1.6e6, "Be": 1.0e3, "B": 1.3e7, "C": 1.0e5, "N": 2.0e3,
    "O": 3.2e8, "F": 5.2e5, "Na": 6.8e7, "Mg": 1.2e7, "Al": 1.0e2, "Si": 2.0e4,
    "P": 6.9e4, "S": 1.0e7, "Cl": 1.0e8, "K": 1.1e7, "Ca": 1.0e6, "Sc": 5.0e3,
    "Ti": 2.0e1, "V": 5.0e4, "Cr": 1.5e4, "Mn": 6.0e1, "Fe": 1.0e1, "Co": 3.0e2,
    "Ni": 1.0e4, "Cu": 5.0e3, "Zn": 2.0e3, "Ga": 1.0e2, "Ge": 7.0e3, "As": 6.0e4,
    "Se": 2.0e4, "Br": 1.0e8, "Rb": 2.7e6, "Sr": 5.0e6, "Y": 5.0e2, "Zr": 1.0e2,
    "Nb": 5.0e1, "Mo": 8.0e5, "Pd": 3.0e4, "Ag": 5.0e3, "Cd": 5.0e4, "In": 2.0e1,
    "Sn": 3.0e1, "Sb": 3.0e4, "I": 3.0e5, "Cs": 6.0e5, "Ba": 1.0e4, "La": 5.0e2,
    "Ce": 8.0e1, "Pr": 5.0e2, "Nd": 4.0e2, "Sm": 4.0e2, "Eu": 4.0e2, "Gd": 5.0e2,
    "Tb": 5.0e2, "Dy": 6.0e2, "Ho": 7.0e2, "Er": 8.0e2, "Tm": 9.0e2, "Yb": 1.0e3,
    "Lu": 1.2e3, "Hf": 2.0e1, "Ta": 2.0e1, "W": 1.0e5, "Re": 7.5e5, "Pt": 5.0e4,
    "Au": 1.0e3, "Hg": 3.5e2, "Tl": 1.0e5, "Pb": 5.0e1, "Bi": 5.0e0, "Th": 2.0e-1,
    "U": 4.0e5,
}
_OCEAN_PROFILE: Dict[str, str] = {
    "Li": "Conservative", "B": "Conservative", "F": "Conservative", "Na": "Conservative",
    "Mg": "Conservative", "S": "Conservative", "Cl": "Conservative", "K": "Conservative",
    "Ca": "Conservative", "Br": "Conservative", "Rb": "Conservative", "Sr": "Conservative",
    "Mo": "Conservative", "Sb": "Conservative", "Cs": "Conservative", "W": "Conservative",
    "Re": "Conservative", "Tl": "Conservative", "U": "Conservative",
    "C": "Nutrient-Type", "N": "Nutrient-Type", "Si": "Nutrient-Type", "P": "Nutrient-Type",
    "Sc": "Nutrient-Type", "Ti": "Scavenged", "Cr": "Nutrient-Type", "Ni": "Nutrient-Type",
    "Cu": "Nutrient-Type", "Zn": "Nutrient-Type", "Ge": "Nutrient-Type", "As": "Nutrient-Type",
    "Se": "Nutrient-Type", "Y": "Nutrient-Type", "Pd": "Nutrient-Type", "Ag": "Nutrient-Type",
    "Cd": "Nutrient-Type", "I": "Nutrient-Type", "Ba": "Nutrient-Type", "Pt": "Nutrient-Type",
    "La": "Nutrient-Type", "Pr": "Nutrient-Type", "Nd": "Nutrient-Type", "Sm": "Nutrient-Type",
    "Eu": "Nutrient-Type", "Gd": "Nutrient-Type", "Tb": "Nutrient-Type", "Dy": "Nutrient-Type",
    "Ho": "Nutrient-Type", "Er": "Nutrient-Type", "Tm": "Nutrient-Type", "Yb": "Nutrient-Type",
    "Lu": "Nutrient-Type",
    "Be": "Scavenged", "Al": "Scavenged", "Mn": "Scavenged", "Fe": "Scavenged",
    "Co": "Scavenged", "Ga": "Scavenged", "Zr": "Scavenged", "Nb": "Scavenged",
    "In": "Scavenged", "Sn": "Scavenged", "Ce": "Redox-Sensitive", "Hf": "Scavenged",
    "Ta": "Scavenged", "Au": "Scavenged", "Hg": "Scavenged", "Pb": "Scavenged",
    "Bi": "Scavenged", "Th": "Scavenged", "V": "Redox-Sensitive",
}

# Dietary Reference Intake (Adult Male 19-50 yr, mg/day): (RDA_or_AI, Total_Food_UL) — NASEM/IOM 1997-2019
# Note: Mg has NO total-food UL (350 mg/d applies strictly to supplemental Mg) — keep UL None to avoid inverted ratio
_DIETARY_INTAKE: Dict[str, Tuple[Optional[float], Optional[float]]] = {
    "Ca": (1000.0, 2500.0), "Cl": (2300.0, 3600.0), "Cr": (0.035, None),
    "Cu": (0.9, 10.0), "F": (4.0, 10.0), "Fe": (8.0, 45.0),
    "I": (0.15, 1.1), "K": (3400.0, None), "Mg": (420.0, None),
    "Mn": (2.3, 11.0), "Mo": (0.045, 2.0), "Na": (1500.0, 2300.0),
    "P": (700.0, 4000.0), "Se": (0.055, 0.4), "Zn": (11.0, 40.0),
    "B": (None, 20.0), "Ni": (None, 1.0), "V": (None, 1.8),
}

# Clinical & Medical Role: (modality, key_isotope_or_agent) — IAEA 2024; WHO 2023; Barry & Sadler 2013
_MEDICAL_USE: Dict[str, Tuple[str, str]] = {
    "C":  ("Diagnostic Imaging", "¹¹C-choline (PET)"),
    "N":  ("Diagnostic Imaging", "¹³N-NH₃ (PET)"),
    "O":  ("Diagnostic Imaging", "¹⁵O-H₂O (PET)"),
    "F":  ("Diagnostic Imaging", "¹⁸F-FDG (PET)"),
    "Cr": ("Biomaterial / Implant", "Co-Cr alloys"),
    "Co": ("Radiotherapy", "⁶⁰Co (EBRT)"),
    "Ni": ("Biomaterial / Implant", "Nitinol (NiTi)"),
    "Cu": ("Diagnostic Imaging", "⁶⁴Cu-DOTATATE (PET)"),
    "Ga": ("Diagnostic Imaging", "⁶⁸Ga-PSMA (PET)"),
    "Ge": ("Diagnostic Imaging", "⁶⁸Ge/⁶⁸Ga generator"),
    "Rb": ("Diagnostic Imaging", "⁸²Rb (PET perfusion)"),
    "Sr": ("Radiotherapy", "⁸⁹Sr (bone pain)"),
    "Y":  ("Radiotherapy", "⁹⁰Y microspheres"),
    "Zr": ("Diagnostic Imaging", "⁸⁹Zr immuno-PET"),
    "Mo": ("Diagnostic Imaging", "⁹⁹Mo/⁹⁹ᵐTc generator"),
    "Tc": ("Diagnostic Imaging", "⁹⁹ᵐTc (SPECT)"),
    "Pd": ("Radiotherapy", "¹⁰³Pd brachytherapy"),
    "In": ("Diagnostic Imaging", "¹¹¹In (SPECT)"),
    "Sn": ("Diagnostic Imaging", "Sn²⁺ (⁹⁹ᵐTc kit)"),
    "I":  ("Radiotherapy", "¹³¹I (thyroid)"),
    "Xe": ("Diagnostic Imaging", "¹³³Xe (lung)"),
    "Cs": ("Radiotherapy", "¹³¹Cs brachytherapy"),
    "Ba": ("Contrast Agent", "BaSO₄ (X-ray GI)"),
    "Sm": ("Radiotherapy", "¹⁵³Sm-EDTMP"),
    "Gd": ("Contrast Agent", "Gd³⁺ chelates (MRI)"),
    "Tb": ("Radiotherapy", "¹⁶¹Tb (β⁻/Auger)"),
    "Ho": ("Radiotherapy", "¹⁶⁶Ho microspheres"),
    "Yb": ("Diagnostic Imaging", "¹⁶⁹Yb (DTPA)"),
    "Lu": ("Radiotherapy", "¹⁷⁷Lu-DOTATATE"),
    "Ta": ("Biomaterial / Implant", "Porous Ta (ortho)"),
    "Ir": ("Radiotherapy", "¹⁹²Ir (HDR brachy)"),
    "Pt": ("Therapeutic Drug", "Cisplatin / Oxaliplatin"),
    "Au": ("Therapeutic Drug", "Auranofin / ¹⁹⁸Au"),
    "Tl": ("Diagnostic Imaging", "²⁰¹Tl (myocardial)"),
    "Bi": ("Therapeutic Drug", "Bi-subsalicylate / ²¹³Bi"),
    "Ra": ("Radiotherapy", "²²³Ra (α-therapy)"),
    "Ac": ("Radiotherapy", "²²⁵Ac (α-TAT)"),
    "Li": ("Therapeutic Drug", "Li₂CO₃ (bipolar)"),
    "Mg": ("Therapeutic Drug", "MgSO₄ / antacids"),
    "Fe": ("Contrast Agent", "SPION (MRI)"),
    "Zn": ("Therapeutic Drug", "ZnO / ZnSO₄"),
    "As": ("Therapeutic Drug", "As₂O₃ (APL)"),
    "Ag": ("Therapeutic Drug", "Ag-sulfadiazine"),
    "Ti": ("Biomaterial / Implant", "Ti-6Al-4V (implants)"),
    "V":  ("Biomaterial / Implant", "Ti-6Al-4V alloy"),
    "Al": ("Therapeutic Drug", "Al(OH)₃ adjuvant"),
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
        "oxide_character", "hydration_enthalpy", "galvanic_potential",
        "temp_coeff_resistance", "band_gap", "goldschmidt_class",
        "medical_use", "ocean_residence_time", "allotropic_transitions",
        "chemical_hardness", "thermal_transport", "mech_performance",
        "nmr_parameters", "atomic_emission", "nuclear_binding_energy",
        "dietary_intake",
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
        if sym in _THERMAL_COND_OVERRIDE:
            e["thermal_conductivity"] = _THERMAL_COND_OVERRIDE[sym]
        if sym in _ELASTIC_OVERRIDE:
            for ek, ev in _ELASTIC_OVERRIDE[sym].items():
                e[ek] = ev
        if sym in _EA_OVERRIDE:
            if _EA_OVERRIDE[sym] is None:
                e.pop("electron_affinity", None)
            else:
                e["electron_affinity"] = _EA_OVERRIDE[sym]
        if sym in _ABUNDANCE_SEA_OVERRIDE:
            e["abundance_sea"] = _ABUNDANCE_SEA_OVERRIDE[sym]
        if sym in _ABUNDANCE_CRUST_OVERRIDE:
            e["abundance_crust"] = _ABUNDANCE_CRUST_OVERRIDE[sym]
        if sym in _LATTICE_OVERRIDE:
            for lk, lv in _LATTICE_OVERRIDE[sym].items():
                e[lk] = lv
        if sym in _OX_OVERRIDE:
            ocs, omi, oma, ocn = _OX_OVERRIDE[sym]
            e["common_oxidation_states"] = ocs
            e["ox_min"] = omi
            e["ox_max"] = oma
            e["ox_count"] = ocn
        if sym == "He" and e.get("nmr_isotope"):
            e["nmr_isotope"] = "3He (I=1/2, 0.00013%)"
        if sym in _ELEC_COND_FILL and e.get("electrical_conductivity") is None:
            e["electrical_conductivity"] = _ELEC_COND_FILL[sym]
        if sym in _WORK_FUNC_FILL and e.get("work_function") is None:
            e["work_function"] = _WORK_FUNC_FILL[sym]
        if e.get("electrical_conductivity") is not None and float(e["electrical_conductivity"]) > 0:
            e["electrical_resistivity"] = round(1000.0 / float(e["electrical_conductivity"]), 2)
        if sym in _MAGNETIC_TRANSITION_TEMP:
            e["magnetic_transition_temp"] = _MAGNETIC_TRANSITION_TEMP[sym]
        else:
            e.pop("magnetic_transition_temp", None)
        if sym in _ABUNDANCE_AIR:
            e["abundance_air"] = _ABUNDANCE_AIR[sym]
        if sym in _ABUNDANCE_SOIL:
            e["abundance_soil"] = _ABUNDANCE_SOIL[sym]
        if sym in _ABUNDANCE_EARTH:
            e["abundance_earth"] = _ABUNDANCE_EARTH[sym]
        if sym in _ABUNDANCE_CORE:
            e["abundance_core"] = _ABUNDANCE_CORE[sym]
        if sym in _ABUNDANCE_RIVER:
            e["abundance_river"] = _ABUNDANCE_RIVER[sym]
        if sym == "H":
            e["abundance_sun"] = 743800.0
        elif sym == "He":
            e["abundance_sun"] = 242300.0
        elif sym in _SUN_LOG_EPS and e.get("atomic_weight") is not None:
            w_sun = 1e6 * 0.7438 * (float(e["atomic_weight"]) / 1.00794) * (10.0 ** (_SUN_LOG_EPS[sym] - 12.0))
            e["abundance_sun"] = float(f"{w_sun:.4g}")
        if sym in _ABUNDANCE_HUMAN:
            e["abundance_human"] = _ABUNDANCE_HUMAN[sym]
        if sym in _ABUNDANCE_UNIVERSE:
            e["abundance_universe"] = _ABUNDANCE_UNIVERSE[sym]
        if sym in _ABUNDANCE_MANTLE:
            e["abundance_mantle"] = _ABUNDANCE_MANTLE[sym]
        if sym in _ABUNDANCE_METEORITE:
            e["abundance_meteorite"] = _ABUNDANCE_METEORITE[sym]
        if sym in _EN_ALLRED_ROCHOW:
            e["en_allred_rochow"] = _EN_ALLRED_ROCHOW[sym]
        if sym in _OXIDE_CHARACTER:
            e["oxide_character"], e["oxide_highest_character"], e["oxide_formula"] = _OXIDE_CHARACTER[sym]
        if sym in _HYDRATION_ENTHALPY:
            e["hydration_enthalpy"], e["hydration_ion"] = _HYDRATION_ENTHALPY[sym]
        if sym in _GALVANIC_SEAWATER_SCE:
            e["galvanic_potential"] = _GALVANIC_SEAWATER_SCE[sym]
        if sym in _TEMP_COEFF_RESISTANCE:
            e["temp_coeff_resistance"] = _TEMP_COEFF_RESISTANCE[sym]
        if sym in _BAND_GAP:
            e["band_gap"] = _BAND_GAP[sym]
        if sym in _LATTICE_C_OVER_A:
            e["lattice_c_over_a"] = _LATTICE_C_OVER_A[sym]
        if sym in _ALLOTROPES:
            e["allotropes"] = _ALLOTROPES[sym]
        if sym in _XRAY_LINES_EXT:
            kb1, ke, l3e = _XRAY_LINES_EXT[sym]
            if kb1 is not None:
                e["xray_kb1"] = kb1
            if ke is not None:
                e["xray_k_edge"] = ke
            if l3e is not None:
                e["xray_l3_edge"] = l3e
        if sym in _NEUTRON_SCATTERING:
            e["neutron_b_coh"], e["neutron_xs_inc"] = _NEUTRON_SCATTERING[sym]
        if sym in _NMR_PARAMS:
            gam, rec, quad = _NMR_PARAMS[sym]
            e["nmr_gamma"] = gam
            e["nmr_receptivity"] = rec
            if quad is not None:
                e["nmr_quadrupole"] = quad
        if sym in _EMISSION_LINES:
            lines, fcol = _EMISSION_LINES[sym]
            e["emission_lines"] = lines
            if fcol is not None:
                e["flame_color"] = fcol
        if sym in _NUCLEAR_BINDING_ENERGY:
            e["nuclear_binding_energy"] = _NUCLEAR_BINDING_ENERGY[sym]
        if sym in _GOLDSCHMIDT_CLASS:
            e["goldschmidt_class"] = _GOLDSCHMIDT_CLASS[sym]
        if sym in _OCEAN_RESIDENCE:
            e["ocean_residence_time"] = _OCEAN_RESIDENCE[sym]
        if sym in _OCEAN_PROFILE:
            e["ocean_profile"] = _OCEAN_PROFILE[sym]
        if sym in _DIETARY_INTAKE:
            rda, ul = _DIETARY_INTAKE[sym]
            if rda is not None:
                e["dietary_rda"] = rda
            else:
                e.pop("dietary_rda", None)
            if ul is not None:
                e["dietary_ul"] = ul
            else:
                e.pop("dietary_ul", None)
        if sym in _MEDICAL_USE:
            e["medical_role"], e["medical_agent"] = _MEDICAL_USE[sym]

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
        else:
            e.pop("exposure_limit_mg_m3", None)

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
        if di and e.get("dominant_isotope_abundance") is None:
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
            "unit": "mg/kg",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Oceanic Abundance (mg/kg)",
            "type": "numeric",
            "signed": False,
            "decimals": 3,
            "default_cmap": "YlGnBu",
            "count": sum(1 for e in elements if e.get("abundance_sea") is not None),
        },
        {
            "key": "oxide_character",
            "short": "Oxide Acid-Base Character",
            "unit": "",
            "group": "Electronic",
            "label": "[Electronic] Oxide Acid-Base Character",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("oxide_character")),
            "param_kind": "variant",
            "params": [
                {
                    "id": "view",
                    "label": "Oxide",
                    "default": "oxide_character",
                    "options": [
                        {"value": "oxide_character", "label": "Primary Oxide"},
                        {"value": "oxide_highest_character", "label": "Highest Oxide"},
                    ],
                }
            ],
        },
        {
            "key": "hydration_enthalpy",
            "short": "Ion Hydration Enthalpy",
            "unit": "kJ/mol",
            "group": "Electronic",
            "label": "[Electronic] Ion Hydration Enthalpy (kJ/mol)",
            "type": "numeric",
            "signed": False,
            "decimals": 0,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("hydration_enthalpy") is not None),
        },
        {
            "key": "galvanic_potential",
            "short": "Seawater Galvanic Potential",
            "unit": "V vs SCE",
            "group": "Electronic",
            "label": "[Electronic] Seawater Galvanic Potential (V vs SCE)",
            "type": "numeric",
            "signed": True,
            "decimals": 2,
            "default_cmap": "bwr",
            "count": sum(1 for e in elements if e.get("galvanic_potential") is not None),
        },
        {
            "key": "temp_coeff_resistance",
            "short": "Temp Coefficient of Resistance",
            "unit": "10⁻³ K⁻¹",
            "group": "Solid-State",
            "label": "[Solid-State] Temp Coefficient of Resistance (10⁻³ K⁻¹)",
            "type": "numeric",
            "signed": True,
            "decimals": 2,
            "default_cmap": "bwr",
            "count": sum(1 for e in elements if e.get("temp_coeff_resistance") is not None),
        },
        {
            "key": "band_gap",
            "short": "Electronic Band Gap",
            "unit": "eV",
            "group": "Solid-State",
            "label": "[Solid-State] Electronic Band Gap (eV)",
            "type": "numeric",
            "signed": False,
            "decimals": 2,
            "default_cmap": "plasma",
            "count": sum(1 for e in elements if e.get("band_gap") is not None),
        },
        {
            "key": "goldschmidt_class",
            "short": "Goldschmidt Classification",
            "unit": "",
            "group": "Abundance & Economics",
            "label": "[Abundance & Economics] Goldschmidt Classification",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("goldschmidt_class")),
        },
        {
            "key": "medical_use",
            "short": "Clinical & Medical Role",
            "unit": "",
            "group": "Health & Safety",
            "label": "[Health & Safety] Clinical & Medical Role",
            "type": "categorical",
            "signed": False,
            "decimals": 0,
            "default_cmap": "viridis",
            "count": sum(1 for e in elements if e.get("medical_role")),
            "param_kind": "variant",
            "params": [
                {
                    "id": "view",
                    "label": "View",
                    "default": "medical_role",
                    "options": [
                        {"value": "medical_role", "label": "Clinical Modality"},
                        {"value": "medical_agent", "label": "Key Isotope / Agent"},
                    ],
                }
            ],
        },
    ])
    payload["properties"] = properties
    return payload


def _is_condensed(e: Dict[str, Any]) -> bool:
    return e.get("standard_phase") != "Gas" and (e.get("density") or 0) > 0.05


# Zero-byte runtime-derived variant predicates (counted for schema metadata, never written to element rows)
_DERIVED_COUNTERS: Dict[str, Callable[[Dict[str, Any]], bool]] = {
    "en_mulliken": lambda e: e.get("ie_1") is not None,
    "chemical_hardness": lambda e: e.get("ie_1") is not None,
    "chemical_softness": lambda e: e.get("ie_1") is not None and (e.get("ie_1", 0) - e.get("electron_affinity", 0)) > 0,
    "electrophilicity": lambda e: e.get("ie_1") is not None and (e.get("ie_1", 0) - e.get("electron_affinity", 0)) > 0,
    "thermal_diffusivity": lambda e: _is_condensed(e) and bool(e.get("thermal_conductivity")) and bool(e.get("specific_heat_capacity")),
    "thermal_effusivity": lambda e: _is_condensed(e) and bool(e.get("thermal_conductivity")) and bool(e.get("specific_heat_capacity")),
    "volumetric_heat_capacity": lambda e: _is_condensed(e) and bool(e.get("specific_heat_capacity")),
    "thermal_distortion_index": lambda e: bool(e.get("thermal_conductivity")) and bool(e.get("thermal_expansion")),
    "pugh_ratio": lambda e: bool(e.get("bulk_modulus")) and bool(e.get("shear_modulus")),
    "specific_stiffness": lambda e: _is_condensed(e) and bool(e.get("youngs_modulus")),
    "beam_stiffness_index": lambda e: _is_condensed(e) and bool(e.get("youngs_modulus")),
    "plate_stiffness_index": lambda e: _is_condensed(e) and bool(e.get("youngs_modulus")),
    "acoustic_impedance": lambda e: _is_condensed(e) and bool(e.get("speed_of_sound")),
    "specific_conductivity": lambda e: _is_condensed(e) and bool(e.get("electrical_conductivity")),
    "lorenz_number": lambda e: (e.get("electrical_conductivity") or 0) >= 0.5 and bool(e.get("thermal_conductivity")),
    "neutron_xs_coh": lambda e: e.get("neutron_b_coh") is not None,
    "nmr_larmor": lambda e: e.get("nmr_gamma") is not None,
    "emission_vis_nm": lambda e: bool(e.get("emission_lines")),
    "emission_persistent_nm": lambda e: bool(e.get("emission_lines")),
    "neutron_proton_ratio": lambda e: e.get("atomic_weight") is not None,
    "dietary_safety_margin": lambda e: e.get("dietary_ul") is not None and (e.get("dietary_rda") or 0) > 0,
    "allotrope_count": lambda e: e.get("standard_phase") == "Solid" or bool(e.get("allotropes")),
    "allotrope_sequence": lambda e: bool(e.get("allotropes")),
}


def apply_property_consolidations(payload: Dict[str, Any]) -> Dict[str, Any]:
    elements = payload["elements"]
    existing_by_key = {p["key"]: p for p in payload["properties"]}

    consumed_keys = set()
    consolidated_props: List[Dict[str, Any]] = []

    for key, short, unit, group, param_id, param_label, variants in _VARIANT_CONSOLIDATIONS:
        available_opts = []
        max_count = 0
        for vkey, vlabel in variants:
            if vkey in _DERIVED_COUNTERS:
                cnt = sum(1 for e in elements if _DERIVED_COUNTERS[vkey](e))
            else:
                cnt = sum(1 for e in elements if e.get(vkey) is not None and e.get(vkey) != "")
            if cnt >= 10:
                opt_entry: Dict[str, Any] = {"value": vkey, "label": vlabel}
                if vkey in _VARIANT_UNITS:
                    opt_entry["unit"] = _VARIANT_UNITS[vkey]
                if vkey in _VARIANT_SIGNED:
                    opt_entry["signed"] = True
                if vkey in _VARIANT_LOG:
                    opt_entry["default_log"] = True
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
        signed = (default_vkey in _VARIANT_SIGNED) or (any(v < 0 for v in vals) and any(v > 0 for v in vals))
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
            p["short"] = "Lattice Parameters"
        if p["key"] == "z_eff":
            p["short"] = "Effective Nuclear Charge"
        if p.get("param_kind") not in ("variant", "temperature", "ionic"):
            p["count"] = sum(1 for e in elements if e.get(p["key"]) is not None and e.get(p["key"]) != "")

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
    {
        "id": "harris_nmr",
        "category": "Nuclear, X-ray & Spectroscopy",
        "title": "IUPAC NMR Nomenclature & Nuclear Quadrupole Moments",
        "citation": "Harris, R. K. et al. (2001, 2008). NMR nomenclature: nuclear spin properties and conventions. Pure Appl. Chem., 73, 1795–1818 & 80, 59–84; Pyykkö, P. (2018). Mol. Phys., 116(10), 1328–1338.",
        "coverage": "Gyromagnetic ratios (γ/2π), Larmor frequencies, relative receptivities (Dc), and nuclear quadrupole moments (Q).",
        "url": "https://doi.org/10.1351/pac200880010059",
    },
    {
        "id": "pearson_dft",
        "category": "Electronic & Inorganic Chemistry",
        "title": "Conceptual DFT: Absolute Hardness & Electrophilicity",
        "citation": "Pearson, R. G. (1988). Absolute electronegativity and hardness. Inorg. Chem., 27(4), 734–740; Parr, R. G. et al. (1999). Electrophilicity Index. J. Am. Chem. Soc., 121(9), 1922–1924.",
        "coverage": "Mulliken absolute electronegativity (χM), chemical hardness (η), softness (S), and electrophilicity index (ω).",
        "url": "https://doi.org/10.1021/ic00277a030",
    },
    {
        "id": "allred_rochow",
        "category": "Electronic & Inorganic Chemistry",
        "title": "Allred–Rochow Electronegativity Scale",
        "citation": "Allred, A. L. & Rochow, E. G. (1958). J. Inorg. Nucl. Chem., 5(4), 264–268; Little, E. J. & Jones, M. M. (1960). J. Chem. Educ., 37(5), 231–233.",
        "coverage": "Electrostatic-force electronegativity scale for elements Z = 1–92.",
        "url": "https://doi.org/10.1016/0022-1902(58)80003-2",
    },
    {
        "id": "marcus_hyd",
        "category": "Electronic & Inorganic Chemistry",
        "title": "Standard Ion Hydration Enthalpies",
        "citation": "Marcus, Y. (1991). Thermodynamics of solvation of ions, Part 5. J. Chem. Soc., Faraday Trans., 87(18), 2995–2999; Smith, D. W. (1977). J. Chem. Educ., 54(9), 540–542.",
        "coverage": "Standard aqueous hydration enthalpies (ΔH°hyd, kJ/mol) for common oxidation-state ions.",
        "url": "https://doi.org/10.1039/FT9918702995",
    },
    {
        "id": "ame2020",
        "category": "Nuclear, X-ray & Spectroscopy",
        "title": "AME2020 Atomic Mass Evaluation & Liquid-Drop Model",
        "citation": "Wang, M. et al. (2021). The AME 2020 atomic mass evaluation (II). Chinese Physics C, 45(3), 030003; Kirson, M. W. (2008). Nucl. Phys. A, 798, 29–60.",
        "coverage": "Nuclear binding energy per nucleon (B/A, MeV) and Weizsäcker semi-empirical mass formula parameters.",
        "url": "https://doi.org/10.1088/1674-1137/abddaf",
    },
    {
        "id": "madelung",
        "category": "Solid-State & Mechanical",
        "title": "Semiconductors: Data Handbook (Madelung)",
        "citation": "Madelung, O. (2004). Semiconductors: Data Handbook (3rd ed.). Springer-Verlag, Berlin Heidelberg.",
        "coverage": "Electronic band gaps (Eg, eV) for elemental semiconductors and molecular insulators.",
        "url": "https://doi.org/10.1007/978-3-642-18865-7",
    },
    {
        "id": "ashby_pugh",
        "category": "Solid-State & Mechanical",
        "title": "Ashby Materials Selection & Pugh Ductility Criterion",
        "citation": "Ashby, M. F. (2011). Materials Selection in Mechanical Design (4th ed.). Butterworth-Heinemann; Pugh, S. F. (1954). Phil. Mag., 45(367), 823–843.",
        "coverage": "Thermal diffusivity/effusivity, Ashby stiffness indices (E/ρ, E½/ρ, E⅓/ρ), thermal distortion (κ/αL), and Pugh B/G ratio.",
        "url": "https://doi.org/10.1080/14786440808520496",
    },
    {
        "id": "astm_galvanic",
        "category": "Solid-State & Electrochemistry",
        "title": "ASTM G82 & MIL-STD-889D Galvanic Series in Seawater",
        "citation": "ASTM G82-98 (2021). Standard Guide for Development and Use of a Galvanic Series; MIL-STD-889D (2016). Dissimilar Metals; Revie, R. W. (2011). Uhlig's Corrosion Handbook.",
        "coverage": "Open-circuit corrosion potentials in flowing ambient seawater (25 °C, V vs SCE) and pairwise compatibility.",
        "url": "https://www.astm.org/g0082-98r21.html",
    },
    {
        "id": "massalski",
        "category": "Structural & Crystallography",
        "title": "Binary Alloy Phase Diagrams & Phase Diagrams of the Elements",
        "citation": "Massalski, T. B. (Ed.) (1990). Binary Alloy Phase Diagrams (2nd ed.). ASM International; Young, D. A. (1991). Phase Diagrams of the Elements. Univ. of California Press.",
        "coverage": "1 atm equilibrium solid-state allotropic phase transitions and axial ratios (c/a).",
        "url": "https://www.asminternational.org/",
    },
    {
        "id": "goldschmidt",
        "category": "Abundance & Economics",
        "title": "Goldschmidt Geochemical Classification & Geochemistry",
        "citation": "Goldschmidt, V. M. (1937). The principles of distribution of chemical elements in minerals and rocks. J. Chem. Soc., 655–673; White, W. M. (2013). Geochemistry. Wiley-Blackwell.",
        "coverage": "Partitioning classification into lithophile, siderophile, chalcophile, and atmophile elements.",
        "url": "https://doi.org/10.1039/JR9370000655",
    },
    {
        "id": "lodders",
        "category": "Abundance & Economics",
        "title": "Solar System & CI Chondrite Abundances (Lodders)",
        "citation": "Lodders, K. (2021). Relative Atomic Solar System Abundances, Mass Fractions, and Atomic Masses of the Elements and Their Isotopes. Space Sci. Rev., 217, 44.",
        "coverage": "Protosolar/cosmic elemental abundances and CI chondrite meteorite reference abundances (mg/kg).",
        "url": "https://doi.org/10.1007/s11214-021-00825-8",
    },
    {
        "id": "mcdonough_rudnick",
        "category": "Abundance & Economics",
        "title": "Earth's Mantle & Bulk Continental Crust Composition",
        "citation": "McDonough, W. F. & Sun, S.-s. (1995). The composition of the Earth. Chem. Geol., 120(3–4), 223–253; Rudnick, R. L. & Gao, S. (2003). Treatise on Geochemistry, Vol. 3.",
        "coverage": "Bulk Silicate Earth (primitive mantle) and Bulk Continental Crust elemental abundances (mg/kg).",
        "url": "https://doi.org/10.1016/0009-2541(94)00140-4",
    },
    {
        "id": "bruland_lohan",
        "category": "Abundance & Economics",
        "title": "Trace Metals in Seawater & Marine Residence Times",
        "citation": "Bruland, K. W. & Lohan, M. C. (2003). Controls of Trace Metals in Seawater. Treatise on Geochemistry, Vol. 6, pp. 23–47; Nozaki, Y. (1997). Eos Trans. AGU, 78(21), 221.",
        "coverage": "Clean-sampling dissolved seawater abundances (mg/kg), oceanic residence times (yr), and vertical profiles.",
        "url": "https://doi.org/10.1016/B0-08-043751-6/06105-3",
    },
    {
        "id": "nasem_dri",
        "category": "Health, Safety & Toxicology",
        "title": "Dietary Reference Intakes (NASEM / IOM & EFSA)",
        "citation": "National Academies of Sciences, Engineering, and Medicine (1997–2019). Dietary Reference Intakes for Calcium, Iron, Sodium, Potassium, and Trace Elements; EFSA (2017).",
        "coverage": "Adult daily nutrient requirements (RDA/AI), Tolerable Upper Intake Levels (UL), and safety margins.",
        "url": "https://doi.org/10.17226/25353",
    },
    {
        "id": "iaea_med",
        "category": "Health, Safety & Toxicology",
        "title": "Medical Radioisotopes, Metallodrugs & Biomaterials",
        "citation": "IAEA (2024). Medical Radioisotopes & Human Health Series; WHO (2023). Model List of Essential Medicines (23rd List); Barry, N. P. E. & Sadler, P. J. (2013). Chem. Commun., 49, 5106–5131.",
        "coverage": "Diagnostic imaging (PET/SPECT), radiotherapy, MRI/X-ray contrast agents, metallodrugs, and implant alloys.",
        "url": "https://doi.org/10.1039/C3CC41143E",
    },
    {
        "id": "asplund_sun",
        "category": "Abundance & Economics",
        "title": "Solar Photospheric Chemical Composition (Asplund et al.)",
        "citation": "Asplund, M., Amarsi, A. M., & Grevesse, N. (2021). The chemical make-up of the Sun: A 2020 vision. Astron. Astrophys., 653, A141.",
        "coverage": "Present-day solar photospheric elemental mass fractions (mg/kg, X=0.7438, Y=0.2423, Z=0.0139).",
        "url": "https://doi.org/10.1051/0004-6361/202140445",
    },
    {
        "id": "mcdonough_core",
        "category": "Abundance & Economics",
        "title": "Bulk Earth & Core Composition (McDonough)",
        "citation": "McDonough, W. F. (2003). Compositional Model for the Earth's Core. Treatise on Geochemistry, Vol. 2, pp. 547–568.",
        "coverage": "Whole Earth (Bulk Earth) and Earth's core elemental abundances (mg/kg, Si-bearing core model).",
        "url": "https://doi.org/10.1016/B0-08-043751-6/02015-6",
    },
    {
        "id": "kabata_soil",
        "category": "Abundance & Economics",
        "title": "World Average Soil Composition (Kabata-Pendias; Bowen)",
        "citation": "Kabata-Pendias, A. (2011). Trace Elements in Soils and Plants (4th ed.). CRC Press; Bowen, H. J. M. (1979). Environmental Chemistry of the Elements. Academic Press.",
        "coverage": "Global background elemental abundances in uncontaminated surface soils (mg/kg dry weight).",
        "url": "https://doi.org/10.1201/b10158",
    },
    {
        "id": "gaillardet_river",
        "category": "Abundance & Economics",
        "title": "Dissolved Trace Elements in World Rivers (Gaillardet et al.)",
        "citation": "Gaillardet, J., Viers, J., & Dupré, B. (2003, 2014). Trace Elements in River Waters. Treatise on Geochemistry, Vol. 5, pp. 225–272.",
        "coverage": "Global average dissolved freshwater river elemental abundances (mg/kg, <0.22–0.45 µm filtered).",
        "url": "https://doi.org/10.1016/B0-08-043751-6/05165-3",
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
    "abundance_crust": ["mcdonough_rudnick", "crc", "mendeleev"],
    "abundance_soil": ["kabata_soil"],
    "abundance_earth": ["mcdonough_core"],
    "abundance_core": ["mcdonough_core"],
    "abundance_sea": ["bruland_lohan", "crc", "mendeleev"],
    "abundance_river": ["gaillardet_river"],
    "abundance_air": ["crc"],
    "abundance_sun": ["asplund_sun"],
    "abundance_human": ["emsley_bio", "crc"],
    "abundance_universe": ["lodders", "crc"],
    "abundance_mantle": ["mcdonough_rudnick"],
    "abundance_meteorite": ["lodders"],
    "en_allred_rochow": ["allred_rochow"],
    "en_mulliken": ["pearson_dft", "nist_asd"],
    "chemical_hardness": ["pearson_dft", "nist_asd"],
    "chemical_softness": ["pearson_dft", "nist_asd"],
    "electrophilicity": ["pearson_dft", "nist_asd"],
    "oxide_character": ["greenwood"],
    "oxide_highest_character": ["greenwood"],
    "hydration_enthalpy": ["marcus_hyd"],
    "galvanic_potential": ["astm_galvanic", "pourbaix"],
    "thermal_transport": ["ashby_pugh", "crc"],
    "thermal_diffusivity": ["ashby_pugh", "crc"],
    "thermal_effusivity": ["ashby_pugh", "crc"],
    "volumetric_heat_capacity": ["ashby_pugh", "crc"],
    "thermal_distortion_index": ["ashby_pugh", "crc"],
    "mech_performance": ["ashby_pugh", "crc"],
    "pugh_ratio": ["ashby_pugh", "crc"],
    "specific_stiffness": ["ashby_pugh", "crc"],
    "beam_stiffness_index": ["ashby_pugh", "crc"],
    "plate_stiffness_index": ["ashby_pugh", "crc"],
    "acoustic_impedance": ["crc"],
    "specific_conductivity": ["ashby_pugh", "crc"],
    "lorenz_number": ["kittel", "crc"],
    "temp_coeff_resistance": ["crc"],
    "band_gap": ["madelung", "kittel", "crc"],
    "lattice_c_over_a": ["kittel", "massalski", "icsd_mp"],
    "allotropic_transitions": ["massalski", "crc"],
    "allotrope_count": ["massalski", "crc"],
    "allotrope_sequence": ["massalski", "crc"],
    "xray_kb1": ["nist_xray_neutron"],
    "xray_k_edge": ["nist_xray_neutron"],
    "xray_l3_edge": ["nist_xray_neutron"],
    "neutron_b_coh": ["nist_xray_neutron"],
    "neutron_xs_coh": ["nist_xray_neutron"],
    "neutron_xs_inc": ["nist_xray_neutron"],
    "nuclear_binding_energy": ["ame2020"],
    "neutron_proton_ratio": ["ame2020", "iupac"],
    "nmr_parameters": ["harris_nmr"],
    "nmr_gamma": ["harris_nmr"],
    "nmr_larmor": ["harris_nmr"],
    "nmr_receptivity": ["harris_nmr"],
    "nmr_quadrupole": ["harris_nmr"],
    "atomic_emission": ["nist_asd"],
    "emission_vis_nm": ["nist_asd"],
    "emission_persistent_nm": ["nist_asd"],
    "goldschmidt_class": ["goldschmidt"],
    "ocean_residence_time": ["bruland_lohan"],
    "ocean_profile": ["bruland_lohan"],
    "dietary_intake": ["nasem_dri"],
    "dietary_rda": ["nasem_dri"],
    "dietary_ul": ["nasem_dri"],
    "dietary_safety_margin": ["nasem_dri"],
    "medical_use": ["iaea_med"],
    "medical_role": ["iaea_med"],
    "medical_agent": ["iaea_med"],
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
    default_out = root / "src" / "perilens" / "resources" / "elements.json.gz"

    parser = argparse.ArgumentParser(description="Enrich/consolidate PeriLens compact elements.json.gz")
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
