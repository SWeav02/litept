"""OS-aware GitHub Releases update checker and downloader for PeriLens."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from perilens import APP_NAME, __version__

REPO_SLUG = "SWeav02/perilens"
LATEST_RELEASE_API = f"https://api.github.com/repos/{REPO_SLUG}/releases/latest"
RELEASES_PAGE_URL = f"https://github.com/{REPO_SLUG}/releases/latest"
ALLOWED_DOWNLOAD_PREFIXES = (
    f"https://github.com/{REPO_SLUG}/releases/download/",
    "https://objects.githubusercontent.com/",
    "https://release-assets.githubusercontent.com/",
)
MAX_NOTES_CHARS = 1800


def parse_version(version_str: str) -> Tuple[int, ...]:
    """Parse a semantic version string like 'v1.2.3' into an integer tuple."""
    cleaned = str(version_str or "").strip().lstrip("vV")
    cleaned = cleaned.split("-", 1)[0].split("+", 1)[0]
    parts = [int(p) for p in re.findall(r"\d+", cleaned)]
    return tuple(parts) if parts else (0,)


def is_newer_version(latest: str, current: str = __version__) -> bool:
    """Return True if `latest` is strictly newer than `current`."""
    lv = parse_version(latest)
    cv = parse_version(current)
    n = max(len(lv), len(cv))
    lv = lv + (0,) * (n - len(lv))
    cv = cv + (0,) * (n - len(cv))
    return lv > cv


def _read_linux_os_release() -> str:
    try:
        return Path("/etc/os-release").read_text(encoding="utf-8", errors="ignore").lower()
    except OSError:
        return ""


def detect_platform_package() -> Dict[str, str]:
    """Detect the current OS and preferred release package format."""
    if sys.platform == "win32":
        return {
            "os": "windows",
            "format": "exe",
            "ext": ".exe",
            "label": "Windows Installer (.exe)",
            "installCmd": "",
        }
    if sys.platform == "darwin":
        return {
            "os": "macos",
            "format": "dmg",
            "ext": ".dmg",
            "label": "macOS Disk Image (.dmg)",
            "installCmd": "",
        }

    os_rel = _read_linux_os_release()
    if any(k in os_rel for k in ("debian", "ubuntu", "linuxmint", "pop", "elementary", "kali")) or shutil.which("dpkg"):
        return {
            "os": "linux",
            "format": "deb",
            "ext": ".deb",
            "label": "Debian / Ubuntu (.deb)",
            "installCmd": "sudo apt install ./{filename}",
        }
    if any(k in os_rel for k in ("fedora", "rhel", "centos", "rocky", "almalinux", "opensuse")) or shutil.which("rpm"):
        return {
            "os": "linux",
            "format": "rpm",
            "ext": ".rpm",
            "label": "Fedora / RHEL (.rpm)",
            "installCmd": "sudo dnf install ./{filename}",
        }
    if any(k in os_rel for k in ("arch", "manjaro", "endeavouros", "cachyos")) or shutil.which("pacman"):
        return {
            "os": "linux",
            "format": "arch",
            "ext": ".pkg.tar.zst",
            "label": "Arch Linux (.pkg.tar.zst)",
            "installCmd": "sudo pacman -U ./{filename}",
        }
    return {
        "os": "linux",
        "format": "unknown",
        "ext": "",
        "label": "Linux",
        "installCmd": "",
    }


def select_asset_for_platform(
    assets: List[Dict[str, Any]],
    plat: Dict[str, str],
) -> Optional[Dict[str, Any]]:
    """Select the matching OS release asset from GitHub release assets."""
    ext = plat.get("ext", "")
    if not ext:
        return None
    for a in assets:
        name = str(a.get("name", ""))
        url = str(a.get("browser_download_url", ""))
        if name.endswith(ext) and url.startswith("https://"):
            return {
                "name": name,
                "url": url,
                "size": int(a.get("size", 0) or 0),
                "sha256": None,
            }
    return None


def _http_get_text(url: str, timeout: float = 6.0) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"{APP_NAME}/{__version__}",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _fetch_sha256_for_asset(
    assets: List[Dict[str, Any]],
    asset_name: str,
    timeout: float = 5.0,
) -> Optional[str]:
    sums_url = None
    for a in assets:
        if str(a.get("name", "")) == "SHA256SUMS.txt":
            sums_url = str(a.get("browser_download_url", ""))
            break
    if not sums_url or not sums_url.startswith("https://"):
        return None
    try:
        text = _http_get_text(sums_url, timeout=timeout)
        for line in text.splitlines():
            parts = line.strip().split()
            if len(parts) >= 2 and parts[-1].lstrip("*") == asset_name and re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
                return parts[0].lower()
    except Exception:
        pass
    return None


def _trim_notes(body: str) -> str:
    text = str(body or "").strip()
    if len(text) <= MAX_NOTES_CHARS:
        return text
    return text[:MAX_NOTES_CHARS].rstrip() + "\n…"


def check_for_updates(timeout: float = 6.0) -> Dict[str, Any]:
    """Query GitHub Releases for the latest version, short release notes, and OS asset."""
    plat = detect_platform_package()
    try:
        raw = _http_get_text(LATEST_RELEASE_API, timeout=timeout)
        data = json.loads(raw)
        latest = str(data.get("tag_name") or "").lstrip("vV")
        if not latest:
            raise ValueError("Latest release tag not found")

        assets = data.get("assets") or []
        asset = select_asset_for_platform(assets, plat)
        if asset is not None:
            asset["sha256"] = _fetch_sha256_for_asset(assets, asset["name"], timeout=min(timeout, 5.0))

        return {
            "ok": True,
            "currentVersion": __version__,
            "latestVersion": latest,
            "updateAvailable": is_newer_version(latest, __version__),
            "publishedAt": str(data.get("published_at") or ""),
            "releaseName": str(data.get("name") or f"{APP_NAME} v{latest}"),
            "releaseUrl": str(data.get("html_url") or RELEASES_PAGE_URL),
            "notes": _trim_notes(data.get("body") or ""),
            "platform": plat,
            "asset": asset,
        }
    except urllib.error.HTTPError as exc:
        msg = f"GitHub API HTTP {exc.code}"
        if exc.code == 404:
            msg = "No published GitHub release found yet"
        elif exc.code == 403:
            msg = "GitHub API rate limit reached — try again later"
        return {
            "ok": False,
            "currentVersion": __version__,
            "platform": plat,
            "releaseUrl": RELEASES_PAGE_URL,
            "error": msg,
        }
    except Exception as exc:
        return {
            "ok": False,
            "currentVersion": __version__,
            "platform": plat,
            "releaseUrl": RELEASES_PAGE_URL,
            "error": f"Unable to check for updates ({exc})",
        }


def _choose_download_dir() -> Path:
    downloads = Path.home() / "Downloads"
    if downloads.is_dir() and os.access(downloads, os.W_OK):
        return downloads
    fallback = Path(tempfile.gettempdir()) / "perilens-updates"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def download_and_launch_update(
    download_url: str,
    filename: str,
    expected_sha256: Optional[str] = None,
    timeout: float = 90.0,
) -> Dict[str, Any]:
    """Download a verified GitHub release asset and hand it off to the OS installer."""
    safe_name = Path(str(filename or "")).name
    if not safe_name or safe_name != filename:
        return {"ok": False, "error": "Invalid update filename"}
    if not str(download_url).startswith(ALLOWED_DOWNLOAD_PREFIXES):
        return {"ok": False, "error": "Refused download from untrusted host"}

    dest_dir = _choose_download_dir()
    dest_path = dest_dir / safe_name
    part_path = dest_dir / f"{safe_name}.part"

    try:
        req = urllib.request.Request(download_url, headers={"User-Agent": f"{APP_NAME}/{__version__}"})
        hasher = hashlib.sha256()
        with urllib.request.urlopen(req, timeout=timeout) as resp, part_path.open("wb") as fh:
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                fh.write(chunk)
                hasher.update(chunk)

        actual_sha = hasher.hexdigest().lower()
        if expected_sha256 and actual_sha != expected_sha256.lower():
            part_path.unlink(missing_ok=True)
            return {
                "ok": False,
                "error": "SHA-256 verification failed — downloaded file was discarded",
            }

        part_path.replace(dest_path)
    except Exception as exc:
        part_path.unlink(missing_ok=True)
        return {"ok": False, "error": f"Download failed ({exc})"}

    plat = detect_platform_package()
    install_cmd = plat.get("installCmd", "").format(filename=safe_name) if plat.get("installCmd") else ""
    launched = False

    try:
        if sys.platform == "win32":
            os.startfile(str(dest_path))  # type: ignore[attr-defined]
            launched = True
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(dest_path)])
            launched = True
        elif shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", str(dest_path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            launched = True
    except Exception:
        launched = False

    return {
        "ok": True,
        "path": str(dest_path),
        "filename": safe_name,
        "sha256Verified": bool(expected_sha256),
        "launched": launched,
        "installCmd": install_cmd,
    }
