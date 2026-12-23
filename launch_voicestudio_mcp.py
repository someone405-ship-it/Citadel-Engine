# SPDX-License-Identifier: GPL-3.0-or-later
"""Point MCP clients at VoiceStudio's mounted HTTP MCP (requires app running)."""
from __future__ import annotations

import json
import sys

import voice_studio_bridge as vs


def main() -> int:
    st = vs.status()
    if not st.get("running"):
        sys.stderr.write(
            "VoiceStudio is not running.\n"
            "Open Voice Studio from Citadel (or launch VoiceStudio), wait until healthy,\n"
            f"then connect MCP clients to {vs.mcp_url()}\n"
        )
        sys.stderr.write(json.dumps(st, indent=2) + "\n")
        return 2
    sys.stdout.write(
        json.dumps(
            {
                "ok": True,
                "message": "VoiceStudio MCP is mounted on the running app.",
                "url": vs.mcp_url(),
                "config": {
                    "mcpServers": {
                        "voicestudio": {
                            "url": vs.mcp_url(),
                            "headers": {"X-OmniVoice-Client-Id": "citadel-engine"},
                        }
                    }
                },
            },
            indent=2,
        )
        + "\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
