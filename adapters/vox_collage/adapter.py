"""Independent local editorial paper-collage adapter + optional Unsora MCP stub.

Upstream sadekxD/vox-style-collage-video-skill carries NO LICENSE file, so ZERO
source code or assets from it are copied or redistributed.
"""

from __future__ import annotations

import os
from typing import Any, Dict


def status() -> Dict[str, Any]:
    unsora_configured = bool(os.environ.get("UNSORA_API_KEY") or os.environ.get("UNSORA_MCP_URL"))
    return {
        "adapter": "vox_collage",
        "upstream_license": "NONE (no code redistributed)",
        "local_implementation": "BEGIN CUT original FFmpeg+Python+Canvas+SVG collage engine",
        "local_ready": True,
        "optional_unsora_mcp": {
            "configured": unsora_configured,
            "required": False,
            "note": "Unsora MCP is strictly optional; local rendering works with $0 API cost.",
        },
    }
