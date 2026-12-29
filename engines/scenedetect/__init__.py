"""07. PySceneDetect integration adapter (BSD-3-Clause — shot boundary analysis)."""
from __future__ import annotations
import importlib.util
from typing import Any, Dict, List

LICENSE = "BSD-3-Clause"
REPO = "https://github.com/Breakthrough/PySceneDetect.git"

def status() -> Dict[str, Any]:
    avail = importlib.util.find_spec("scenedetect") is not None
    ver = __import__("scenedetect").__version__ if avail else ""
    return {"engine": "scenedetect", "repo": REPO, "license": LICENSE, "installed": avail, "version": ver}

def detect_shots(video_path: str, threshold: float = 26.0) -> List[Dict[str, float]]:
    from scenedetect import ContentDetector, detect
    scenes = detect(video_path, ContentDetector(threshold=threshold))
    return [{"start_s": round(s[0].get_seconds(), 3), "end_s": round(s[1].get_seconds(), 3)} for s in scenes]
