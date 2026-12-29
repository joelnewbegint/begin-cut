"""05. WhisperX optional adapter (BSD-2-Clause — forced alignment & ASR)."""
from __future__ import annotations
import importlib.util
from typing import Any, Dict

LICENSE = "BSD-2-Clause"
REPO = "https://github.com/m-bain/whisperX.git"

def status() -> Dict[str, Any]:
    avail = importlib.util.find_spec("whisperx") is not None
    return {
        "engine": "whisperx", "repo": REPO, "license": LICENSE, "installed": avail,
        "note": "Optional heavy GPU dependency (not auto-installed to protect 6GB VRAM/disk). Edge TTS WordBoundary or line-level alignment active.",
    }
