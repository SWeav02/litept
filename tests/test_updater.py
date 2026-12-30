"""Unit tests for LitePT OS-aware update checker and security validations."""

from __future__ import annotations

from litept.updater import (
    detect_platform_package,
    download_and_launch_update,
    is_newer_version,
    parse_version,
    select_asset_for_platform,
)


def test_version_comparison() -> None:
    assert parse_version("v1.2.3") == (1, 2, 3)
    assert parse_version("1.0.0") == (1, 0, 0)
    assert is_newer_version("1.0.1", "1.0.0") is True
    assert is_newer_version("v1.1.0", "1.0.9") is True
    assert is_newer_version("2.0", "1.9.9") is True
    assert is_newer_version("1.0.0", "1.0.0") is False
    assert is_newer_version("0.9.9", "1.0.0") is False


def test_platform_detection_and_asset_selection() -> None:
    plat = detect_platform_package()
    assert plat["os"] in ("linux", "windows", "macos")
    assert plat["label"]

    sample_assets = [
        {"name": "litept_1.1.0_all.deb", "browser_download_url": "https://github.com/SWeav02/litept/releases/download/v1.1.0/litept_1.1.0_all.deb", "size": 110000},
        {"name": "litept-1.1.0-1.noarch.rpm", "browser_download_url": "https://github.com/SWeav02/litept/releases/download/v1.1.0/litept-1.1.0-1.noarch.rpm", "size": 112000},
        {"name": "litept-1.1.0-1-any.pkg.tar.zst", "browser_download_url": "https://github.com/SWeav02/litept/releases/download/v1.1.0/litept-1.1.0-1-any.pkg.tar.zst", "size": 109000},
        {"name": "litept-1.1.0-windows-setup.exe", "browser_download_url": "https://github.com/SWeav02/litept/releases/download/v1.1.0/litept-1.1.0-windows-setup.exe", "size": 12000000},
        {"name": "litept-1.1.0-macos.dmg", "browser_download_url": "https://github.com/SWeav02/litept/releases/download/v1.1.0/litept-1.1.0-macos.dmg", "size": 13000000},
    ]

    assert select_asset_for_platform(sample_assets, {"ext": ".deb"})["name"] == "litept_1.1.0_all.deb"
    assert select_asset_for_platform(sample_assets, {"ext": ".rpm"})["name"] == "litept-1.1.0-1.noarch.rpm"
    assert select_asset_for_platform(sample_assets, {"ext": ".pkg.tar.zst"})["name"] == "litept-1.1.0-1-any.pkg.tar.zst"
    assert select_asset_for_platform(sample_assets, {"ext": ".exe"})["name"] == "litept-1.1.0-windows-setup.exe"
    assert select_asset_for_platform(sample_assets, {"ext": ".dmg"})["name"] == "litept-1.1.0-macos.dmg"


def test_download_rejects_untrusted_host_and_traversal() -> None:
    res_host = download_and_launch_update("https://evil.example.com/litept.deb", "litept.deb")
    assert res_host["ok"] is False and "untrusted" in res_host["error"].lower()

    res_path = download_and_launch_update(
        "https://github.com/SWeav02/litept/releases/download/v1.1.0/litept.deb",
        "../litept.deb",
    )
    assert res_path["ok"] is False and "invalid" in res_path["error"].lower()
