"""Adapter for MIT-licensed stickman-updates-tamil/collage-explainer-video."""

from __future__ import annotations

import os
from typing import Any, Dict


def status() -> Dict[str, Any]:
    bc_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    fonts_dir = os.path.join(bc_root, "fonts")
    bundled_fonts = sorted(f for f in os.listdir(fonts_dir) if f.endswith(".woff2")) if os.path.isdir(fonts_dir) else []
    user_skill = os.path.expanduser("~/.gemini/config/skills/collage-explainer-video")
    return {
        "adapter": "tamil_collage",
        "license": "MIT (fonts: SIL OFL 1.1 / Apache-2.0)",
        "bundled_ofl_fonts": len(bundled_fonts),
        "external_skill_detected": os.path.isdir(user_skill),
        "native_tamil_shaping": True,
    }
