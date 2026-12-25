# SPDX-License-Identifier: GPL-3.0-or-later
"""Desktop window for Citadel Engine - no Microsoft Edge WebView2 Runtime needed.

Citadel Engine used to launch its UI through ``pywebview`` with the
``edgechromium`` engine. On Windows that engine is backed by the *Microsoft
Edge WebView2 Runtime*, a separate ~130 MB system install. Machines without it
could not start the app at all, which is exactly the kind of "one more thing to
install" that breaks a "double-click and go" desktop app.

This module replaces that dependency with a layered strategy:

``qt``
    A real embedded window rendered by Chromium that ships *inside* the
    ``PyQt6-WebEngine`` wheel. No separate runtime, no Edge, no Chrome.

``browser``
    The operating system's default browser. This always exists, needs no extra
    software at all, and is the guaranteed fallback.

``none``
    Headless: the UI is still served on ``127.0.0.1`` and can be opened by
    hand. Used by ``--no-window`` and by CI.

``auto`` (default)
    Try ``qt`` first, fall back to ``browser``. The app never refuses to start
    because a window runtime is missing.

The module is intentionally dependency free at import time: ``PyQt6`` is only
imported when the embedded window is actually requested, so a plain
``pip install`` of the app's requirements is enough to run it.
"""
from __future__ import annotations

import os
import threading
import webbrowser
from typing import Callable, Optional

__all__ = [
    "WINDOW_MODES",
    "DEFAULT_WINDOW_MODE",
    "DesktopWindow",
    "available_modes",
    "describe",
    "embedded_available",
    "ensure_qapplication",
    "open_window",
    "perform_action",
    "resolve_mode",
]

#: Every window strategy Citadel Engine understands.
WINDOW_MODES = ("auto", "qt", "browser", "none")

#: Strategy used when the caller does not ask for a specific one.
DEFAULT_WINDOW_MODE = "auto"

_APP_TITLE = "Citadel Engine"
_qt_app = None
_qt_app_lock = threading.Lock()


def ensure_qapplication():
    """Return the shared QApplication, creating it on first use.

    The desktop window and the system tray icon share one QApplication, which
    is why this lives in a module both of them can import.
    """
    global _qt_app
    with _qt_app_lock:
        if _qt_app is None:
            from PyQt6.QtWidgets import QApplication

            _qt_app = QApplication.instance()
            if _qt_app is None:
                _qt_app = QApplication([])
                _qt_app.setQuitOnLastWindowClosed(False)
        return _qt_app


def resolve_mode(mode: Optional[str]) -> str:
    """Normalise a user supplied window mode."""
    value = str(mode or DEFAULT_WINDOW_MODE).strip().lower()
    if value in ("webview2", "edge", "edgechromium", "pywebview"):
        # Old launchers asked for the WebView2 engine explicitly. Treat the
        # request as "any window" so stale shortcuts keep working.
        value = "auto"
    if value not in WINDOW_MODES:
        return DEFAULT_WINDOW_MODE
    return value


def embedded_available() -> bool:
    """True when an embedded (Chromium via PyQt6) window can be created."""
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        from PyQt6.QtWebEngineWidgets import QWebEngineView  # noqa: F401
    except Exception:
        return False
    return True


def available_modes() -> list[str]:
    """List the window strategies that work on this machine right now."""
    modes = []
    if embedded_available():
        modes.append("qt")
    modes.append("browser")
    modes.append("none")
    return modes


def _qt_application():
    """Backwards compatible alias for :func:`ensure_qapplication`."""
    return ensure_qapplication()


