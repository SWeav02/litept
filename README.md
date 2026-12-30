<div align="center">

<img src="assets/banner.svg" alt="PeriLens — Lightweight Periodic Table & Solid-State Property Heatmap" width="100%" />

<br />

[![Latest Release](https://img.shields.io/github/v/release/SWeav02/perilens?style=flat-square&color=2563EB&label=Release)](https://github.com/SWeav02/perilens/releases/latest)
[![CI](https://img.shields.io/github/actions/workflow/status/SWeav02/perilens/ci.yml?style=flat-square&label=CI)](https://github.com/SWeav02/perilens/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)](LICENSE)

<br />

[![Try Online](https://img.shields.io/badge/Try_Online-Web_App-2563EB?style=for-the-badge&logo=googlechrome&logoColor=white)](https://sweav02.github.io/perilens/)
&nbsp;
[![Request Dataset](https://img.shields.io/badge/Request-New_Dataset-7C3AED?style=for-the-badge&logo=github&logoColor=white)](https://github.com/SWeav02/perilens/issues/new?template=dataset-request.yml)

<br />

[![Debian / Ubuntu](https://img.shields.io/badge/Debian_%2F_Ubuntu-.deb-A81D33?style=for-the-badge&logo=debian&logoColor=white)](https://github.com/SWeav02/perilens/releases/latest)
&nbsp;
[![Fedora / RHEL](https://img.shields.io/badge/Fedora_%2F_RHEL-.rpm-51A2DA?style=for-the-badge&logo=fedora&logoColor=white)](https://github.com/SWeav02/perilens/releases/latest)
&nbsp;
[![Arch Linux](https://img.shields.io/badge/Arch_Linux-.pkg.tar.zst-1793D1?style=for-the-badge&logo=archlinux&logoColor=white)](https://github.com/SWeav02/perilens/releases/latest)
&nbsp;
[![macOS](https://img.shields.io/badge/macOS-.dmg-000000?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/SWeav02/perilens/releases/latest)
&nbsp;
[![Windows](https://img.shields.io/badge/Windows-.exe-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/SWeav02/perilens/releases/latest)

<p>
  <strong>An ultra-lightweight, offline periodic table visualizer &amp; materials property explorer.</strong><br />
  118 elements · 82 curated property groups (120+ metrics) · 15 Explore models · Instant startup · Works completely offline
</p>

</div>

---

## About

PeriLens is a small project I built out because of my frustrations with the various periodic table viewers online and elsewhere. In particular, I found that when I was looking up the table, what I really wanted was to be able to compare elements side by side, usually across several properties. This is such a simple idea, that I figured I would just do it myself, and thus PeriLens was born. The project then became a challenge to see how much functionality I could fit into it while retainign a simple uncluttered interface and the smallest possible package size. If you use it, I hope you enjoy!

## Preview

<table>
  <tr>
    <td align="center"><strong>Full Periodic Table</strong></td>
    <td align="center"><strong>Side Panel &amp; Interactive Plots</strong></td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/full-table.png" alt="PeriLens Full Periodic Table View" /></td>
    <td><img src="assets/screenshots/panel-mode.png" alt="PeriLens Side Panel and Interactive Scatter Plot" /></td>
  </tr>
</table>

---

## What It Does

- **Full-Screen Periodic Table Visualization**: Cycle between **Heatmap**, **Proportional Size** (spheres, circles, squares, bars, diamonds), and **Color + Size** modes, with Log10 scaling, interactive colorbar range clipping, and clickable Group/Period/Series headers.
- **82 Parameterized Property Groups (120+ Metrics) with Live Unit Conversion**: Explore atomic/ionic/covalent radii, electron configurations & shells, oxidation states, chemical reactivity indices (hardness, softness, electrophilicity), oxide acid–base character, hydration enthalpies, melting/boiling points, ionization energies, 9 electronegativity scales, elastic moduli & Ashby/Pugh indices, hardness (Mohs/Vickers/Brinell), thermal diffusivity/effusivity, electrical transport & Wiedemann–Franz Lorenz number, TCR, electronic band gaps, Fermi energy, allotropic transitions, magnetic susceptibility, superconducting $T_c$, space groups & $c/a$ ratios, X-ray lines & absorption edges, atomic emission spectra, stable isotopes & nuclear binding energy, NMR parameters, neutron scattering & absorption, seawater galvanic potentials, toxicity/exposure limits, dietary RDA/UL, biological & clinical/medical roles, Goldschmidt classification, ocean residence times, and abundance/supply risk—with one-click unit switching (`K / °C / °F`, `GPa / MPa / kbar / Mpsi`, `eV / kJ·mol⁻¹ / kcal·mol⁻¹`, `pm / Å / nm`).
- **Collapsible Dock Panel (Left, Right, or Bottom)**: Toggle the workspace panel (`Ctrl+J`) for an **Element Inspector** (clickable properties with range sparkbars), **Interactive Plots** (Bar, X vs. Y Scatter, Periodic Trend, Histogram, Group Box Plot with box-zoom, pan, wheel-zoom, and full-screen expand), **Comparison Table**, and **15 Interactive Explore Models** (Powder XRD Simulator, X-ray Spectrum & Moseley's Law, Atomic Emission/Absorption Strips, NMR Frequency & Receptivity, Nuclear Binding Energy & Isotope Mass Spectra, Ashby Selection Maps, Seawater Galvanic Ladder & Matrix, Geochemical Reservoir Spidergram, Dosage & Safety Window, Pourbaix $E\text{–pH}$, $P\text{–}T$ Phase, Vapor Pressure, Debye $C_v(T)$, Ionization Steps, and Hume–Rothery/Miedema Alloy Phase diagrams).
- **Smart Omnibox & Formula Search**: Press `/` to search elements, properties, groups, or periods—or type chemical formulas like `Fe2O3`, `LiCoO2`, or `Ti6Al4V` to compute molar mass and select constituent elements in one step.
- **Offline, Tiny & Customizable**: ~156 KB on Linux (~10–14 MB standalone on Windows/macOS), built-in dark/light/custom themes & scientific colormaps, customizable keyboard shortcuts (`?`), 38 primary literature citations (`ⓘ Sources`), and SVG/PNG/CSV export.

---

## Install

Use **PeriLens** directly in your browser at [**sweav02.github.io/perilens**](https://sweav02.github.io/perilens/), or download the offline desktop app from the [**Releases page**](https://github.com/SWeav02/perilens/releases/latest):

- **Debian / Ubuntu** (`.deb`, ~156 KB): `sudo apt install ./perilens_*_all.deb`
- **Fedora / RHEL** (`.rpm`, ~120 KB): `sudo dnf install ./perilens-*.noarch.rpm`
- **Arch Linux** (`.pkg.tar.zst`, ~120 KB): `sudo pacman -U ./perilens-*.pkg.tar.zst`
- **macOS** (`.dmg`, ~10–14 MB): Open the `.dmg` and drag **PeriLens** into **Applications** (right-click → Open on first launch).
- **Windows** (`.exe`, ~10–12 MB): Run `perilens-<version>-windows-setup.exe` (per-user install; no admin prompt required).
- **From Source**: `PYTHONPATH=src python3 -m perilens` (on Windows/macOS, `pip install pywebview` first).

---

*Missing a property? Submit a [Dataset Request](https://github.com/SWeav02/perilens/issues/new?template=dataset-request.yml). Released under the [MIT License](LICENSE); full scientific citations are available inside the app via **`ⓘ Sources`**. Google Gemini Neon was used to develop this package. Verify critical values against primary literature before safety-critical or publication use.*
