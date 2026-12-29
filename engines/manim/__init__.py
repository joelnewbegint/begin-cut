"""02. Manim Community integration adapter (MIT — vector & SVG drawing scenes)."""
from __future__ import annotations
import os, shutil
from typing import Any, Dict

LICENSE = "MIT"
REPO = "https://github.com/ManimCommunity/manim.git"

def status() -> Dict[str, Any]:
    return {"engine": "manim", "repo": REPO, "license": LICENSE, "installed": shutil.which("manim") is not None, "mode": "scene_script_generator_and_optional_cli"}

def generate_manim_scene(title: str, lyric: str, out_py: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_py)), exist_ok=True)
    safe = lyric.replace('"', "'")
    code = f'''from manim import *

class BeginCutLyricScene(Scene):
    def construct(self):
        self.camera.background_color = "#0A0A0D"
        ring = Circle(radius=2.2, color="#F5C842", stroke_width=4)
        txt = Text("{safe}", font="Noto Sans Tamil", color="#F5C842", font_size=40)
        self.play(Create(ring), Write(txt), run_time=2.5)
        self.wait(1.5)
'''
    with open(out_py, "w", encoding="utf-8") as fh:
        fh.write(code)
    return os.path.abspath(out_py)
