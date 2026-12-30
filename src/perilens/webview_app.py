"""
Native System WebView shell for PeriLens.

- Linux (Debian/Ubuntu/Fedora): Uses pre-installed GTK 3 + WebKitGTK 4.1 (`python3-gi`).
- Windows 10/11: Uses pre-installed Microsoft Edge WebView2 via `pywebview`.
"""

from __future__ import annotations

import importlib.resources as pkg_resources
import json
import sys
import threading
from pathlib import Path
from typing import Any, Dict, Optional

from perilens import APP_ID, APP_TITLE, __version__
from perilens.data import read_embedded_payload_json
from perilens.settings import DEFAULT_SETTINGS, load_settings, save_settings
from perilens.updater import check_for_updates, detect_platform_package, download_and_launch_update

MIN_WINDOW_SIZE = (980, 640)


def _write_export_file(dest: str, content: str, encoding: str = "utf-8") -> None:
    path = Path(dest)
    if encoding == "base64":
        import base64
        path.write_bytes(base64.b64decode(content))
    else:
        path.write_text(content, encoding="utf-8")


def _open_external_url(url: str) -> None:
    if url.startswith(("https://", "http://")):
        import webbrowser
        webbrowser.open(url)


def _clamped_window_size(settings: Dict[str, Any]) -> tuple[int, int]:
    return (
        max(MIN_WINDOW_SIZE[0], int(settings.get("windowWidth", DEFAULT_SETTINGS["windowWidth"]))),
        max(MIN_WINDOW_SIZE[1], int(settings.get("windowHeight", DEFAULT_SETTINGS["windowHeight"]))),
    )


def _read_web_asset(filename: str) -> str:
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidate = Path(meipass) / "perilens" / "web" / filename
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    return pkg_resources.files("perilens.web").joinpath(filename).read_text(encoding="utf-8")


def _find_icon_path() -> Optional[Path]:
    candidates = [
        Path(f"/usr/share/icons/hicolor/256x256/apps/{APP_ID}.png"),
        Path(__file__).resolve().parent.parent.parent / "assets" / f"{APP_ID}.png",
    ]
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.insert(0, Path(meipass) / "assets" / f"{APP_ID}.png")
    for p in candidates:
        if p.is_file():
            return p
    return None


def _resolve_initial_theme(settings: Dict[str, Any]) -> tuple[bool, str]:
    """Return (is_dark, bg_hex) for initial window/WebView paint before JS runs."""
    tmode = str(settings.get("themeMode", "auto") or "auto")
    if tmode == "dark":
        return True, "#0B1220"
    if tmode == "light":
        return False, "#DFE4EC"
    if tmode.startswith("custom:"):
        name = tmode[7:]
        custom = (settings.get("customThemes") or {}).get(name)
        if isinstance(custom, dict):
            is_dark = bool(custom.get("dark", True))
            bg = (custom.get("vars") or {}).get("--bg") or ("#0B1220" if is_dark else "#DFE4EC")
            return is_dark, str(bg)
        # Known light built-in themes
        is_light = any(k in name.lower() for k in ("light", "latte", "dawn"))
        return (not is_light), ("#DFE4EC" if is_light else "#0B1220")
    # "auto": probe GTK dark preference on Linux if available
    if sys.platform.startswith("linux"):
        try:
            import gi
            gi.require_version("Gtk", "3.0")
            from gi.repository import Gtk  # type: ignore[import-untyped]
            gs = Gtk.Settings.get_default()
            if gs is not None:
                prefer_dark = bool(gs.get_property("gtk-application-prefer-dark-theme"))
                theme_name = str(gs.get_property("gtk-theme-name") or "").lower()
                if prefer_dark or "dark" in theme_name:
                    return True, "#0B1220"
        except Exception:
            pass
    return False, "#DFE4EC"


def build_app_html(
    settings_override: Optional[Dict[str, Any]] = None,
    theme_override: Optional[str] = None,
    settings: Optional[Dict[str, Any]] = None,
) -> str:
    """Assemble a self-contained offline HTML document with embedded CSS, JS, and dataset."""
    cfg = dict(settings) if settings is not None else load_settings()
    if settings_override:
        cfg.update(settings_override)
    if theme_override and theme_override in ("auto", "light", "dark"):
        cfg["themeMode"] = theme_override

    # Splice pre-encoded columnar dataset JSON directly (avoids parse + re-serialize on launch)
    raw_data_json = read_embedded_payload_json().replace("</", "<\\/")
    meta_json = json.dumps(
        {
            "version": __version__,
            "settings": cfg,
            "platform": sys.platform,
            "platformPackage": detect_platform_package(),
        },
        separators=(",", ":"),
        ensure_ascii=False,
    ).replace("</", "<\\/")

    html_tpl = _read_web_asset("index.html")
    css = _read_web_asset("style.css")
    diagrams_js = _read_web_asset("diagrams.js")
    js = _read_web_asset("app.js")

    tmode = str(cfg.get("themeMode", "auto") or "auto")
    if tmode != "auto":
        is_dark, bg_hex = _resolve_initial_theme(cfg)
        theme_attr = "dark" if is_dark else "light"
        html_tpl = html_tpl.replace(
            '<html lang="en">',
            f'<html lang="en" data-theme="{theme_attr}" style="background:{bg_hex}">',
            1,
        )

    return (
        html_tpl
        .replace("/*__PERILENS_CSS__*/", css)
        .replace("/*__PERILENS_BOOTSTRAP__*/", f"window.__PERILENS_BOOTSTRAP__ = Object.assign({raw_data_json},{meta_json});")
        .replace("/*__PERILENS_JS__*/", diagrams_js + "\n" + js)
    )


