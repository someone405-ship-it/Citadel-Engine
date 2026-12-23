# SPDX-License-Identifier: GPL-3.0-or-later
"""Local orchestration for the unified Citadel / LUMA CASTLE / Sculta desktop.

The Castle API is a child localhost service so its database and security
middleware remain isolated from the desktop shell. Sculta is invoked with an
argument vector (never a shell) and writes only below the user's workspace.
"""
from __future__ import annotations

import atexit
import importlib.util
import importlib
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import citadel_workspace

import citadel_paths
APP_ROOT = Path(citadel_paths.install_root())
CASTLE_ROOT = Path(citadel_paths.data_dir("integrations")) / "luma_castle"
_SCULTA_PROJECT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _.-]{0,59}$")
_ARTIFACT_EXTENSIONS = {".png", ".svg", ".glb", ".gltf", ".step", ".stl", ".obj", ".3mf", ".blend", ".sculta", ".log"}
_lock = threading.RLock()
_castle_server: Any | None = None
_castle_thread: threading.Thread | None = None
_castle_port: int | None = None
_castle_parent_port: int | None = None
_castle_log_path: Path | None = None


def _data_dir() -> Path:
    path = citadel_workspace.data_home() / "LumaCastle"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _dependencies_available() -> tuple[bool, list[str]]:
    required = ("fastapi", "uvicorn", "sqlalchemy", "dotenv", "pydantic", "gradio_client")
    missing = [name for name in required if importlib.util.find_spec(name) is None]
    return not missing, missing


def _free_port() -> int:
    for port in range(17615, 17626):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _secret_file() -> str:
    path = _data_dir() / "local-session.secret"
    if path.is_file():
        value = path.read_text(encoding="utf-8").strip()
        if len(value) >= 48:
            return value
    value = secrets.token_urlsafe(64)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(value, encoding="utf-8")
    os.replace(tmp, path)
    try:
        path.chmod(0o600)
    except OSError:
        pass
    return value


def castle_status() -> dict[str, Any]:
    with _lock:
        server = _castle_server
        thread = _castle_thread
        port = _castle_port
        parent_port = _castle_parent_port
        log_path = _castle_log_path
    alive = bool(server and thread and thread.is_alive() and not getattr(server, "should_exit", False))
    ready = False
    if alive and port:
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/health", headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=1.2) as response:
                payload = json.loads(response.read(4096).decode("utf-8", "replace"))
                ready = response.status == 200 and payload.get("status") == "ok"
        except Exception:
            pass
    deps_ok, missing = _dependencies_available()
    return {
        "available": CASTLE_ROOT.joinpath("backend", "main.py").is_file(),
        "dependencies_ready": deps_ok,
        "missing_dependencies": missing,
        "process_running": alive,
        "ready": ready,
        "url": f"http://127.0.0.1:{port}/" if port else None,
        "port": port,
        "parent_port": parent_port,
        "database": str(_data_dir() / "luma_castle.db"),
        "log_path": str(log_path) if log_path else None,
        "mode": "private local single-owner workspace; loopback only",
        "note": "Cloud workers, external provider credentials, Turnstile and production PostgreSQL are not configured by the local desktop build.",
    }


