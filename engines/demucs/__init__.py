"""06. Demucs optional adapter (MIT — neural vocal/instrumental separation)."""
from __future__ import annotations
import importlib.util
from typing import Any, Dict

LICENSE = "MIT"
REPO = "https://github.com/facebookresearch/demucs.git"

def status() -> Dict[str, Any]:
    avail = importlib.util.find_spec("demucs") is not None
    return {
        "engine": "demucs", "repo": REPO, "license": LICENSE, "installed": avail,
        "fallback": "ffmpeg_mid_side_fallback (active)",
        "note": "Optional heavy PyTorch dependency (not auto-installed). Mid/side vocal/karaoke fallback works immediately at ₹0.",
    }
