"""04. Librosa integration adapter (ISC — real BPM, beat, onset & energy sync)."""
from __future__ import annotations
import importlib.util
from typing import Any, Dict

LICENSE = "ISC"
REPO = "https://github.com/librosa/librosa.git"

def status() -> Dict[str, Any]:
    avail = importlib.util.find_spec("librosa") is not None
    ver = __import__("librosa").__version__ if avail else ""
    return {"engine": "librosa", "repo": REPO, "license": LICENSE, "installed": avail, "version": ver}

def analyze(audio_path: str) -> Dict[str, Any]:
    import importlib
    return importlib.import_module("beat-sync").analyze_music(audio_path)