def _run_linux_webkit(html: str, settings: Dict[str, Any]) -> int:
    import gi

    gi.require_version("Gdk", "3.0")
    gi.require_version("Gtk", "3.0")
    gi.require_version("WebKit2", "4.1")
    from gi.repository import Gdk, GLib, Gtk, WebKit2  # type: ignore[import-untyped]

    GLib.set_prgname(APP_ID)
    GLib.set_application_name("PeriLens")

    gtk_settings = Gtk.Settings.get_default()
    if gtk_settings is not None:
        tmode = settings.get("themeMode", "auto")
        if tmode == "dark":
            gtk_settings.set_property("gtk-application-prefer-dark-theme", True)
        elif tmode == "light":
            gtk_settings.set_property("gtk-application-prefer-dark-theme", False)

    win = Gtk.Window(title=APP_TITLE)
    win.set_wmclass(APP_ID, APP_ID)
    win.set_default_size(*_clamped_window_size(settings))
    win.set_size_request(*MIN_WINDOW_SIZE)

    icon_path = _find_icon_path()
    if icon_path:
        try:
            win.set_icon_from_file(str(icon_path))
        except Exception:
            pass

    ucm = WebKit2.UserContentManager()
    ucm.register_script_message_handler("perilens")

    webview_holder: Dict[str, Any] = {}

    def _eval_js_linux(js_code: str) -> None:
        def _run() -> bool:
            wv = webview_holder.get("webview")
            if wv is not None:
                if hasattr(wv, "evaluate_javascript"):
                    wv.evaluate_javascript(js_code, -1, None, None, None, None, None)
                else:
                    wv.run_javascript(js_code, None, None, None)
            return False
        GLib.idle_add(_run)

    def on_js_message(_manager: Any, js_result: Any) -> None:
        try:
            raw = js_result.get_js_value().to_string()
            msg = json.loads(raw)
        except Exception:
            return
        action = msg.get("action")
        if action == "save_settings":
            save_settings(msg.get("data", {}))
        elif action == "set_theme":
            if gtk_settings is not None:
                is_dark = bool(msg.get("dark"))
                gtk_settings.set_property("gtk-application-prefer-dark-theme", is_dark)
        elif action == "copy_text":
            cb = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
            cb.set_text(str(msg.get("text", "")), -1)
            cb.store()
        elif action in ("export_csv", "export_file"):
            dialog = Gtk.FileChooserDialog(
                title="Save Export File",
                parent=win,
                action=Gtk.FileChooserAction.SAVE,
            )
            dialog.add_buttons(
                Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                Gtk.STOCK_SAVE, Gtk.ResponseType.OK,
            )
            dialog.set_do_overwrite_confirmation(True)
            dialog.set_current_name(str(msg.get("filename", "perilens_export.csv")))
            resp = dialog.run()
            if resp == Gtk.ResponseType.OK:
                dest = dialog.get_filename()
                if dest:
                    _write_export_file(dest, str(msg.get("content", "")), str(msg.get("encoding", "utf-8")))
            dialog.destroy()
        elif action == "open_url":
            _open_external_url(str(msg.get("url", "")))
        elif action == "check_updates":
            def _worker_check() -> None:
                res = check_for_updates()
                payload = json.dumps(res, ensure_ascii=False).replace("</", "<\\/")
                _eval_js_linux(f"window.__perilensUpdateResult && window.__perilensUpdateResult({payload});")
            threading.Thread(target=_worker_check, daemon=True).start()
        elif action == "install_update":
            url = str(msg.get("url", ""))
            filename = str(msg.get("filename", ""))
            sha256 = msg.get("sha256")
            def _worker_install() -> None:
                res = download_and_launch_update(url, filename, str(sha256) if sha256 else None)
                payload = json.dumps(res, ensure_ascii=False).replace("</", "<\\/")
                _eval_js_linux(f"window.__perilensInstallResult && window.__perilensInstallResult({payload});")
            threading.Thread(target=_worker_install, daemon=True).start()

    ucm.connect("script-message-received::perilens", on_js_message)

    webview = WebKit2.WebView.new_with_user_content_manager(ucm)
    webview_holder["webview"] = webview
    wk_settings = webview.get_settings()
    wk_settings.set_enable_developer_extras(False)
    wk_settings.set_enable_smooth_scrolling(True)

    # Paint initial window & WebView with the resolved theme background to prevent white flash
    _is_dark, init_bg = _resolve_initial_theme(settings)
    rgba = Gdk.RGBA()
    if rgba.parse(init_bg):
        webview.set_background_color(rgba)
        win.override_background_color(Gtk.StateFlags.NORMAL, rgba)

    # Suppress default browser context menu for native app feel
    webview.connect("context-menu", lambda *_args: True)

    webview.load_html(html, "perilens://app/")
    win.add(webview)

    def on_delete(_widget: Any, _event: Any) -> bool:
        w, h = win.get_size()
        save_settings({"windowWidth": w, "windowHeight": h})
        Gtk.main_quit()
        return False

    win.connect("delete-event", on_delete)
    win.show_all()
    Gtk.main()
    return 0


