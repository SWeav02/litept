#!/usr/bin/env bash
# Builds a lightweight, noarch Fedora/RHEL (.rpm) package for PeriLens.
# Output: dist/perilens-<version>-1.noarch.rpm

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

PKG_NAME="perilens"
VERSION="${1:-$(python3 -c "import re, pathlib; print(re.search(r'__version__\s*=\s*\"([^\"]+)\"', (pathlib.Path('${ROOT_DIR}/src/perilens/__init__.py')).read_text()).group(1))")}"

RPM_TOP="${ROOT_DIR}/build/rpmbuild"
DIST_DIR="${ROOT_DIR}/dist"

mkdir -p "${DIST_DIR}"
rm -rf "${RPM_TOP}"
mkdir -p "${RPM_TOP}"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}

TAR_STAGE="${RPM_TOP}/SOURCES/${PKG_NAME}-${VERSION}"
mkdir -p "${TAR_STAGE}"
cp -a "${ROOT_DIR}/src" "${ROOT_DIR}/assets" "${ROOT_DIR}/packaging" "${ROOT_DIR}/LICENSE" "${ROOT_DIR}/README.md" "${TAR_STAGE}/"
mkdir -p "${TAR_STAGE}/scripts"
cp -a "${ROOT_DIR}/scripts/build_web.py" "${TAR_STAGE}/scripts/"
find "${TAR_STAGE}" -type d -name "__pycache__" -exec rm -rf {} +
find "${TAR_STAGE}" -type f -name "*.pyc" -delete

tar -C "${RPM_TOP}/SOURCES" -czf "${RPM_TOP}/SOURCES/${PKG_NAME}-${VERSION}.tar.gz" "${PKG_NAME}-${VERSION}"
rm -rf "${TAR_STAGE}"

cp "${SCRIPT_DIR}/perilens.spec" "${RPM_TOP}/SPECS/perilens.spec"

rpmbuild -bb \
    --define "_topdir ${RPM_TOP}" \
    --define "pkg_version ${VERSION}" \
    "${RPM_TOP}/SPECS/perilens.spec"

cp "${RPM_TOP}/RPMS/noarch/${PKG_NAME}-${VERSION}-1"*.noarch.rpm "${DIST_DIR}/"
rm -rf "${RPM_TOP}"

ls -lh "${DIST_DIR}/${PKG_NAME}-${VERSION}-1"*.noarch.rpm
