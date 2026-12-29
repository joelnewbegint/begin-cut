"""Optional Godot real-time 3D engine adapter."""

from __future__ import annotations

import shutil
from typing import Any, Dict

ENGINE_NAME = "godot"
OPTIONAL = True


def status() -> Dict[str, Any]:
    path = shutil.which("godot") or shutil.which("godot4")
    return {
        "engine": "godot",
        "available": bool(path),
        "path": path,
        "license": "MIT",
        "note": "Optional real-time 3D engine adapter (not required by BEGIN CUT).",
    }