def _run_pywebview(html: str, settings: Dict[str, Any]) -> int:
    import webview  # type: ignore[import-untyped]

    window_holder: Dict[str, Any] = {}

    class BridgeApi:
        def save_settings(self, data: Dict[str, Any]) -> None:
            save_settings(data)

        def copy_text(self, text: str) -> None:
            import subprocess
            if sys.platform == "win32":
                try:
                    subprocess.run(["clip"], input=text.encode("utf-16le"), check=False)
                except Exception:
                    pass
            elif sys.platform == "darwin":
                try:
                    subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=False)
                except Exception:
                    pass

        def export_file(self, filename: str, content: str, encoding: str = "utf-8") -> bool:
            win = window_holder.get("win")
            if not win:
                return False
            result = win.create_file_dialog(
                webview.SAVE_DIALOG,
                save_filename=filename,
                file_types=("All Files (*.*)",),
            )
            if not result:
                return False
            dest = result[0] if isinstance(result, (list, tuple)) else result
            if dest:
                _write_export_file(dest, content, encoding)
                return True
            return False

        def export_csv(self, filename: str, content: str) -> bool:
            return self.export_file(filename, content, "utf-8")

        def open_url(self, url: str) -> None:
            _open_external_url(url)

        def check_updates(self) -> None:
            def _worker() -> None:
                res = check_for_updates()
                win = window_holder.get("win")
                if win:
                    payload = json.dumps(res, ensure_ascii=False).replace("</", "<\\/")
                    win.evaluate_js(f"window.__perilensUpdateResult && window.__perilensUpdateResult({payload});")
            threading.Thread(target=_worker, daemon=True).start()

        def install_update(self, url: str, filename: str, sha256: str = "") -> None:
            def _worker() -> None:
                res = download_and_launch_update(url, filename, sha256 or None)
                win = window_holder.get("win")
                if win:
                    payload = json.dumps(res, ensure_ascii=False).replace("</", "<\\/")
                    win.evaluate_js(f"window.__perilensInstallResult && window.__perilensInstallResult({payload});")
            threading.Thread(target=_worker, daemon=True).start()

    api = BridgeApi()
    win_w, win_h = _clamped_window_size(settings)
    _is_dark, init_bg = _resolve_initial_theme(settings)
    win = webview.create_window(
        APP_TITLE,
        html=html,
        width=win_w,
        height=win_h,
        min_size=MIN_WINDOW_SIZE,
        background_color=init_bg,
        js_api=api,
    )
    window_holder["win"] = win

    def on_closing() -> None:
        try:
            save_settings({"windowWidth": int(win.width), "windowHeight": int(win.height)})
        except Exception:
            pass

    win.events.closing += on_closing
    webview.start(gui="edgechromium" if sys.platform == "win32" else None)
    return 0


def verify_native_backend() -> str:
    """Verify the OS-native WebView backend is importable (used by --self-test)."""
    if sys.platform == "linux":
        import gi

        gi.require_version("Gdk", "3.0")
        gi.require_version("Gtk", "3.0")
        gi.require_version("WebKit2", "4.1")
        from gi.repository import Gdk, Gtk, WebKit2  # type: ignore[import-untyped]

        _ = Gdk
        return f"GTK {Gtk.get_major_version()}.{Gtk.get_minor_version()} + WebKit2 {WebKit2.get_major_version()}.{WebKit2.get_minor_version()}"

    import webview  # type: ignore[import-untyped]

    return f"pywebview {getattr(webview, '__version__', 'installed')}"


def launch_app(theme_override: Optional[str] = None) -> int:
    """Launch PeriLens using the native OS WebView."""
    settings = load_settings()
    if theme_override and theme_override in ("auto", "light", "dark"):
        settings["themeMode"] = theme_override
    html = build_app_html(settings=settings)

    if sys.platform == "linux":
        try:
            return _run_linux_webkit(html, settings)
        except (ImportError, ValueError) as exc:
            print(
                f"Error: WebKitGTK 4.1 / GTK3 bindings not found ({exc}).\n"
                "  Debian/Ubuntu: sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1\n"
                "  Fedora:        sudo dnf install python3-gobject gtk3 webkit2gtk4.1",
                file=sys.stderr,
            )
            return 1

    try:
        return _run_pywebview(html, settings)
    except ImportError as exc:
        print(
            f"Error: pywebview is not installed ({exc}).\n"
            "  Windows: pip install pywebview",
            file=sys.stderr,
        )
        return 1
