# SPDX-License-Identifier: GPL-3.0-or-later
"""Launch optional native Sculta MCP server (CLI only — safe to import)."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import citadel_paths
ROOT = Path(citadel_paths.install_root())


def binary_path() -> Path:
    base = Path(citadel_paths.data_dir("tools")) / "sculta"
    if os.name == "nt":
        return base / "sculta-mcp.exe"
    return base / "sculta-mcp"


def available() -> bool:
    return binary_path().is_file()


def main() -> int:
    import citadel_workspace

    binary = binary_path()
    if not binary.is_file():
        sys.stderr.write("Sculta MCP binary for this operating system is not installed.\n")
        return 2
    try:
        root = citadel_workspace.workspace_dir() / "Sculta-Projects"
        proc = subprocess.Popen(
            [str(binary), "--root", str(root)],
            cwd=str(ROOT),
            stdin=sys.stdin.buffer,
            stdout=sys.stdout.buffer,
            stderr=sys.stderr.buffer,
        )
        return int(proc.wait())
    except Exception as exc:
        sys.stderr.write(f"Could not launch Sculta MCP: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