class DesktopWindow:
    """Handle for the window Citadel Engine is currently showing."""

    def __init__(
        self,
        mode: str,
        url: str,
        title: str = _APP_TITLE,
        native=None,
        on_closed: Optional[Callable[[], None]] = None,
    ) -> None:
        self.mode = mode
        self.url = url
        self.title = title
        self.native = native
        self._on_closed = on_closed
        self.closed = False
        self._lock = threading.Lock()

    # ── lifecycle ──────────────────────────────────────────────────────────
    def _mark_closed(self) -> None:
        with self._lock:
            if self.closed:
                return
            self.closed = True
        callback = self._on_closed
        if callable(callback):
            try:
                callback()
            except Exception:
                pass
        if self.mode == "qt":
            # The window owns the Qt event loop, so closing it has to end the
            # loop as well - otherwise the process would stay alive forever.
            try:
                ensure_qapplication().quit()
            except Exception:
                pass

    def show(self) -> bool:
        """Bring the window back to the front. Returns True on success."""
        if self.mode == "qt" and self.native is not None:
            try:
                self.native.show()
                self.native.raise_()
                self.native.activateWindow()
                return True
            except Exception:
                return False
        if self.mode == "browser":
            return self._open_in_browser()
        return False

    def hide(self) -> bool:
        """Hide the window without ending the application."""
        if self.mode == "qt" and self.native is not None:
            try:
                self.native.hide()
                return True
            except Exception:
                return False
        return False

    # ── title bar actions ──────────────────────────────────────────────────
    def is_maximized(self) -> bool:
        if self.mode == "qt" and self.native is not None:
            try:
                return bool(self.native.isMaximized())
            except Exception:
                return False
        return False

    def minimize(self) -> bool:
        """Iconify the window. Only meaningful for the embedded window."""
        if self.mode == "qt" and self.native is not None:
            try:
                self.native.showMinimized()
                return True
            except Exception:
                return False
        return False

    def toggle_maximize(self) -> bool:
        """Maximise or restore the embedded window."""
        if self.mode == "qt" and self.native is not None:
            try:
                if self.native.isMaximized():
                    self.native.showNormal()
                else:
                    self.native.showMaximized()
                return True
            except Exception:
                return False
        return False

    def start_drag(self) -> bool:
        """Start moving the window with the mouse.

        The UI only tells the backend that the drag started, so the movement
        itself is tracked here: a short timer follows the cursor until the
        mouse button is released again.
        """
        if self.mode != "qt" or self.native is None:
            return False
        try:
            from PyQt6.QtCore import Qt, QTimer
            from PyQt6.QtGui import QCursor
            from PyQt6.QtWidgets import QApplication
        except Exception:
            return False

        window = self.native
        try:
            start = QCursor.pos()
            origin = window.pos()
        except Exception:
            return False

        timer = QTimer(window)
        timer.setInterval(16)
        state = {"last": start}

        def _tick():
            try:
                buttons = QApplication.mouseButtons()
            except Exception:
                buttons = None
            if buttons is not None and not (buttons & Qt.MouseButton.LeftButton):
                timer.stop()
                return
            try:
                now = QCursor.pos()
                state["last"] = now
                if now != start:
                    window.move(origin.x() + (now.x() - start.x()),
                                origin.y() + (now.y() - start.y()))
            except Exception:
                timer.stop()

        try:
            timer.timeout.connect(_tick)
            timer.start()
            # Keep a reference so the timer survives until the drag ends.
            window._citadel_drag_timer = timer
        except Exception:
            return False
        return True

    def _open_in_browser(self) -> bool:
        try:
            opened = webbrowser.open(self.url, new=2)
        except Exception:
            return False
        return bool(opened)

    def wait(self) -> None:
        """Block until the window is closed.

        For the browser strategy there is no window to wait on, so this returns
        immediately and the caller keeps the service alive instead.
        """
        if self.mode != "qt" or self.native is None:
            return
        app = _qt_application()
        try:
            app.exec()
        except Exception:
            pass

    def close(self) -> None:
        try:
            if self.mode == "qt" and self.native is not None:
                self.native.close()
        except Exception:
            pass
        self._mark_closed()


