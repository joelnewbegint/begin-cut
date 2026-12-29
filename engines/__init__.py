"""Engine availability adapters for BEGIN CUT."""

from __future__ import annotations

import os
import shutil
from typing import Dict


def get_engine_status() -> Dict[str, bool]:
    return {
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "canvas": shutil.which("node") is not None and any(os.path.exists(p) for p in ("/usr/bin/google-chrome", "/usr/bin/chromium")),
        "threejs": shutil.which("node") is not None and any(os.path.exists(p) for p in ("/usr/bin/google-chrome", "/usr/bin/chromium")),
        "blender": shutil.which("blender") is not None,
        "remotion": os.path.isdir("node_modules/remotion"),
        "moviepy": _can_import("moviepy"),
        "whisper": _can_import("whisper") or _can_import("faster_whisper"),
        "comfyui": bool(os.environ.get("COMFYUI_URL")),
    }


def _can_import(name: str) -> bool:
    import importlib.util

    return importlib.util.find_spec(name) is not None
