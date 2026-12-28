#!/usr/bin/env bash
# Builds LitePT.app and wraps it into a compressed macOS disk image (.dmg).
# Output: dist/litept-<version>-macos.dmg

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

VERSION="${1:-$(python3 -c "import re, pathlib; print(re.search(r'__version__\s*=\s*\"([^\"]+)\"', (pathlib.Path('${ROOT_DIR}/src/litept/__init__.py')).read_text()).group(1))")}"
export LITEPT_VERSION="${VERSION}"

ICONSET="${ROOT_DIR}/build/litept.iconset"
rm -rf "${ICONSET}" "${ROOT_DIR}/build/litept.icns"
mkdir -p "${ICONSET}"

# Generate native macOS .icns from assets/litept.png using built-in sips + iconutil
for sz in 16 32 64 128 256; do
    sips -z "${sz}" "${sz}" "${ROOT_DIR}/assets/litept.png" --out "${ICONSET}/icon_${sz}x${sz}.png" >/dev/null
done
cp "${ICONSET}/icon_32x32.png" "${ICONSET}/icon_16x16@2x.png"
cp "${ICONSET}/icon_64x64.png" "${ICONSET}/icon_32x32@2x.png"
cp "${ICONSET}/icon_256x256.png" "${ICONSET}/icon_128x128@2x.png"
iconutil -c icns "${ICONSET}" -o "${ROOT_DIR}/build/litept.icns"

# Build LitePT.app with PyInstaller
pyinstaller --noconfirm "${SCRIPT_DIR}/litept.spec"

# Smoke-test the bundled app binary
"${ROOT_DIR}/dist/LitePT.app/Contents/MacOS/LitePT" --self-test

# Create drag-to-Applications .dmg
DMG_STAGE="${ROOT_DIR}/build/dmg_stage"
rm -rf "${DMG_STAGE}"
mkdir -p "${DMG_STAGE}"
cp -a "${ROOT_DIR}/dist/LitePT.app" "${DMG_STAGE}/LitePT.app"
ln -s /Applications "${DMG_STAGE}/Applications"

OUT_DMG="${ROOT_DIR}/dist/litept-${VERSION}-macos.dmg"
rm -f "${OUT_DMG}"
hdiutil create \
    -volname "LitePT ${VERSION}" \
    -srcfolder "${DMG_STAGE}" \
    -ov \
    -format UDZO \
    "${OUT_DMG}"

rm -rf "${DMG_STAGE}" "${ICONSET}"
ls -lh "${OUT_DMG}"
