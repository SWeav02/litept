# Changelog

All notable changes to **LitePT** are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

> **Release Notes Tip:** When tagging a release `vX.Y.Z`, the GitHub Release workflow automatically extracts the `## [X.Y.Z]` section below as the short release notes shown on GitHub Releases and inside LitePT's built-in updater.

## [Unreleased]

### Added
- Built-in OS-aware update checker & updater (`.deb`, `.rpm`, `.pkg.tar.zst`, `.exe`, `.dmg`) with SHA-256 verification, short release notes viewer, daily background check toggle, and `--check-update` CLI flag.
- Long-term support documentation (`CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`) and automated Dependabot checks for GitHub Actions.

### Changed
- Pre-encoded `elements.json.gz` (Schema v5) in columnar JSON with embedded colormaps and citations, cutting dataset size and speeding up startup HTML assembly ~4×.
- Added shared build-time CSS/JS/HTML compaction to all desktop packagers.
- Removed unused legacy Python math/CSV helpers from `litept.data`.

### Fixed
- Eliminated sidepanel & split-pane resize lag via `requestAnimationFrame` throttling, cached drag bounds, deferred SVG redraws, and CSS containment during drag.

## [1.0.0] - 2026-12-28

### Added
- Full-screen interactive Periodic Table with **Heatmap**, **Proportional Size**, and **Color + Size** visualization modes across 118 elements and 67+ elemental, structural, and solid-state properties.
- Collapsible dock panel (Bottom / Left / Right) with **Element Inspector**, **Interactive Plots** (Bar, Scatter, Periodic Trend, Histogram, Group Box Plot), **Comparison Table**, and **Thermodynamic Models** (Pourbaix, P–T Phase, Vapor Pressure, Debye $C_v(T)$, Hume–Rothery/Miedema Alloy Phase).
- Smart Omnibox search with chemical formula parsing (`Fe2O3`, `LiCoO2`, `Ti6Al4V`), live unit conversion, customizable themes/colormaps/shortcuts, and SVG/PNG/CSV export.
- Native offline installers for Debian/Ubuntu (`.deb`), Fedora/RHEL (`.rpm`), Arch Linux (`.pkg.tar.zst`), macOS (`.dmg`), Windows (`.exe`), and static GitHub Pages web bundle.