def _open_qt_window(
    url: str,
    title: str,
    width: int,
    height: int,
    on_closed: Optional[Callable[[], None]],
) -> DesktopWindow:
    """Create a native window with an embedded Chromium view (no WebView2)."""
    from PyQt6.QtCore import QUrl
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    from PyQt6.QtWidgets import QMainWindow

    ensure_qapplication()
    window = QMainWindow()
    window.setWindowTitle(title)
    window.resize(int(width), int(height))
    window.setMinimumSize(960, 640)

    view = QWebEngineView(window)
    view.setStyleSheet("background-color: #0b0f19;")
    window.setCentralWidget(view)
    view.setUrl(QUrl(url))

    handle = DesktopWindow("qt", url, title=title, native=window, on_closed=on_closed)

    def _on_destroyed(*_args):
        handle._mark_closed()

    try:
        window.destroyed.connect(_on_destroyed)
    except Exception:
        pass

    window.show()
    try:
        window.raise_()
        window.activateWindow()
    except Exception:
        pass
    return handle


def _open_browser_window(
    url: str,
    title: str,
    on_closed: Optional[Callable[[], None]],
) -> DesktopWindow:
    """Open the UI in the operating system's default browser."""
    handle = DesktopWindow("browser", url, title=title, native=None, on_closed=on_closed)
    if not handle._open_in_browser():
        raise RuntimeError(
            "Citadel Engine could not open a browser window. "
            "Open http://127.0.0.1 manually, or run with --no-window."
        )
    return handle


def open_window(
    url: str,
    mode: Optional[str] = None,
    title: str = _APP_TITLE,
    width: int = 1440,
    height: int = 920,
    on_closed: Optional[Callable[[], None]] = None,
) -> DesktopWindow:
    """Open the Citadel Engine UI and return a handle to the window.

    The function never fails because a browser runtime is missing: the default
    browser is always available. Only a completely unusable environment (no
    browser at all) raises, and even then the caller can keep running headless.
    """
    resolved = resolve_mode(mode)

    if resolved == "none":
        return DesktopWindow("none", url, title=title, native=None, on_closed=on_closed)

    if resolved == "auto":
        if embedded_available():
            try:
                return _open_qt_window(url, title, width, height, on_closed)
            except Exception:
                pass
        return _open_browser_window(url, title, on_closed)

    if resolved == "qt":
        if not embedded_available():
            raise RuntimeError(
                "The embedded window needs the optional 'PyQt6-WebEngine' package. "
                "Install it with: pip install PyQt6-WebEngine - or use --window=browser."
            )
        return _open_qt_window(url, title, width, height, on_closed)

    return _open_browser_window(url, title, on_closed)


def describe() -> dict:
    """Small status helper used by the diagnostics panel."""
    modes = available_modes()
    return {
        "ok": True,
        "requiresWebView2": False,
        "embeddedAvailable": "qt" in modes,
        "availableModes": modes,
        "defaultMode": DEFAULT_WINDOW_MODE,
        "platform": os.name,
    }


def perform_action(action: str, handle: Optional["DesktopWindow"] = None) -> dict:
    """Run a window action requested by the UI.

    The custom title bar in the web UI talks to the backend through
    ``POST /api/window`` with an ``action`` field (``state``, ``minimize``,
    ``toggle_maximize``, ``close``, ``start_drag``, ``show``). Every action
    answers with ``{"ok": True, ...}`` - even when the current window mode
    cannot do it (a browser tab has no minimise button), so the UI never
    breaks.
    """
    action = str(action or "state").strip().lower()
    result = {"ok": True, "action": action, "maximized": False, "applicable": False}

    known = ("state", "minimize", "toggle_maximize", "start_drag", "show", "close")
    if action not in known:
        result["ok"] = False
        result["error"] = f"unknown window action: {action}"
        return result

    if handle is None:
        result["error"] = "no window is open"
        return result

    if action == "state":
        result["applicable"] = handle.mode == "qt"
        result["maximized"] = handle.is_maximized()
        result["mode"] = handle.mode
        return result

    if action == "minimize":
        result["applicable"] = handle.minimize()
        return result

    if action == "toggle_maximize":
        result["applicable"] = handle.toggle_maximize()
        result["maximized"] = handle.is_maximized()
        return result

    if action == "start_drag":
        result["applicable"] = handle.start_drag()
        return result

    if action == "show":
        result["applicable"] = handle.show()
        return result

    if action == "close":
        result["applicable"] = True
        result["closed"] = True
        handle.close()
        return result

    return result
