"""08. MoviePy 2.x integration adapter (MIT — compositing, merging, clip export)."""
from __future__ import annotations
import importlib.util, os
from typing import Any, Dict, List

LICENSE = "MIT"
REPO = "https://github.com/Zulko/moviepy.git"

def status() -> Dict[str, Any]:
    avail = importlib.util.find_spec("moviepy") is not None
    ver = __import__("moviepy").__version__ if avail else ""
    return {"engine": "moviepy", "repo": REPO, "license": LICENSE, "installed": avail, "version": ver}

def concat_videos(input_paths: List[str], out_mp4: str, fps: int = 24) -> str:
    from moviepy import VideoFileClip, concatenate_videoclips
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    clips = [VideoFileClip(p) for p in input_paths]
    try:
        final = concatenate_videoclips(clips, method="compose")
        final.write_videofile(out_mp4, fps=fps, codec="libx264", audio_codec="aac", logger=None)
        final.close()
    finally:
        for c in clips:
            c.close()
    return os.path.abspath(out_mp4)
