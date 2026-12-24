# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for the Citadel Engine local HTTP surface and runtime helpers.

These exercise the real ``app.AppHandler`` over a live loopback server, so they
cover the code paths the desktop shell actually uses: UI asset serving, HTTP
byte-range streaming for the help video, loopback-only access control, and the
UI liveness heartbeat that drives shutdown.
"""
from __future__ import annotations

import json
import os
import sys
import threading
import urllib.error
import urllib.request

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import citadel_runtime  # noqa: E402


@pytest.fixture(scope="module")
def app():
    """Import app and install the runtime hardening, as the launcher does."""
    import app as module
    citadel_runtime.install(module)
    return module


@pytest.fixture()
def server(tmp_path, app):
    """Run the real handler on an ephemeral loopback port."""
    httpd = app._SingleHTTPServer(("127.0.0.1", 0), app.AppHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_port}"
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=5)


def _get(url, headers=None, method="GET"):
    request = urllib.request.Request(url, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers or {}), error.read()


class TestRangeParsing:
    """Range parsing is what makes the help video seekable in Chromium."""

    @pytest.mark.parametrize(
        "raw,size,expected",
        [
            ("bytes=0-", 1000, (0, 999)),
            ("bytes=100-199", 1000, (100, 199)),
            ("bytes=-100", 1000, (900, 999)),
            ("bytes=0-99999", 1000, (0, 999)),
            ("bytes=5000-6000", 1000, -1),
            ("bytes=-0", 1000, -1),
            ("items=0-10", 1000, None),
            ("bytes=0-1,5-6", 1000, None),
            ("bytes=abc-def", 1000, None),
            ("", 1000, None),
            (None, 1000, None),
        ],
    )
    def test_range_cases(self, raw, size, expected):
        assert citadel_runtime.parse_range_header(raw, size) == expected


class TestMediaServing:
    def _serve_video(self, tmp_path, monkeypatch, app, body):
        media = tmp_path / "media"
        media.mkdir()
        (media / "help-video.mp4").write_bytes(body)
        monkeypatch.setattr(app.citadel_paths, "data_dir", lambda name: str(media))
        return body

    def test_full_file_has_accept_ranges(self, server, tmp_path, monkeypatch, app):
        body = b"0123456789" * 10
        self._serve_video(tmp_path, monkeypatch, app, body)
        status, headers, payload = _get(f"{server}/media/help-video.mp4")
        assert status == 200
        assert payload == body
        assert headers.get("Accept-Ranges") == "bytes"

    def test_range_request_returns_206_slice(self, server, tmp_path, monkeypatch, app):
        body = bytes(range(256)) * 4
        self._serve_video(tmp_path, monkeypatch, app, body)
        status, headers, payload = _get(
            f"{server}/media/help-video.mp4", {"Range": "bytes=10-19"}
        )
        assert status == 206
        assert payload == body[10:20]
        assert headers.get("Content-Range") == f"bytes 10-19/{len(body)}"
        assert headers.get("Content-Length") == "10"

    def test_open_ended_range_to_eof(self, server, tmp_path, monkeypatch, app):
        body = b"abcdefghij" * 20
        self._serve_video(tmp_path, monkeypatch, app, body)
        status, _, payload = _get(
            f"{server}/media/help-video.mp4", {"Range": "bytes=150-"}
        )
        assert status == 206
        assert payload == body[150:]

    def test_unsatisfiable_range_returns_416(self, server, tmp_path, monkeypatch, app):
        body = b"x" * 32
        self._serve_video(tmp_path, monkeypatch, app, body)
        status, headers, payload = _get(
            f"{server}/media/help-video.mp4", {"Range": "bytes=9999-"}
        )
        assert status == 416
        assert headers.get("Content-Range") == f"bytes */{len(body)}"
        assert payload == b""

    def test_media_type_is_video(self, server, tmp_path, monkeypatch, app):
        self._serve_video(tmp_path, monkeypatch, app, b"0" * 16)
        status, headers, _ = _get(f"{server}/media/help-video.mp4")
        assert status == 200
        assert headers.get("Content-Type", "").startswith("video/mp4")

    def test_missing_media_returns_404(self, server, tmp_path, monkeypatch, app):
        empty = tmp_path / "media"
        empty.mkdir()
        monkeypatch.setattr(app.citadel_paths, "data_dir", lambda name: str(empty))
        status, _, payload = _get(f"{server}/media/does-not-exist.mp4")
        assert status == 404
        assert json.loads(payload)["ok"] is False

    def test_head_request_sends_no_body(self, server, tmp_path, monkeypatch, app):
        self._serve_video(tmp_path, monkeypatch, app, b"y" * 4096)
        status, headers, payload = _get(f"{server}/media/help-video.mp4", method="HEAD")
        assert status == 200
        assert payload == b""
        assert headers.get("Content-Length") == "4096"

    def test_traversal_is_rejected(self, server, tmp_path, monkeypatch, app):
        self._serve_video(tmp_path, monkeypatch, app, b"secret" * 8)
        status, _, payload = _get(f"{server}/media/../../config.json")
        assert status == 404
        assert b"mcpServers" not in payload


class TestUiAssets:
    def test_index_served(self, server):
        status, headers, payload = _get(f"{server}/")
        assert status == 200
        assert b"<html" in payload.lower() or b"<!doctype" in payload.lower()
        assert "text/html" in headers.get("Content-Type", "")

    def test_runtime_module_served(self, server):
        status, _, payload = _get(f"{server}/runtime.js")
        assert status == 200
        assert b"api/ui/heartbeat" in payload

    def test_index_loads_runtime_module_and_help_dialog(self, server):
        """The page must actually load runtime.js, or the heartbeat never runs."""
        status, _, payload = _get(f"{server}/")
        assert status == 200
        body = payload.decode("utf-8", "replace")
        assert '<script src="/runtime.js"></script>' in body
        assert 'id="citadel-help-video"' in body
        # Injected before the closing tag so the DOM already exists.
        assert body.rfind("/runtime.js") < body.rfind("</body>")
        assert "</html>" in body

    def test_unknown_route_is_json_404(self, server):
        status, _, payload = _get(f"{server}/api/definitely-not-a-route")
        assert status == 404
        assert json.loads(payload)["ok"] is False

    def test_missing_asset_is_404(self, server):
        status, _, _ = _get(f"{server}/no-such-file.css")
        assert status == 404


class TestAccessControl:
    """The service must only answer its own loopback desktop origin."""

    def test_foreign_host_header_rejected(self, server):
        status, _, payload = _get(
            f"{server}/api/status", {"Host": "evil.example.com"}
        )
        assert status == 403
        assert json.loads(payload)["ok"] is False

    def test_foreign_origin_rejected(self, server):
        status, _, _ = _get(
            f"{server}/api/status", {"Origin": "https://evil.example.com"}
        )
        assert status == 403

    def test_cross_site_fetch_rejected(self, server):
        status, _, _ = _get(
            f"{server}/api/status", {"Sec-Fetch-Site": "cross-site"}
        )
        assert status == 403

    def test_same_origin_accepted(self, server):
        status, _, _ = _get(f"{server}/api/status")
        assert status == 200


class TestHeartbeat:
    """Heartbeats tell the launcher whether the app window is still open."""

    def setup_method(self):
        citadel_runtime._last_seen = 0.0

    def test_heartbeat_marks_ui_alive(self, server):
        assert citadel_runtime.ui_client_alive() is False
        status, _, payload = _get(f"{server}/api/ui/heartbeat")
        assert status == 200
        assert json.loads(payload)["ok"] is True
        assert citadel_runtime.ui_client_alive() is True

    def test_stale_heartbeat_reports_closed(self, server):
        _get(f"{server}/api/ui/heartbeat")
        citadel_runtime._last_seen -= citadel_runtime.HEARTBEAT_TIMEOUT + 1
        assert citadel_runtime.ui_client_alive() is False

    def test_never_seen_reports_closed(self):
        citadel_runtime._last_seen = 0.0
        assert citadel_runtime.ui_client_alive() is False


class TestContentTypes:
    @pytest.mark.parametrize(
        "name,expected",
        [
            ("a.js", "application/javascript"),
            ("a.css", "text/css"),
            ("a.html", "text/html"),
            ("a.wasm", "application/wasm"),
            ("a.unknownext", "application/octet-stream"),
        ],
    )
    def test_content_type_mapping(self, name, expected):
        assert citadel_runtime._content_type_for(name).startswith(expected)


class TestPathResolution:
    def test_resolve_root(self, app):
        assert app.AppHandler._resolve_asset_path(None, "/").endswith("index.html")

    def test_resolve_rejects_nonexistent(self, app):
        assert app.AppHandler._resolve_asset_path(None, "/definitely-missing.css") is None


class TestVersionConsistency:
    def test_config_version_matches_app_version(self, app):
        with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as handle:
            config = json.load(handle)
        assert config["version"] == app.APP_VERSION

    def test_version_file_matches_app_version(self, app):
        with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as handle:
            assert handle.read().strip() == app.APP_VERSION
