# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine desktop entry.

Silent pythonw launch (no console). Opens Microsoft Edge or Google Chrome in
app mode: its own window, no tabs, no address bar, page icon in the title.
Never the default browser, so Firefox does not appear.
"""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8", errors="replace")
if sys.stderr is None:
    try:
        os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
        sys.stderr = open(os.path.join(ROOT, "logs", "app_error.log"), "a", encoding="utf-8", errors="replace")
    except Exception:
        sys.stderr = open(os.devnull, "w", encoding="utf-8", errors="replace")

import shutil
import subprocess

import app as citadel


def _icon() -> str:
    for candidate in (
        os.path.join(ROOT, "assets", "brand.png"),
        os.path.join(citadel.UI_DIR, "citadel-engine-icon.png"),
        os.path.join(ROOT, "app_ui", "citadel-engine-icon.png"),
    ):
        if os.path.isfile(candidate):
            return candidate
    return citadel.ICON_PATH


citadel.ICON_PATH = _icon()


def _find_app_browser():
    local = os.environ.get("LOCALAPPDATA") or ""
    pf = os.environ.get("ProgramFiles") or ""
    pf86 = os.environ.get("ProgramFiles(x86)") or ""
    candidates = [
        shutil.which("msedge"),
        os.path.join(pf86, "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(pf, "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(local, "Microsoft", "Edge", "Application", "msedge.exe"),
        shutil.which("chrome"),
        os.path.join(pf, "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(pf86, "Google", "Chrome", "Application", "chrome.exe"),
        os.path.join(local, "Google", "Chrome", "Application", "chrome.exe"),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def launch_app_shell(url: str) -> bool:
    browser = _find_app_browser()
    if not browser:
        return False
    profile = os.path.join(os.environ.get("LOCALAPPDATA") or ROOT, "CitadelEngineAppProfile")
    os.makedirs(profile, exist_ok=True)
    cmd = [
        browser,
        f"--app={url}",
        "--window-size=1440,920",
        "--window-position=80,40",
        f"--user-data-dir={profile}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=TranslateUI",
        "--class=CitadelEngine",
    ]
    try:
        subprocess.Popen(cmd, cwd=ROOT)
        return True
    except Exception:
        return False


def open_app_window(url: str) -> bool:
    return launch_app_shell(url)


def run_embedded_app_window(url: str) -> None:
    if not launch_app_shell(url):
        message = (
            "Citadel Engine could not open its window.\n\n"
            "Install Microsoft Edge or Google Chrome. "
            "This app does not open Firefox or a normal browser tab."
        )
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, message, citadel.APP_NAME, 0x10)
            except Exception:
                pass
        raise RuntimeError(message)
    try:
        while not citadel._shutdown_requested.is_set():
            citadel.time.sleep(0.5)
    except KeyboardInterrupt:
        citadel.request_shutdown()


citadel.open_app_window = open_app_window
citadel.run_embedded_app_window = run_embedded_app_window

_orig_get = citadel.AppHandler.do_GET


def _do_GET(self):
    from urllib.parse import urlparse

    path = urlparse(getattr(self, "path", "") or "").path
    leaf = os.path.basename(path)
    if leaf and path == "/" + leaf and ".." not in path:
        candidate = os.path.join(citadel.UI_DIR, leaf)
        if os.path.isfile(candidate) and path not in ("/", "/index.html"):
            return self._serve_file(candidate)
    return _orig_get(self)


citadel.AppHandler.do_GET = _do_GET


if __name__ == "__main__":
    citadel.main()
