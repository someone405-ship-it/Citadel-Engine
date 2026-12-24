# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for the desktop launcher's process ownership and shutdown behaviour.

The launcher owns the browser app-shell it spawns. These tests pin the three
behaviours that previously leaked background processes:

1. the child handle is retained instead of discarded,
2. the shell is terminated on shutdown (no orphaned browser), and
3. the app exits when the window is gone instead of looping forever.

``launch_desktop`` is imported directly because it performs import-time wiring
of ``app``, which is exactly what we want to exercise.
"""
from __future__ import annotations

import importlib
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture()
def launcher():
    """Import launch_desktop.py, as the real desktop entry does."""
    return importlib.import_module("launch_desktop")


class FakeProcess:
    """Stand-in for a Popen browser handle."""

    def __init__(self, exit_code=None):
        self.exit_code = exit_code
        self.returncode = exit_code
        self.terminated = False
        self.killed = False
        self.waited = False

    def poll(self):
        return self.returncode

    def terminate(self):
        self.terminated = True
        self.returncode = 0

    def kill(self):
        self.killed = True
        self.returncode = 1

    def wait(self, timeout=None):
        self.waited = True
        return self.returncode


class TestShellTermination:
    def test_terminate_closes_a_live_shell(self, launcher):
        process = FakeProcess(exit_code=None)
        launcher._shell_process = process
        launcher._terminate_app_shell()
        assert process.terminated is True
        assert process.waited is True

    def test_terminate_clears_the_reference(self, launcher):
        launcher._shell_process = FakeProcess(exit_code=None)
        launcher._terminate_app_shell()
        assert launcher._shell_process is None

    def test_terminate_ignores_an_already_exited_shell(self, launcher):
        process = FakeProcess(exit_code=0)
        launcher._shell_process = process
        launcher._terminate_app_shell()
        assert process.terminated is False, "must not signal an already-dead process"

    def test_terminate_escalates_to_kill_on_timeout(self, launcher):
        process = FakeProcess(exit_code=None)

        def terminate():
            process.terminated = True

        def wait(timeout=None):
            if not process.killed:
                raise subprocess.TimeoutExpired(cmd="browser", timeout=timeout)
            process.waited = True
            process.returncode = 1
            return 1

        process.terminate = terminate
        process.wait = wait
        launcher._shell_process = process
        launcher._terminate_app_shell()
        assert process.terminated is True
        assert process.killed is True

    def test_terminate_with_no_shell_is_a_noop(self, launcher):
        launcher._shell_process = None
        launcher._terminate_app_shell()

    def test_terminate_swallows_os_errors(self, launcher):
        process = FakeProcess(exit_code=None)

        def terminate():
            raise OSError("already gone")

        process.terminate = terminate
        launcher._shell_process = process
        launcher._terminate_app_shell()
        assert launcher._shell_process is None


class TestShellLiveness:
    def test_live_child_process_reports_alive(self, launcher):
        launcher._shell_process = FakeProcess(exit_code=None)
        assert launcher._shell_alive() is True

    def test_exited_child_falls_back_to_heartbeat(self, launcher, monkeypatch):
        launcher._shell_process = FakeProcess(exit_code=0)
        monkeypatch.setattr(launcher.citadel_runtime, "ui_client_alive", lambda: True)
        assert launcher._shell_alive() is True

    def test_closed_window_reports_not_alive(self, launcher, monkeypatch):
        launcher._shell_process = FakeProcess(exit_code=0)
        monkeypatch.setattr(launcher.citadel_runtime, "ui_client_alive", lambda: False)
        assert launcher._shell_alive() is False

    def test_no_shell_reports_not_alive(self, launcher, monkeypatch):
        launcher._shell_process = None
        monkeypatch.setattr(launcher.citadel_runtime, "ui_client_alive", lambda: False)
        assert launcher._shell_alive() is False


class TestRunEmbeddedWindow:
    def test_exits_when_the_window_is_closed(self, launcher, monkeypatch):
        """Closing the window must end the run loop instead of hanging forever."""
        monkeypatch.setattr(launcher, "launch_app_shell", lambda url: True)
        monkeypatch.setattr(launcher, "_shell_alive", lambda: False)
        shutdown_calls = []
        monkeypatch.setattr(launcher.citadel, "request_shutdown", lambda: shutdown_calls.append(True))
        launcher.run_embedded_app_window("http://127.0.0.1:17614")
        assert shutdown_calls, "shutdown must be requested when the window closes"

    def test_terminates_shell_on_exit(self, launcher, monkeypatch):
        monkeypatch.setattr(launcher, "launch_app_shell", lambda url: True)
        monkeypatch.setattr(launcher, "_shell_alive", lambda: False)
        monkeypatch.setattr(launcher.citadel, "request_shutdown", lambda: None)
        terminated = []
        monkeypatch.setattr(launcher, "_terminate_app_shell", lambda: terminated.append(True))
        launcher.run_embedded_app_window("http://127.0.0.1:17614")
        assert terminated, "the browser shell must be closed on exit"

    def test_missing_browser_raises_after_shutdown(self, launcher, monkeypatch):
        monkeypatch.setattr(launcher, "launch_app_shell", lambda url: False)
        monkeypatch.setattr(launcher.citadel, "request_shutdown", lambda: None)
        with pytest.raises(RuntimeError):
            launcher.run_embedded_app_window("http://127.0.0.1:17614")


class TestBrowserDiscovery:
    def test_returns_none_when_no_browser_installed(self, launcher, monkeypatch, tmp_path):
        monkeypatch.setattr(launcher.shutil, "which", lambda name: None)
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
        monkeypatch.setenv("ProgramFiles", str(tmp_path))
        monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path))
        assert launcher._find_app_browser() is None

    def test_prefers_edge_app_mode_binary(self, launcher, monkeypatch, tmp_path):
        fake_edge = tmp_path / "Microsoft" / "Edge" / "Application"
        fake_edge.mkdir(parents=True)
        (fake_edge / "msedge.exe").write_bytes(b"MZ")
        monkeypatch.setattr(launcher.shutil, "which", lambda name: None)
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
        monkeypatch.setenv("ProgramFiles", str(tmp_path))
        monkeypatch.setenv("ProgramFiles(x86)", str(tmp_path))
        assert launcher._find_app_browser() == str(fake_edge / "msedge.exe")


class TestLauncherWiring:
    def test_overrides_are_bound_to_citadel(self, launcher):
        assert launcher.citadel.open_app_window is launcher.open_app_window
        assert launcher.citadel.run_embedded_app_window is launcher.run_embedded_app_window

    def test_app_http_handler_is_extended(self, launcher):
        import app
        assert getattr(app.AppHandler, "_citadel_hardened", False) is True

    def test_shell_command_uses_app_mode_not_a_tab(self, launcher, monkeypatch, tmp_path):
        """The shell must open --app mode, never a plain browser window."""
        captured = {}
        monkeypatch.setattr(launcher, "_find_app_browser", lambda: str(tmp_path / "browser.exe"))
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
        monkeypatch.setattr(
            launcher.subprocess,
            "Popen",
            lambda cmd, cwd=None: captured.setdefault("cmd", cmd) or FakeProcess(exit_code=None),
        )
        assert launcher.launch_app_shell("http://127.0.0.1:17614") is True
        cmd = captured["cmd"]
        assert "--app=http://127.0.0.1:17614" in cmd
        assert "--no-first-run" in cmd
        assert any(str(arg).startswith("--user-data-dir=") for arg in cmd)

    def test_shell_spawn_failure_is_reported_not_raised(self, launcher, monkeypatch, tmp_path):
        def explode(cmd, cwd=None):
            raise OSError("spawn failed")

        monkeypatch.setattr(launcher, "_find_app_browser", lambda: str(tmp_path / "browser.exe"))
        monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
        monkeypatch.setattr(launcher.subprocess, "Popen", explode)
        assert launcher.launch_app_shell("http://127.0.0.1:17614") is False
