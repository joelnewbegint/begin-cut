"""03. Motion Canvas integration adapter (MIT — programmable TS motion graphics)."""
from __future__ import annotations
import os, shutil
from typing import Any, Dict

LICENSE = "MIT"
REPO = "https://github.com/motion-canvas/motion-canvas.git"

def status() -> Dict[str, Any]:
    return {"engine": "motion_canvas", "repo": REPO, "license": LICENSE, "node_available": shutil.which("node") is not None, "installed": os.path.isdir("node_modules/@motion-canvas/core"), "mode": "scene_script_generator"}

def generate_motion_canvas_scene(lines: list[str], out_ts: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_ts)), exist_ok=True)
    safe_first = (lines[0] if lines else "BEGIN CUT").replace('"', "'")
    code = f'''import {{makeScene2D, Txt}} from "@motion-canvas/2d";
import {{createRef, waitFor}} from "@motion-canvas/core";

export default makeScene2D(function* (view) {{
  view.fill("#0a0a0d");
  const title = createRef<Txt>();
  view.add(<Txt ref={{title}} text={{"{safe_first}"}} fill={{"#f5c842"}} fontSize={{58}} opacity={{0}} />);
  yield* title().opacity(1, 0.8);
  yield* waitFor(2.0);
  yield* title().opacity(0, 0.6);
}});
'''
    with open(out_ts, "w", encoding="utf-8") as fh:
        fh.write(code)
    return os.path.abspath(out_ts)
