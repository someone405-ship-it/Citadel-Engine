# SPDX-License-Identifier: GPL-3.0-or-later
"""Start Citadel Engine on localhost and open the system browser (no WebView2 window)."""
from __future__ import annotations

import os
import sys
import time
import urllib.request
import webbrowser


def main() -> int:
    root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(root)
    if root not in sys.path:
        sys.path.insert(0, root)

    # Force browser UI path: app serves HTTP; we open the browser ourselves.
    if "--no-window" not in sys.argv:
        sys.argv.append("--no-window")
    os.environ.setdefault("CITADEL_UI_MODE", "browser")

    port = int(os.environ.get("ZS_APP_PORT") or os.environ.get("CITADEL_APP_PORT") or "17614")
    url = f"http://127.0.0.1:{port}"

    # Import after path setup — starts bridge + HTTP server in _main_body
    import app as citadel_app  # noqa: WPS433

    # If another instance is already up, just open the browser
    if citadel_app._existing_instance_alive(port):
        webbrowser.open(url)
        return 0

    # Run server in this process (blocking loop under --no-window)
    def _open_when_ready() -> None:
        for _ in range(80):
            time.sleep(0.25)
            try:
                with urllib.request.urlopen(url + "/", timeout=1.0) as resp:
                    if 200 <= getattr(resp, "status", 200) < 500:
                        webbrowser.open(url)
                        return
            except Exception:
                continue

    import threading

    threading.Thread(target=_open_when_ready, name="CitadelBrowserOpen", daemon=True).start()
    citadel_app.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
