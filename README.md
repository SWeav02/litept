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
  <strong>An ultra-lightweight, offline periodic table visualizer &amp; materials property explorer.</strong><br />
  118 elements · 70+ elemental, structural &amp; solid-state properties · 23 KB embedded dataset · OS-native WebView (zero Qt6 bloat)
</p>

</div>

---

## Preview

<table>
  <tr>
    <td align="center"><strong>Heatmap (Dark Mode)</strong> — Cohesive Energy</td>
    <td align="center"><strong>Proportional Balls (Light Mode)</strong> — Atomic Radius</td>
  </tr>
  <tr>
    <td><img src="assets/screenshots/dark-mode.png" alt="LitePT Dark Mode Heatmap" /></td>
    <td><img src="assets/screenshots/light-mode.png" alt="LitePT Light Mode Proportional Balls" /></td>
  </tr>
  <tr>
    <td colspan="2" align="center"><strong>Discrete Structural View</strong> — Space Groups colored by parent Crystal System</td>
  </tr>
  <tr>
    <td colspan="2"><img src="assets/screenshots/spacegroup-mode.png" alt="LitePT Space Group View" /></td>
  </tr>
</table>

---

## Features

- **Ultra-Lightweight & OS-Maintained Backend**: Powered by the native WebView already pre-installed and maintained by your OS (**WebKitGTK 4.1** on Debian/Ubuntu/Fedora GNOME, **Microsoft Edge WebView2** on Windows 10/11). No 100 MB Qt6 runtime required; Linux `.deb`/`.rpm` packages are **~48 KB** with an embedded **23 KB** dataset (`elements.json.gz`).
- **Multiple Visualization Modes**: Switch seamlessly between **Heatmap** (perceptual colormap fill), **Balls** (area-proportional shaded spheres scaled by magnitude), and **Color + Size** (hybrid spheres colored by the active colormap), with optional **Log10** scaling, **2–98% outlier clipping**, and **Subset Rescaling**.
- **Discrete Structural Properties**: Explore non-trend properties including **Space Group** (Hermann–Mauguin symbol + ITA number, color-coded by parent **Crystal System** so structural families cluster cleanly), **Crystal System**, **Magnetic Ordering (298 K)**, **Standard Phase (STP)**, and **Radioactivity**. Click any legend swatch to select all matching elements.
- **Remembers Your Session**: Automatically restores your last selected property, colormap, visualization mode, selected elements, theme preference, and window size on every launch.
- **Built-in Scientific Citations (`ⓘ Sources`)**: One-click references modal listing all primary data sources (IUPAC, NIST ASD, Kittel, CRC Handbook, International Tables for Crystallography / ICSD, Pyykkö, Rahm, Miedema, `mendeleev`) with clickable links and **Copy Citations**.
- **Side-by-Side Comparison & CSV Export**: Quick-select chips (`3d TM`, `4d TM`, `5d TM`, `Alkali`, `Halogens`, `Lanthanides`, etc.), sortable comparison table, searchable Element Inspector, and one-click CSV copy/export.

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
2. Run the installer (per-user install by default; uses pre-installed Edge WebView2).
3. Launch **LitePT** from the Start Menu.

### Run from Source

```bash
# Linux (uses pre-installed system python3-gi + WebKitGTK 4.1)
PYTHONPATH=src python3 -m litept

# Windows
pip install pywebview
python -m litept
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
litept                  # Launch and restore your previous session
litept --theme dark     # Force dark mode for this session
litept --theme light    # Force light mode for this session
litept --version        # Show installed version
litept --self-test      # Run headless dataset, persistence & WebView backend check
```

### Quick Tips

| Action | How |
| --- | --- |
| **Switch visualization** | Toggle **Heatmap**, **Balls**, or **Color+Size** in the top toolbar |
| **Explore discrete properties** | Pick **Space Group**, **Crystal System**, **Magnetic Ordering**, **Standard Phase**, or **Radioactivity** — click any legend swatch to select that entire group |
| **Select elements** | Click tiles, press `Enter` in **Find Fe, 26...**, or click a **Quick Select** chip |
| **Rescale to selection** | Switch **Bulk** → **Selected** |
| **View data citations** | Click **`ⓘ Sources`** in the top-right corner |
| **Export data** | Click **Copy CSV** or **Export CSV…** in the **Comparison Table** tab |

---

## Automated Maintenance & Releases

Because elemental physical constants rarely change, LitePT uses an automated GitHub Actions pipeline to stay healthy across OS updates:

- **CI (`ci.yml`)**: Runs `pytest`, `--self-test`, and `.deb` packaging verification on Linux and Windows on every push and PR.
- **OS Compatibility Monitor (`os-compat.yml`)**: Runs monthly against fresh `debian:stable`, `debian:testing`, `ubuntu:latest`, and `fedora:latest` containers. If an OS update breaks the latest release and `main` passes cleanly, it automatically bumps the patch version and triggers a new release; otherwise it opens a tracked `os-compatibility` issue.
- **Automated Releases (`release.yml`)**: Builds, smoke-tests, and attaches `.deb`, `.rpm`, Windows `-setup.exe`, and `SHA256SUMS.txt` on every `v*.*.*` tag.

---

## License

Released under the [MIT License](LICENSE). See the in-app **`ⓘ Sources`** modal for full scientific citations of all elemental, solid-state, and crystallographic datasets.
