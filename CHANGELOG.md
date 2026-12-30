# Changelog

All notable changes to **PeriLens** are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

> **Release Notes Tip:** When tagging a release `vX.Y.Z`, the GitHub Release workflow automatically extracts the `## [X.Y.Z]` section below as the short release notes shown on GitHub Releases and inside PeriLens's built-in updater.

## [Unreleased]

## [1.0.1] - 2026-12-30

### Added
- **Offline-safe Ko-fi support badge** (`#kofi-btn`) below Sources and GitHub links, styled natively with an inline SVG icon (no external CDN scripts).
- **Expanded elemental dataset to 82 property groups (37 parameterized, 120+ metrics) and 42 primary literature references**:
  - *Chemistry & Spectroscopy*: Chemical Reactivity Indices (0-byte η, S, ω), Mulliken & Allred–Rochow electronegativity scales, Oxide Acid–Base Character, Ion Hydration Enthalpies, Quantitative NMR Parameters (γ/2π, derived Larmor frequency, receptivity, quadrupole moment Q), and NIST Atomic Emission persistent lines.
  - *Physics, Crystallography & Nuclear*: X-ray Kβ1 / K-edge / L₃-edge, Neutron coherent length b_c & coherent/incoherent scattering cross-sections, AME2020 Nuclear Binding Energy per nucleon (B/A + derived N/Z ratio), Axial Ratio c/a, Electronic Band Gap, and Wiedemann–Franz Lorenz number.
  - *Materials & Engineering*: 0-byte Thermal Transport Indices (diffusivity, effusivity, volumetric heat capacity, distortion κ/α_L), Mechanical Performance Indices (Pugh B/G, Ashby stiffness indices, acoustic impedance), Specific Conductivity, Temperature Coefficient of Resistance (TCR), Seawater Galvanic Potential (V vs. SCE), and 1 atm Allotropic Transitions (integrated into `phase_at_temp`).
  - *Biology, Medicine & Geochemistry*: Goldschmidt geochemical classification, 8 new elemental abundance reservoirs (**World Soil**, **Bulk Silicate Earth**, **Earth's Core**, **Whole Earth**, **CI Chondrite**, **Freshwater Rivers**, **Atmosphere Air**, **Sun Photosphere** — 12 total), Ocean Residence Time & water-column profile, Adult Dietary Reference Intakes (RDA/AI, UL, safety margin), and Clinical & Medical Roles.
- **9 new interactive pure-SVG Explore models (15 total)**: Simulated Powder XRD Bragg Reflections (Cu/Mo/Co/Cr/Fe anodes across 73 high-symmetry elements), Characteristic X-ray Spectrum & Moseley's Law, Atomic Emission / Fraunhofer Absorption Strips, NMR Larmor Frequency & Receptivity Chart, Nuclear Binding Energy Curve (with Weizsäcker overlay) & Natural Isotope Mass Spectra, Ashby Material Selection Maps (4 presets), Seawater Galvanic Ladder & MIL-STD-889D Compatibility Matrix, Geochemical Reservoir Profile / CI-Normalized Spidergram, and Essentiality & Occupational Dosage Window.
- Built-in OS-aware update checker & updater (`.deb`, `.rpm`, `.pkg.tar.zst`, `.exe`, `.dmg`) with SHA-256 verification, short release notes viewer, daily background check toggle, and `--check-update` CLI flag.
- Long-term support documentation (`CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`) and automated Dependabot checks for GitHub Actions.

### Changed
- Pre-encoded `elements.json.gz` (Schema v5) in columnar JSON with embedded colormaps and citations, cutting dataset size and speeding up startup HTML assembly ~4×.
- Added shared build-time CSS/JS/HTML compaction to all desktop packagers.
- Removed unused legacy Python math/CSV helpers from `perilens.data`.
- Fixed `propBaseUnit()` so live unit conversion pills work cleanly on per-variant units (e.g., Mulliken EN in `eV`, lattice parameter `a` in `Å`), and added per-variant `signed` / `default_log` metadata.

### Fixed
- Scientific accuracy audit fixes across `scripts/generate_data.py`: sanitized unbound/corrupted `electron_affinity` values (`He, Ar, Be, N, Xe, Yb, Nd, Eu, Tb`), aligned `Re/No/Os/Ru/Au/Kr/Xe` oxidation states and `Se/Ge/W/Ta` reduction potentials, fixed `3He` abundance formatting, removed erroneous `Pa/U/Np/Pu` entries from `magnetic_transition_temp`, corrected `C` (graphite 2H `a=2.464 Å`, `κ=129`), `In` (BCT `a=3.252 Å`), `La`, `Sn`, `B`, `O`, `P` crystallography and DHCP flags, fixed 10× hardness/modulus typos (`Pd, Ag, Mn, Cu, Ge, Ga, U, Te, Ru, Yb, Li, Zr, Pu`) and `Br`/`Te`/`Ga` thermal conductivities, corrected 20 legacy seawater abundances (e.g., `In 0.02 → 1e-7 mg/kg`), 10 crustal PGE/Bi abundances, Lodders (2021) cosmic abundances, `Si`/`Ce` human abundances, erroneous `Li/Ge/Ga/S` exposure limits, `Cr`/`F` bio roles, and `Bi`/`Li` toxicity classes.
- Eliminated sidepanel & split-pane resize lag via `requestAnimationFrame` throttling, cached drag bounds, deferred SVG redraws, and CSS containment during drag.

## [1.0.0] - 2026-12-28

### Added
- Full-screen interactive Periodic Table with **Heatmap**, **Proportional Size**, and **Color + Size** visualization modes across 118 elements and 67+ elemental, structural, and solid-state properties.
- Collapsible dock panel (Bottom / Left / Right) with **Element Inspector**, **Interactive Plots** (Bar, Scatter, Periodic Trend, Histogram, Group Box Plot), **Comparison Table**, and **Thermodynamic Models** (Pourbaix, P–T Phase, Vapor Pressure, Debye $C_v(T)$, Hume–Rothery/Miedema Alloy Phase).
- Smart Omnibox search with chemical formula parsing (`Fe2O3`, `LiCoO2`, `Ti6Al4V`), live unit conversion, customizable themes/colormaps/shortcuts, and SVG/PNG/CSV export.
- Native offline installers for Debian/Ubuntu (`.deb`), Fedora/RHEL (`.rpm`), Arch Linux (`.pkg.tar.zst`), macOS (`.dmg`), Windows (`.exe`), and static GitHub Pages web bundle.