def start_castle_service(parent_port: int) -> dict[str, Any]:
    """Start LUMA CASTLE inside the Citadel process (one desktop application).

    The ASGI API keeps a loopback-only listener for the embedded web UI, but it
    no longer spawns a second Python/uvicorn process.
    """
    global _castle_server, _castle_thread, _castle_port, _castle_parent_port, _castle_log_path
    with _lock:
        if _castle_server and _castle_thread and _castle_thread.is_alive():
            if _castle_parent_port == int(parent_port):
                status = castle_status()
                if status.get("ready"):
                    return {"ok": True, **status}
                return {"ok": False, **status, "error": "LUMA CASTLE is still starting. Check its local log if it does not become healthy."}
            stop_castle_service()

        deps_ok, missing = _dependencies_available()
        if not deps_ok:
            return {"ok": False, "error": "LUMA CASTLE dependencies are not installed.", "missing_dependencies": missing,
                    "setup": "Run SETUP-UNIFIED.bat once, then reopen the LUMA CASTLE workspace."}
        if not (CASTLE_ROOT / "backend" / "main.py").is_file():
            return {"ok": False, "error": "Bundled LUMA CASTLE backend was not found."}

        port = _free_port()
        db_path = (_data_dir() / "luma_castle.db").as_posix()
        os.environ.update({
            "APP_ENV": "development",
            "APP_PASSWORD": "",
            "OWNER_SETUP_KEY": "",
            "APP_SECRET_KEY": _secret_file(),
            "COOKIE_SECURE": "false",
            "DATABASE_URL": f"sqlite:///{db_path}",
            "CITADEL_LOCAL_EMBED": "1",
            "CITADEL_EMBED_PARENT_ORIGINS": f"http://127.0.0.1:{int(parent_port)},http://localhost:{int(parent_port)}",
            "LUMA_CASTLE_DATA_DIR": str(_data_dir()),
        })
        # Local desktop mode must not inherit public deployment challenges.
        for key in ("TURNSTILE_SITE_KEY", "TURNSTILE_SECRET_KEY", "TURNSTILE_EXPECTED_HOSTNAME"):
            os.environ.pop(key, None)

        log_path = citadel_workspace.data_home() / "logs" / "luma-castle-local.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        _castle_log_path = log_path
        embed_env_before = {key: os.environ.get(key) for key in ("CITADEL_LOCAL_EMBED", "CITADEL_EMBED_PARENT_ORIGINS")}
        try:
            # Load Castle under a private package name so it cannot collide with
            # any other package named `backend` imported by plugins or tests.
            package_name = "citadel_luma_castle_backend"
            if package_name not in sys.modules:
                package_spec = importlib.util.spec_from_file_location(
                    package_name, CASTLE_ROOT / "backend" / "__init__.py",
                    submodule_search_locations=[str(CASTLE_ROOT / "backend")])
                if package_spec is None or package_spec.loader is None:
                    raise RuntimeError("Could not load the integrated LUMA CASTLE backend package.")
                package_module = importlib.util.module_from_spec(package_spec)
                sys.modules[package_name] = package_module
                package_spec.loader.exec_module(package_module)
            castle_module = importlib.import_module(f"{package_name}.main")
            import uvicorn
            config = uvicorn.Config(castle_module.app, host="127.0.0.1", port=port,
                                    log_level="warning", access_log=False, lifespan="on")
            server = uvicorn.Server(config)
            thread = threading.Thread(target=server.run, name="CitadelCastle-ASGI", daemon=True)
            _castle_server = server
            _castle_thread = thread
            _castle_port = port
            _castle_parent_port = int(parent_port)
            thread.start()
        except Exception as exc:
            _castle_server = None
            _castle_thread = None
            _castle_port = None
            _castle_parent_port = None
            try:
                with log_path.open("a", encoding="utf-8") as log:
                    log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] In-process LUMA CASTLE startup failed: {exc}\n")
            except OSError:
                pass
            return {"ok": False, "error": f"Could not start LUMA CASTLE inside Citadel: {exc}"}
        finally:
            for key, previous in embed_env_before.items():
                if previous is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = previous

    deadline = time.monotonic() + 8.0
    while time.monotonic() < deadline:
        status = castle_status()
        if status.get("ready"):
            return {"ok": True, **status}
        with _lock:
            thread = _castle_thread
            server = _castle_server
            if not thread or not thread.is_alive() or (server and getattr(server, "started", False) is False and getattr(server, "should_exit", False)):
                break
        time.sleep(0.15)
    status = castle_status()
    return {"ok": False, **status,
            "error": "LUMA CASTLE did not become healthy inside the Citadel process. Review the local service log.",
            "log_tail": _log_tail(_castle_log_path)}


def _log_tail(path: Path | None) -> str:
    try:
        if not path or not path.is_file():
            return ""
        return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-30:])[-5000:]
    except OSError:
        return ""


def stop_castle_service() -> dict[str, Any]:
    global _castle_server, _castle_thread, _castle_port, _castle_parent_port
    with _lock:
        server = _castle_server
        thread = _castle_thread
        _castle_server = None
        _castle_thread = None
        _castle_port = None
        _castle_parent_port = None
    if not server:
        return {"ok": True, "stopped": False}
    try:
        server.should_exit = True
        if thread and thread.is_alive():
            thread.join(timeout=6)
        if thread and thread.is_alive():
            server.force_exit = True
            thread.join(timeout=2)
        if thread and thread.is_alive():
            return {"ok": False, "error": "LUMA CASTLE server thread did not stop cleanly."}
        return {"ok": True, "stopped": True}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def sculta_projects() -> dict[str, Any]:
    root = citadel_workspace.workspace_dir() / "Sculta-Projects"
    root.mkdir(parents=True, exist_ok=True)
    projects = []
    for child in sorted(root.iterdir(), key=lambda p: p.name.casefold()):
        if child.is_dir() and not child.is_symlink():
            files = [p.name for p in child.iterdir()
                     if p.is_file() and not p.is_symlink() and p.suffix.lower() in _ARTIFACT_EXTENSIONS]
            projects.append({"name": child.name, "files": files[:100]})
    return {"root": str(root), "projects": projects}


