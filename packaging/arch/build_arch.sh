#!/usr/bin/env bash
# Builds a lightweight Arch Linux (.pkg.tar.zst) package for PeriLens.
# Must be run as a non-root user on Arch Linux (makepkg requirement).
# Output: dist/perilens-<version>-1-any.pkg.tar.zst

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

PKG_NAME="perilens"
VERSION="${1:-$(python3 -c "import re, pathlib; print(re.search(r'__version__\s*=\s*\"([^\"]+)\"', (pathlib.Path('${ROOT_DIR}/src/perilens/__init__.py')).read_text()).group(1))")}"

BUILD_DIR="${ROOT_DIR}/build/arch_stage"
DIST_DIR="${ROOT_DIR}/dist"

mkdir -p "${DIST_DIR}"
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}/${PKG_NAME}-${VERSION}"

cp -a "${ROOT_DIR}/src" "${ROOT_DIR}/assets" "${ROOT_DIR}/packaging" "${ROOT_DIR}/LICENSE" "${BUILD_DIR}/${PKG_NAME}-${VERSION}/"
mkdir -p "${BUILD_DIR}/${PKG_NAME}-${VERSION}/scripts"
cp -a "${ROOT_DIR}/scripts/build_web.py" "${BUILD_DIR}/${PKG_NAME}-${VERSION}/scripts/"
find "${BUILD_DIR}/${PKG_NAME}-${VERSION}" -type d -name "__pycache__" -exec rm -rf {} +
find "${BUILD_DIR}/${PKG_NAME}-${VERSION}" -type f -name "*.pyc" -delete

tar -C "${BUILD_DIR}" -czf "${BUILD_DIR}/${PKG_NAME}-${VERSION}.tar.gz" "${PKG_NAME}-${VERSION}"
rm -rf "${BUILD_DIR}/${PKG_NAME}-${VERSION}"

sed "s/\${PKG_VERSION:-1.0.0}/${VERSION}/g" "${SCRIPT_DIR}/PKGBUILD" > "${BUILD_DIR}/PKGBUILD"

(
    cd "${BUILD_DIR}"
    makepkg -f --noconfirm --nodeps
)

cp "${BUILD_DIR}/${PKG_NAME}-${VERSION}-1-any.pkg.tar.zst" "${DIST_DIR}/"
rm -rf "${BUILD_DIR}"

ls -lh "${DIST_DIR}/${PKG_NAME}-${VERSION}-1-any.pkg.tar.zst"
