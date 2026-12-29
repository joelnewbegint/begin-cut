"""01. Remotion integration adapter (React kinetic typography & template generator)."""
from __future__ import annotations
import os, shutil
from typing import Any, Dict

LICENSE = "Custom Remotion License (free for individuals/teams <=3)"
REPO = "https://github.com/remotion-dev/remotion.git"

def status() -> Dict[str, Any]:
    return {"engine": "remotion", "repo": REPO, "license": LICENSE, "node_available": shutil.which("node") is not None, "installed": os.path.isdir("node_modules/remotion"), "mode": "template_generator_and_optional_render"}

def generate_lyric_template(title: str, lines: list[str], out_tsx: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_tsx)), exist_ok=True)
    items = ",\n".join(f'  "{ln.replace(chr(34), chr(39))}"' for ln in lines)
    code = f'''import React from "react";
import {{AbsoluteFill, interpolate, useCurrentFrame}} from "remotion";

const LINES = [
{items}
];

export const BeginCutLyric: React.FC = () => {{
  const frame = useCurrentFrame();
  const idx = Math.min(LINES.length - 1, Math.floor(frame / 90));
  const opacity = interpolate(frame % 90, [0, 15, 75, 90], [0, 1, 1, 0]);
  return (
    <AbsoluteFill style={{{{backgroundColor: "#0a0a0d", justifyContent: "center", alignItems: "center"}}}}>
      <h1 style={{{{color: "#f5c842", fontSize: 56, opacity, textAlign: "center", padding: 48}}}}>{{LINES[idx]}}</h1>
    </AbsoluteFill>
  );
}};
'''
    with open(out_tsx, "w", encoding="utf-8") as fh:
        fh.write(code)
    return os.path.abspath(out_tsx)