def sculta_write_script(project: str, script: str) -> dict[str, Any]:
    """Safely create/update a Sculta project source file without running a build."""
    project = str(project or "").strip()
    if not _SCULTA_PROJECT.fullmatch(project) or project in {".", ".."}:
        raise ValueError("Project name must use letters, numbers, spaces, dots, underscores or hyphens (max 60 characters).")
    if not isinstance(script, str) or not script.strip() or len(script.encode("utf-8")) > 250_000:
        raise ValueError("Enter a non-empty Sculta script smaller than 250 KB.")
    workspace = citadel_workspace.workspace_dir().resolve()
    root_candidate = workspace / "Sculta-Projects"
    if root_candidate.is_symlink():
        raise ValueError("The Sculta project root cannot be a symbolic link.")
    root_candidate.mkdir(parents=True, exist_ok=True)
    root = root_candidate.resolve()
    if root.parent != workspace:
        raise ValueError("Sculta project root escapes the approved workspace.")
    folder = root / project
    if folder.is_symlink():
        raise ValueError("Sculta project folders cannot be symbolic links.")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "main.sculta"
    if target.is_symlink():
        raise ValueError("Sculta project scripts cannot be symbolic links.")
    citadel_workspace._atomic_write(target, script)
    return {"ok": True, "project": project, "path": f"{project}/main.sculta", "bytes": target.stat().st_size}


def sculta_build(project: str, script: str, timeout: int = 180) -> dict[str, Any]:
    project = str(project or "Citadel-Project").strip()
    if not _SCULTA_PROJECT.fullmatch(project) or project in {".", ".."}:
        raise ValueError("Project name must use letters, numbers, spaces, dots, underscores or hyphens (max 60 characters).")
    if not isinstance(script, str) or not script.strip() or len(script.encode("utf-8")) > 250_000:
        raise ValueError("Enter a non-empty Sculta script smaller than 250 KB.")
    status = citadel_workspace.sculta_status()
    cli_value = status.get("cli_path")
    if not status.get("available") or not cli_value:
        raise RuntimeError("The bundled Sculta native CLI/MCP binaries are not available on this operating system.")
    root = Path(status["output_root"]).resolve()
    project_candidate = root / project
    if project_candidate.is_symlink():
        raise ValueError("Sculta project folders cannot be symbolic links.")
    target_dir = project_candidate.resolve()
    if root not in target_dir.parents:
        raise ValueError("Project path escapes the Sculta workspace.")
    target_dir.mkdir(parents=True, exist_ok=True)
    script_path = target_dir / "main.sculta"
    if script_path.is_symlink():
        raise ValueError("Sculta project scripts cannot be symbolic links.")
    for output_name in ("model.glb", "preview.png", "blueprint.svg"):
        if (target_dir / output_name).is_symlink():
            raise ValueError(f"Sculta output target '{output_name}' cannot be a symbolic link.")
    script_path.write_text(script, encoding="utf-8", newline="\n")
    # Pass a fixed, argument-vector command to the native CLI. User content is
    # stored as a file, never interpolated into shell command text.
    command = [str(cli_value), "eval", "--strict", "--critique", "--out", "model.glb",
               "--render", "preview.png", "--draw", "blueprint.svg", "main.sculta"]
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    try:
        result = subprocess.run(command, cwd=str(target_dir), capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=max(10, min(int(timeout), 240)),
                                shell=False, creationflags=flags)
    except subprocess.TimeoutExpired as exc:
        return {"ok": False, "timed_out": True, "project": project,
                "stdout": str(exc.stdout or "")[-12000:], "stderr": "Sculta build exceeded the configured time limit.",
                "artifacts": _existing_artifacts(target_dir)}
    artifacts = _existing_artifacts(target_dir)
    return {"ok": result.returncode == 0, "returncode": result.returncode, "project": project,
            "stdout": result.stdout[-12000:], "stderr": result.stderr[-12000:],
            "script_path": str(script_path), "artifacts": artifacts}


def _existing_artifacts(folder: Path) -> list[dict[str, Any]]:
    out = []
    root = folder.resolve()
    for path in sorted(folder.iterdir(), key=lambda p: p.name.casefold()):
        if path.is_file() and not path.is_symlink() and path.suffix.lower() in _ARTIFACT_EXTENSIONS:
            resolved = path.resolve()
            if root not in resolved.parents:
                continue
            out.append({"name": path.name, "path": f"{folder.name}/{path.name}",
                        "size": resolved.stat().st_size, "extension": path.suffix.lower()})
    return out


def sculta_artifact(relative: str) -> Path:
    value = str(relative or "").replace("\\", "/").strip(" /")
    parts = Path(value).parts
    if not value or ":" in value or any(part in ("", ".", "..") for part in parts):
        raise ValueError("A safe project-relative artifact path is required.")
    root = (citadel_workspace.workspace_dir() / "Sculta-Projects").resolve()
    candidate = root
    for part in parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError("Sculta artifact paths cannot traverse symbolic links.")
    path = candidate.resolve()
    if root not in path.parents or path.suffix.lower() not in _ARTIFACT_EXTENSIONS or not path.is_file():
        raise ValueError("Sculta artifact was not found inside the allowed workspace.")
    return path

# Best-effort child cleanup if the desktop process exits normally or crashes through Python shutdown.
atexit.register(stop_castle_service)
