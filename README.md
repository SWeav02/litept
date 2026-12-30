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
&nbsp;
[![Buy me a coffee](https://img.shields.io/badge/Buy_me_a_coffee-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/G8J02DEZQP)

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
  <strong>A fast, offline periodic table for comparing elements and exploring their properties.</strong><br />
  118 elements · 82 property groups (120+ metrics) · 15 interactive models · Works completely offline
</p>

</div>

---

## About

PeriLens is a small project born from my frustrations with the numerous terrible periodic table viewers I've encountered online. Most are outdated and clunky, and make it oddly difficult to compare elements side by side. They also have limited datasets and poor references, making viewing multiple different properties on one website an extreme hassle. With these annoyances in mind, I built PeriLens with the ultimate goal of never having to search across the web for basic elemental data again. Seriously, in the modern LLM era, where a robot can gather this data for you, there's no reason this shouldn't exist. Anyways, I hope you enjoy, and if you find anything that bugs you just let me know in the issues or discussion!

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

## Features

- **Visual Periodic Table**: View any property as a heatmap, proportional shapes, or both. Click or drag to select elements, filter by group or series, toggle log scaling, and drag the colorbar handles to focus on a range.
- **Side-by-Side Comparison & Plots**: Toggle the collapsible panel (`Ctrl+J`, dockable to left, right, or bottom) to inspect elements, compare them in a table, or plot trends with interactive scatter, bar, periodic trend, histogram, and box plots.
- **82 Property Groups, Live Units**: Covers atomic, chemical, thermal, mechanical, electrical, spectroscopic, nuclear, biological, and geochemical data (120+ metrics across 42 primary literature sources) with one-click unit conversion (`K / °C / °F`, `GPa / MPa / kbar / Mpsi`, `eV / kJ·mol⁻¹`, `pm / Å / nm`).
- **15 Interactive Explore Models**: Built-in offline tools for phase & Pourbaix diagrams, powder XRD, X-ray & emission spectra, NMR, nuclear binding energy, Ashby material selection maps, galvanic compatibility, alloy rules, and more.
- **Fast Search & Formula Lookup**: Press `/` to search elements, properties, or groups—or enter a chemical formula like `Fe2O3` or `LiCoO2` to compute molar mass and highlight its constituent elements at once.
- **Tiny, Offline & Customizable**: ~600 KB installed on Linux (~30–40 MB standalone on Windows/macOS) with instant startup and no internet needed. Includes dark/light/custom themes, scientific colormaps, customizable shortcuts (`?`), and SVG/PNG/CSV export.

---

## Install

Use **PeriLens** directly in your browser at [**sweav02.github.io/perilens**](https://sweav02.github.io/perilens/), or download the offline desktop app from the [**Releases page**](https://github.com/SWeav02/perilens/releases/latest):

- **Debian / Ubuntu** (`.deb`): `sudo apt install ./perilens_*_all.deb`
- **Fedora / RHEL** (`.rpm`): `sudo dnf install ./perilens-*.noarch.rpm`
- **Arch Linux** (`.pkg.tar.zst`): `sudo pacman -U ./perilens-*.pkg.tar.zst`
- **macOS** (`.dmg`): Open the `.dmg` and drag **PeriLens** into **Applications** (right-click → Open on first launch).
- **Windows** (`.exe`): Run `perilens-<version>-windows-setup.exe` (per-user install; no admin prompt required).
- **From Source**: `PYTHONPATH=src python3 -m perilens` (on Windows/macOS, `pip install pywebview` first).

---

*Missing a property? Submit a [Dataset Request](https://github.com/SWeav02/perilens/issues/new?template=dataset-request.yml). Released under the [MIT License](LICENSE); full scientific citations are available inside the app via **`ⓘ Sources`**. Google Gemini Neon was used to develop this package. Verify critical values against primary literature before safety-critical or publication use.*
