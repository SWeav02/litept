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
]

# Maps property keys (and specific variant keys) -> ordered list of DATA_REFERENCES IDs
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
    "valence_electrons": ["nist_asd", "iupac"],
    "z_eff": ["clementi", "mendeleev"],
    "oxidation_state_metric": ["iupac", "crc"],
    "ox_max": ["iupac", "crc"],
    "ox_min": ["iupac", "crc"],
    "ox_count": ["iupac", "crc"],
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
    "mohs_hardness": ["crc"],
    "speed_of_sound": ["crc"],
    "work_function": ["crc"],
    "electrical_conductivity": ["crc"],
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
    "stable_isotopes_count": ["nubase", "iupac"],
    "nmr_active": ["nubase", "iupac"],
    "radioactivity": ["nubase", "iupac"],
    "miedema_molar_volume": ["miedema", "mendeleev"],
    "miedema_electron_density": ["miedema", "mendeleev"],
    "abundance_crust": ["crc", "mendeleev"],
    "abundance_sea": ["crc", "mendeleev"],
    "price_per_kg": ["bgs", "mendeleev"],
    "relative_supply_risk": ["bgs", "mendeleev"],
    "recycling_rate": ["bgs", "mendeleev"],
    "atomic_weight": ["iupac", "mendeleev"],
    "standard_phase": ["iupac", "crc"],
    "block": ["iupac"],
    "period": ["iupac"],
    "discovery_year": ["mendeleev", "crc"],
}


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
    clip_low: float = 0.0,
    clip_high: float = 100.0,
    symmetric_zero: bool = False,
) -> Tuple[Optional[float], Optional[float]]:
    clean = [float(v) for v in values if v is not None and not math.isnan(float(v))]
    if log_scale:
        clean = [v for v in clean if v > 0]
    if not clean:
        return None, None

    clean.sort()
    lo_pct = max(0.0, min(49.0, float(clip_low)))
    hi_pct = max(lo_pct + 1.0, min(100.0, float(clip_high)))
    if (lo_pct > 0.0 or hi_pct < 100.0) and len(clean) >= 4:
        lo_idx = max(0, int(round((lo_pct / 100.0) * (len(clean) - 1))))
        hi_idx = min(len(clean) - 1, int(round((hi_pct / 100.0) * (len(clean) - 1))))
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
    cols = ["z", "symbol", "name", "category"]
    for p in properties:
        if p.get("param_kind") == "variant" and p.get("params"):
            for opt in p["params"][0]["options"]:
                if opt["value"] not in cols:
                    cols.append(opt["value"])
        elif p["key"] not in cols:
            cols.append(p["key"])
    writer = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
    writer.writeheader()
    for z in sorted(selected_zs):
        elem = by_z.get(z)
        if elem:
            writer.writerow(elem)
    return buf.getvalue()
