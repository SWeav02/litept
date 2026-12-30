#!/usr/bin/env bash
# Builds a lightweight, standalone Debian/Ubuntu (.deb) package for PeriLens.
# Uses pre-installed GTK3 + WebKitGTK 4.1 (zero PyQt6 bloat).
# Output: dist/perilens_<version>_all.deb

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

PKG_NAME="perilens"
VERSION="${1:-$(python3 -c "import re, pathlib; print(re.search(r'__version__\s*=\s*\"([^\"]+)\"', (pathlib.Path('${ROOT_DIR}/src/perilens/__init__.py')).read_text()).group(1))")}"
ARCH="all"

STAGE_DIR="${ROOT_DIR}/build/deb_stage/${PKG_NAME}_${VERSION}_${ARCH}"
DIST_DIR="${ROOT_DIR}/dist"
OUT_DEB="${DIST_DIR}/${PKG_NAME}_${VERSION}_${ARCH}.deb"

mkdir -p "${DIST_DIR}"
rm -rf "${STAGE_DIR}"
mkdir -p \
    "${STAGE_DIR}/DEBIAN" \
    "${STAGE_DIR}/usr/bin" \
    "${STAGE_DIR}/usr/share/${PKG_NAME}" \
    "${STAGE_DIR}/usr/share/applications" \
    "${STAGE_DIR}/usr/share/icons/hicolor/scalable/apps" \
    "${STAGE_DIR}/usr/share/icons/hicolor/256x256/apps"

# 1. Python package + embedded dataset + compacted static web UI (exclude __pycache__)
cp -a "${ROOT_DIR}/src/perilens" "${STAGE_DIR}/usr/share/${PKG_NAME}/perilens"
python3 "${ROOT_DIR}/scripts/build_web.py" --compact-dir "${STAGE_DIR}/usr/share/${PKG_NAME}/perilens/web"
find "${STAGE_DIR}/usr/share/${PKG_NAME}" -type d -name "__pycache__" -exec rm -rf {} +
find "${STAGE_DIR}/usr/share/${PKG_NAME}" -type f -name "*.pyc" -delete

# 2. Launcher wrapper in /usr/bin
cat > "${STAGE_DIR}/usr/bin/${PKG_NAME}" << 'EOF'
#!/usr/bin/env bash
export PYTHONPATH="/usr/share/perilens${PYTHONPATH:+:$PYTHONPATH}"
exec /usr/bin/python3 -m perilens "$@"
EOF
chmod 0755 "${STAGE_DIR}/usr/bin/${PKG_NAME}"

# 3. Icons & Desktop Entry
install -m 0644 "${ROOT_DIR}/assets/logo.svg" "${STAGE_DIR}/usr/share/icons/hicolor/scalable/apps/${PKG_NAME}.svg"
install -m 0644 "${ROOT_DIR}/assets/perilens.png" "${STAGE_DIR}/usr/share/icons/hicolor/256x256/apps/${PKG_NAME}.png"
install -m 0644 "${SCRIPT_DIR}/perilens.desktop" "${STAGE_DIR}/usr/share/applications/${PKG_NAME}.desktop"

# 4. Post-install & post-remove hooks for desktop/icon caches
cat > "${STAGE_DIR}/DEBIAN/postinst" << 'EOF'
#!/usr/bin/env bash
set -e
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi
EOF
chmod 0755 "${STAGE_DIR}/DEBIAN/postinst"

cat > "${STAGE_DIR}/DEBIAN/postrm" << 'EOF'
#!/usr/bin/env bash
set -e
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor || true
fi
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications || true
fi
EOF
chmod 0755 "${STAGE_DIR}/DEBIAN/postrm"

# 5. DEBIAN/control
INSTALLED_KB="$(du -sk "${STAGE_DIR}/usr" | awk '{print $1}')"
cat > "${STAGE_DIR}/DEBIAN/control" << EOF
Package: ${PKG_NAME}
Version: ${VERSION}
Section: science
Priority: optional
Architecture: ${ARCH}
Installed-Size: ${INSTALLED_KB}
Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-3.0, gir1.2-webkit2-4.1
Homepage: https://github.com/SWeav02/perilens
Maintainer: SWeav02 <https://github.com/SWeav02/perilens/issues>
Description: Lightweight Periodic Table Elemental & Solid-State Heatmap GUI
 Visualize heatmaps and proportional-ball charts of 82+ elemental, structural,
 and solid-state properties across all 118 elements, including 15 interactive
 Explore models (Powder XRD, X-ray/Moseley, Emission Spectra, NMR, Nuclear B/A,
 Ashby Maps, Galvanic Matrix, Reservoir Spidergram, Dosage Window, Pourbaix,
 P-T Phase, Vapor Pressure, Debye Cv(T), IE Steps, and Alloy/Miedema Phase).
 Uses the OS-maintained WebKitGTK WebView with an embedded ~58 KB dataset.
EOF

dpkg-deb --build --root-owner-group "${STAGE_DIR}" "${OUT_DEB}"
rm -rf "${ROOT_DIR}/build/deb_stage"

echo "Built: ${OUT_DEB} ($(du -h "${OUT_DEB}" | awk '{print $1}'))"
