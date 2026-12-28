<div align="center">

<img src="assets/banner.svg" alt="LitePT — Lightweight Periodic Table & Solid-State Property Heatmap" width="100%" />

<br />

[![Latest Release](https://img.shields.io/github/v/release/SWeav02/litept?style=flat-square&color=2563EB&label=Release)](https://github.com/SWeav02/litept/releases/latest)
[![CI](https://img.shields.io/github/actions/workflow/status/SWeav02/litept/ci.yml?style=flat-square&label=CI)](https://github.com/SWeav02/litept/actions/workflows/ci.yml)
[![OS Compat](https://img.shields.io/github/actions/workflow/status/SWeav02/litept/os-compat.yml?style=flat-square&label=OS%20Compat)](https://github.com/SWeav02/litept/actions/workflows/os-compat.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)](LICENSE)

<br />

[![Download for Debian / Ubuntu](https://img.shields.io/badge/Debian_%2F_Ubuntu-.deb-A81D33?style=for-the-badge&logo=debian&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)
&nbsp;
[![Download for Fedora](https://img.shields.io/badge/Fedora_%2F_RHEL-.rpm-51A2DA?style=for-the-badge&logo=fedora&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)
&nbsp;
[![Download for Windows](https://img.shields.io/badge/Windows-Installer_.exe-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/SWeav02/litept/releases/latest)

<p>
  <strong>An ultra-lightweight, offline periodic table heatmap &amp; materials property explorer.</strong><br />
  118 elements · 65+ elemental &amp; solid-state properties · ~21 KB embedded dataset · Live OS Light/Dark theme sync
</p>

</div>

---

## Preview

<table>
  <tr>
    <td align="center"><strong>Dark Mode</strong> — Cohesive Energy across all elements</td>
    <td align="center"><strong>Light Mode</strong> — Subset-rescaled 3d Transition Metals</td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/dark-mode.png" alt="LitePT Dark Mode" /></td>
    <td><img src="assets/screenshots/light-mode.png" alt="LitePT Light Mode" /></td>
  </tr>
</table>

---

## Features

- **Ultra-Lightweight Footprint**: All 118 elements and 65+ physical/solid-state properties are compiled into a single **21 KB** embedded dataset (`elements.json.gz`). Linux `.deb` and `.rpm` packages are **~45 KB** with only `python3` and `python3-pyqt6` as runtime dependencies.
- **Interactive Periodic Heatmap**: 7 perceptual/scientific colormaps (`viridis`, `plasma`, `cividis`, `inferno`, `YlGnBu`, `bwr`, `coolwarm`), optional **Log10** scaling, **2–98% outlier clipping**, and **Subset Rescaling** to compare selected element groups at full contrast.
- **Side-by-Side Comparison**: Click individual elements or use **Quick Select** chips (`3d TM`, `4d TM`, `5d TM`, `Alkali`, `Halogens`, `Lanthanides`, etc.) to populate a sortable horizontal bar chart, multi-property comparison table, and searchable **Element Inspector**.
- **One-Click CSV Export**: Copy selected elements and all 65+ properties straight to the clipboard or save to `.csv`.
- **Native Look & Live Theme Sync**: Automatically follows GNOME/Wayland/KDE/Windows Light & Dark mode in real time, with manual `Auto / Light / Dark` override.

---

## Install

Download the latest release asset for your OS from the [**Releases page**](https://github.com/SWeav02/litept/releases/latest).

### Debian / Ubuntu (`.deb`)

```bash
sudo apt install ./litept_*_all.deb
```

### Fedora / RHEL (`.rpm`)

```bash
sudo dnf install ./litept-*.noarch.rpm
```

### Windows (`.exe`)

1. Download `litept-<version>-windows-setup.exe` from the [latest release](https://github.com/SWeav02/litept/releases/latest).
2. Run the installer (per-user install by default; no administrator prompt required).
3. Launch **LitePT** from the Start Menu.

### Run from Source

```bash
# Using uv (no global install needed)
uv run --with PyQt6 --python 3.12 python -m litept

# Or with system Python + PyQt6
PYTHONPATH=src python3 -m litept
```

---

## Uninstall

- **Debian / Ubuntu**:
  ```bash
  sudo apt remove litept
  ```
- **Fedora / RHEL**:
  ```bash
  sudo dnf remove litept
  ```
- **Windows**:
  Open **Settings → Apps → Installed Apps → LitePT → Uninstall** (or use **Uninstall LitePT** in the Start Menu).

---

## Usage

Launch **LitePT** from your application menu / Start Menu, or from a terminal:

```bash
litept                  # Launch with live OS theme sync (Auto)
litept --theme dark     # Force dark mode
litept --theme light    # Force light mode
litept --version        # Show installed version
litept --self-test      # Run headless startup & data integrity check
```

### Quick Tips

| Action | How |
| --- | --- |
| **Change property** | Use the searchable **Property** dropdown (type to filter by name or category) |
| **Select elements** | Click tiles on the periodic table, press `Enter` in **Find element** (`Fe`, `26`, `Tungsten`), or click a **Quick Select** chip |
| **Rescale colors to selection** | Switch from **Bulk (All)** to **Compare Selected** |
| **Inspect all properties** | Hover any element tile and open the **Element Inspector** tab |
| **Export data** | Click **Copy CSV** or **Export CSV...** in the **Comparison Table** tab |

---

## Automated Maintenance & Releases

Because elemental physical constants rarely change, LitePT uses an automated GitHub Actions pipeline to stay healthy across OS updates:

- **CI (`ci.yml`)**: Runs `pytest` and headless Qt6 rendering checks (`litept --self-test`) on Linux and Windows on every push and PR.
- **OS Compatibility Monitor (`os-compat.yml`)**: Runs monthly against fresh `debian:stable`, `debian:testing`, `ubuntu:latest`, and `fedora:latest` containers. If an OS update breaks the latest release and `main` builds cleanly, it automatically bumps the patch version and triggers a new release; otherwise it opens a tracked `os-compatibility` issue.
- **Automated Releases (`release.yml`)**: Builds, smoke-tests, and attaches `.deb`, `.rpm`, Windows `-setup.exe`, and `SHA256SUMS.txt` on every `v*.*.*` tag.

---

## License

Released under the [MIT License](LICENSE). Elemental data derived from the [mendeleev](https://github.com/lmmentel/mendeleev) dataset (MIT) and standard solid-state reference tables (Kittel / CRC).
