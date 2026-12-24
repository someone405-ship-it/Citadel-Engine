# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine desktop entry.

Silent pythonw launch (no console). Opens Microsoft Edge or Google Chrome in
app mode: its own window, no tabs, no address bar, page icon in the title.
Never the default browser, so Firefox does not appear.
"""
from __future__ import annotations

import os
import sys
import threading

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# pythonw.exe starts with sys.stdout / sys.stderr set to None; redirect safely
# before importing app so print() never crashes.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8", errors="replace")
if sys.stderr is None:
    try:
        os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
        sys.stderr = open(os.path.join(ROOT, "logs", "app_error.log"), "a",
                          encoding="utf-8", errors="replace")
    except Exception:
        sys.stderr = open(os.devnull, "w", encoding="utf-8", errors="replace")

import shutil
import subprocess

import app as citadel
import citadel_runtime

# Media byte-range streaming, /media routing and UI liveness tracking.
citadel_runtime.install(citadel)

# Browser app-shell process we own. Kept so shutdown never orphans it.
_shell_process = None
_shell_lock = threading.Lock()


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


def _terminate_app_shell():
    """Close the browser window this launcher created.

    Without explicit termination the browser keeps running after the engine
    exits, leaving a background process and a window pointing at a dead local
    server.
    """
    global _shell_process
    with _shell_lock:
        process = _shell_process
        _shell_process = None
    if process is None or process.poll() is not None:
        return
    try:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
    except Exception:
        pass


def _shell_alive() -> bool:
    """True while our app window is still open.

    Chrome/Edge app mode can hand the window to an already-running browser
    process, making our own child handle exit immediately. In that case fall
    back to the UI heartbeat, which stays fresh only while the page is open.
    """
    with _shell_lock:
        process = _shell_process
    if process is not None and process.poll() is None:
        return True
    return bool(citadel_runtime.ui_client_alive())


def launch_app_shell(url: str) -> bool:
    browser = _find_app_browser()
    if not browser:
        return False
    profile = os.path.join(os.environ.get("LOCALAPPDATA") or ROOT, "CitadelEngineAppProfile")
    try:
        os.makedirs(profile, exist_ok=True)
    except OSError:
        profile = None
    cmd = [
        browser,
        f"--app={url}",
        "--window-size=1440,920",
        "--window-position=80,40",
    ]
    if profile:
        cmd.append(f"--user-data-dir={profile}")
    cmd += [
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=TranslateUI",
        "--class=CitadelEngine",
    ]
    global _shell_process
    try:
        with _shell_lock:
            _shell_process = subprocess.Popen(cmd, cwd=ROOT)
        return True
    except Exception:
        return False


def open_app_window(url: str) -> bool:
    return launch_app_shell(url)


def run_embedded_app_window(url: str) -> None:
    try:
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
        # Exit when the user closes the app window OR requests shutdown from the
        # UI or tray. Watching _shutdown_requested alone never exited on window
        # close, so the engine stayed running invisible with no way back in.
        while not citadel._shutdown_requested.is_set():
            if not _shell_alive():
                break
            citadel.time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        citadel.request_shutdown()
        _terminate_app_shell()


citadel.open_app_window = open_app_window
citadel.run_embedded_app_window = run_embedded_app_window


if __name__ == "__main__":
    citadel.main()
