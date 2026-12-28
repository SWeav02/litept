<div align="center">

<img src="assets/banner.svg" alt="LitePT — Lightweight Periodic Table & Solid-State Property Heatmap" width="100%" />

<br />

[![Latest Release](https://img.shields.io/github/v/release/SWeav02/litept?style=flat-square&color=2563EB&label=Release)](https://github.com/SWeav02/litept/releases/latest)
[![CI](https://img.shields.io/github/actions/workflow/status/SWeav02/litept/ci.yml?style=flat-square&label=CI)](https://github.com/SWeav02/litept/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)](LICENSE)

<br />

[![Try Online](https://img.shields.io/badge/Try_Online-Web_App-2563EB?style=for-the-badge&logo=googlechrome&logoColor=white)](https://sweav02.github.io/litept/)
&nbsp;
[![Request Dataset](https://img.shields.io/badge/Request-New_Dataset-7C3AED?style=for-the-badge&logo=github&logoColor=white)](https://github.com/SWeav02/litept/issues/new?template=dataset-request.yml)

<br />

[![Debian / Ubuntu](https://img.shields.io/badge/Debian_%2F_Ubuntu-.deb-A81D33?style=for-the-badge&logo=debian&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)
&nbsp;
[![Fedora / RHEL](https://img.shields.io/badge/Fedora_%2F_RHEL-.rpm-51A2DA?style=for-the-badge&logo=fedora&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)
&nbsp;
[![Arch Linux](https://img.shields.io/badge/Arch_Linux-.pkg.tar.zst-1793D1?style=for-the-badge&logo=archlinux&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)
&nbsp;
[![macOS](https://img.shields.io/badge/macOS-.dmg-000000?style=for-the-badge&logo=apple&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)
&nbsp;
[![Windows](https://img.shields.io/badge/Windows-.exe-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)

<p>
  <strong>An ultra-lightweight, offline periodic table visualizer &amp; materials property explorer.</strong><br />
  118 elements · 70+ elemental, structural &amp; solid-state properties · Tiny download · Works completely offline
</p>

</div>

---

## Preview

<table>
  <tr>
    <td align="center"><strong>Heatmap (Dark Mode)</strong> — Cohesive Energy</td>
    <td align="center"><strong>Proportional Balls (Light Mode)</strong> — Ionic Radius</td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/dark-mode.png" alt="LitePT Dark Mode Heatmap" /></td>
    <td><img src="assets/screenshots/light-mode.png" alt="LitePT Light Mode Proportional Balls" /></td>
  </tr>
</table>

---

## Features

- **Tiny & Fast**: Minimal footprint (~50 KB on Linux, ~10–12 MB on Windows, ~10–14 MB on macOS) with instant startup and full offline support.
- **Multiple Visualization Modes**: Switch between **Heatmap** (perceptual colormap fill), **Balls** (area-proportional spheres scaled by magnitude), and **Color + Size** (hybrid), with optional **Log10** scaling, **adjustable percentile outlier clipping**, and **Subset Rescaling**.
- **100+ Physical, Chemical & Nuclear Data Series**: Organized into clean parameterized properties covering ionic/crystal/covalent/vdW/atomic radii, melting/boiling/critical points, 1st–6th ionization energies, electronegativity scales, oxidation states, standard reduction potentials ($E^\circ$), effective nuclear charge ($Z_{\text{eff}}$), elastic moduli, Mohs hardness, superconducting $T_c$, X-ray $K\alpha_1/L\alpha_1$ lines, NMR activity, neutron cross-sections, space groups, and supply/pricing metrics.
- **Remembers Your Session**: Automatically restores your last selected property, colormap, visualization mode, clipping range, selected elements, theme, and window size.
- **Side-by-Side Comparison, Citations & CSV Export**: Quick-select element groups, sortable comparison table, searchable Element Inspector, built-in **`ⓘ Sources`** citations modal, and one-click CSV copy/export.

---

## Install

Use **LitePT** directly in your browser at [**sweav02.github.io/litept**](https://sweav02.github.io/litept/), or download the offline desktop package for your OS from the [**Releases page**](https://github.com/SWeav02/litept/releases/latest).

### Debian / Ubuntu (`.deb`, ~50 KB)

```bash
sudo apt install ./litept_*_all.deb
```

### Fedora / RHEL (`.rpm`, ~50 KB)

```bash
sudo dnf install ./litept-*.noarch.rpm
```

### Arch Linux (`.pkg.tar.zst`, ~50 KB)

```bash
sudo pacman -U ./litept-*.pkg.tar.zst
```

### macOS (`.dmg`, ~10–14 MB)

1. Download `litept-<version>-macos.dmg` from the [latest release](https://github.com/SWeav02/litept/releases/latest).
2. Open the `.dmg` and drag **LitePT** into **Applications**.
3. On first launch, right-click **LitePT → Open** if prompted by Gatekeeper.

### Windows (`.exe`, ~10–12 MB)

1. Download `litept-<version>-windows-setup.exe` from the [latest release](https://github.com/SWeav02/litept/releases/latest).
2. Run the installer (per-user install by default; no admin prompt required).
3. Launch **LitePT** from the Start Menu.

### Run from Source

```bash
# Linux
PYTHONPATH=src python3 -m litept

# Windows / macOS
pip install pywebview
python3 -m litept
```

---

## Uninstall

- **Debian / Ubuntu**: `sudo apt remove litept`
- **Fedora / RHEL**: `sudo dnf remove litept`
- **Arch Linux**: `sudo pacman -R litept`
- **macOS**: Drag **LitePT** from **Applications** to the Trash.
- **Windows**: Open **Settings → Apps → Installed Apps → LitePT → Uninstall** (or use **Uninstall LitePT** in the Start Menu).

---

## Usage

Launch **LitePT** from your application menu / Launchpad / Start Menu, or from a terminal:

```bash
litept                  # Launch and restore your previous session
litept --theme dark     # Force dark mode for this session
litept --theme light    # Force light mode for this session
litept --version        # Show installed version
litept --self-test      # Run a quick startup and data integrity check
```

---

## Requesting Additional Datasets

Missing a physical, spectroscopic, or materials property? Submit a request with a primary scientific reference using the [**Dataset Request template**](https://github.com/SWeav02/litept/issues/new?template=dataset-request.yml) (also accessible inside the app via **`ⓘ Sources → + Request Dataset`**).

---

## Disclaimer

This application and its packaging were built with the assistance of **Gemini Neon**. While elemental and solid-state values are compiled from standard scientific reference tables (see **`ⓘ Sources`** in the app), please verify critical values against primary literature before use in safety-critical or publication work.

---

## License

Released under the [MIT License](LICENSE). See the in-app **`ⓘ Sources`** modal for full scientific citations of all elemental, solid-state, and crystallographic datasets.
