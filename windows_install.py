# SPDX-License-Identifier: GPL-3.0-or-later
"""Register / unregister Citadel Engine in Windows Start Menu and Apps & Features."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

APP_NAME = "Citadel Engine"
APP_KEY = "CitadelEngine"
PUBLISHER = "Citadel Engine"


def _root() -> Path:
    import citadel_paths

    return Path(citadel_paths.install_root())


def _exe() -> Path:
    root = _root()
    for name in ("CitadelEngine.exe", "CitadelEngine.cmd"):
        p = root / name
        if p.is_file():
            return p
    # Source / localhost fallback
    py = root / "start_localhost.py"
    if py.is_file():
        return py
    return root / "app.py"


def _icon() -> Path:
    root = _root()
    for cand in (
        root / "CitadelEngine.ico",
        root / "app_icon" / "citadel-engine-256.png",
        root / "app_icon" / "citadel-engine-1024.png",
    ):
        if cand.is_file():
            return cand
    return _exe()


def status() -> dict[str, Any]:
    if sys.platform != "win32":
        return {"ok": True, "platform": sys.platform, "installed": False, "supported": False}
    try:
        import winreg

        key_path = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{APP_KEY}"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path):
            return {
                "ok": True,
                "platform": "win32",
                "installed": True,
                "supported": True,
                "name": APP_NAME,
                "exe": str(_exe()),
            }
    except OSError:
        return {
            "ok": True,
            "platform": "win32",
            "installed": False,
            "supported": True,
            "name": APP_NAME,
            "exe": str(_exe()),
        }


def install() -> dict[str, Any]:
    if sys.platform != "win32":
        return {"ok": False, "error": "Windows only"}
    exe = _exe()
    if not exe.is_file():
        return {"ok": False, "error": f"App not found at {exe}"}
    icon = _icon()
    root = _root()

    # Start Menu shortcut via PowerShell
    programs = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
    programs.mkdir(parents=True, exist_ok=True)
    lnk = programs / f"{APP_NAME}.lnk"
    target = str(exe)
    workdir = str(root)
    icon_loc = str(icon)
    if exe.suffix.lower() == ".py":
        # pythonw or python for source runs
        py = sys.executable
        target = py
        args = f'"{exe}"'
    else:
        args = ""

    ps = f'''
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{lnk}")
$Shortcut.TargetPath = "{target}"
$Shortcut.WorkingDirectory = "{workdir}"
$Shortcut.IconLocation = "{icon_loc}"
$Shortcut.Description = "{APP_NAME}"
'''
    if args:
        ps += f'$Shortcut.Arguments = "{args}"\n'
    ps += "$Shortcut.Save()\n"

    import subprocess

    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except Exception as exc:
        return {"ok": False, "error": f"Shortcut failed: {exc}"}

    # Apps & Features (per-user uninstall registry)
    try:
        import winreg

        key_path = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{APP_KEY}"
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key_path) as key:
            winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
            winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, PUBLISHER)
            winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, icon_loc)
            winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, workdir)
            winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "1.0.0")
            # Uninstall runs our Python uninstall helper or a small cmd
            uninst = root / "Uninstall-CitadelEngine.cmd"
            uninst.write_text(
                "@echo off\r\n"
                f'cd /d "{workdir}"\r\n'
                f'"{sys.executable}" -c "import windows_install; windows_install.uninstall()"\r\n'
                "pause\r\n",
                encoding="utf-8",
            )
            winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, str(uninst))
            winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
            winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
    except Exception as exc:
        return {"ok": False, "error": f"Registry failed: {exc}", "shortcut": str(lnk)}

    return {
        "ok": True,
        "installed": True,
        "shortcut": str(lnk),
        "exe": str(exe),
        "icon": icon_loc,
        "message": f"{APP_NAME} is in Start Menu and Apps & Features (this user).",
    }


def uninstall() -> dict[str, Any]:
    if sys.platform != "win32":
        return {"ok": False, "error": "Windows only"}
    errors: list[str] = []

    programs = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
    lnk = programs / f"{APP_NAME}.lnk"
    try:
        if lnk.is_file():
            lnk.unlink()
    except Exception as exc:
        errors.append(f"shortcut: {exc}")

    try:
        import winreg

        key_path = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{APP_KEY}"
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key_path)
    except FileNotFoundError:
        pass
    except Exception as exc:
        errors.append(f"registry: {exc}")

    try:
        uninst = _root() / "Uninstall-CitadelEngine.cmd"
        if uninst.is_file():
            uninst.unlink()
    except Exception:
        pass

    return {
        "ok": True,
        "installed": False,
        "errors": errors,
        "message": f"{APP_NAME} removed from Start Menu and Apps & Features.",
    }
