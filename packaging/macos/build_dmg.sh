#!/usr/bin/env bash
# Builds PeriLens.app and wraps it into a compressed macOS disk image (.dmg).
# Output: dist/perilens-<version>-macos.dmg

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

VERSION="${1:-$(python3 -c "import re, pathlib; print(re.search(r'__version__\s*=\s*\"([^\"]+)\"', (pathlib.Path('${ROOT_DIR}/src/perilens/__init__.py')).read_text()).group(1))")}"
export PERILENS_VERSION="${VERSION}"

ICONSET="${ROOT_DIR}/build/perilens.iconset"
rm -rf "${ICONSET}" "${ROOT_DIR}/build/perilens.icns"
mkdir -p "${ICONSET}"

# Generate native macOS .icns from assets/perilens.png using built-in sips + iconutil
for sz in 16 32 64 128 256; do
    sips -z "${sz}" "${sz}" "${ROOT_DIR}/assets/perilens.png" --out "${ICONSET}/icon_${sz}x${sz}.png" >/dev/null
done
cp "${ICONSET}/icon_32x32.png" "${ICONSET}/icon_16x16@2x.png"
cp "${ICONSET}/icon_64x64.png" "${ICONSET}/icon_32x32@2x.png"
cp "${ICONSET}/icon_256x256.png" "${ICONSET}/icon_128x128@2x.png"
iconutil -c icns "${ICONSET}" -o "${ROOT_DIR}/build/perilens.icns"

# Build PeriLens.app with PyInstaller
pyinstaller --noconfirm "${SCRIPT_DIR}/perilens.spec"

# Smoke-test the bundled app binary
"${ROOT_DIR}/dist/PeriLens.app/Contents/MacOS/PeriLens" --self-test

# Create drag-to-Applications .dmg
DMG_STAGE="${ROOT_DIR}/build/dmg_stage"
rm -rf "${DMG_STAGE}"
mkdir -p "${DMG_STAGE}"
cp -a "${ROOT_DIR}/dist/PeriLens.app" "${DMG_STAGE}/PeriLens.app"
ln -s /Applications "${DMG_STAGE}/Applications"

OUT_DMG="${ROOT_DIR}/dist/perilens-${VERSION}-macos.dmg"
rm -f "${OUT_DMG}"
hdiutil create \
    -volname "PeriLens ${VERSION}" \
    -srcfolder "${DMG_STAGE}" \
    -ov \
    -format UDZO \
    "${OUT_DMG}"

rm -rf "${DMG_STAGE}" "${ICONSET}"
ls -lh "${OUT_DMG}"
