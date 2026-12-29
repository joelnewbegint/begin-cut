"""Optional external AI provider registry (strictly opt-in, never required)."""

from __future__ import annotations

import os
from typing import Any, Dict, List


def list_providers() -> List[Dict[str, Any]]:
    return [
        {"id": "local_procedural", "kind": "render+audio", "cost": "$0 local", "enabled": True, "required": True},
        {"id": "edge_tts", "kind": "tts", "cost": "free online", "enabled": True, "required": False},
        {"id": "unsora_mcp", "kind": "image+video+music", "cost": "paid external (optional)", "enabled": bool(os.environ.get("UNSORA_API_KEY")), "required": False},
        {"id": "comfyui", "kind": "local diffusion", "cost": "$0 local GPU", "enabled": bool(os.environ.get("COMFYUI_URL")), "required": False},
        {"id": "elevenlabs", "kind": "tts", "cost": "paid external (optional)", "enabled": bool(os.environ.get("ELEVENLABS_API_KEY")), "required": False},
    ]
