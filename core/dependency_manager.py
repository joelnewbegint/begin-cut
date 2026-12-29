"""Dependency and engine availability detector for BEGIN CUT."""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
from dataclasses import asdict, dataclass
from typing import Any, Dict, List


@dataclass
class DependencyStatus:
    name: str
    kind: str  # "binary" | "python" | "font" | "node" | "optional_provider"
    available: bool
    required: bool
    version: str = ""
    path: str = ""
    fallback: str = ""
    notes: str = ""


def _binary_version(binary: str, args: List[str]) -> str:
    try:
        out = subprocess.check_output([binary, *args], text=True, stderr=subprocess.STDOUT, timeout=5)
        return out.strip().splitlines()[0][:120] if out.strip() else ""
    except Exception:
        return ""


def _check_binary(name: str, required: bool, version_args: List[str], fallback: str, notes: str = "") -> DependencyStatus:
    path = shutil.which(name) or ""
    version = _binary_version(path, version_args) if path else ""
    return DependencyStatus(
        name=name,
        kind="binary",
        available=bool(path),
        required=required,
        version=version,
        path=path,
        fallback=fallback,
        notes=notes,
    )


def _check_python(pkg: str, required: bool, fallback: str, notes: str = "") -> DependencyStatus:
    spec = importlib.util.find_spec(pkg)
    version = ""
    if spec is not None:
        try:
            mod = __import__(pkg)
            version = str(getattr(mod, "__version__", ""))[:40]
        except Exception:
            version = "installed"
    return DependencyStatus(
        name=pkg,
        kind="python",
        available=spec is not None,
        required=required,
        version=version,
        fallback=fallback,
        notes=notes,
    )


def _find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME_PATH", ""),
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return ""


def _check_font(label: str, lang: str, fallback: str) -> DependencyStatus:
    if not shutil.which("fc-list"):
        return DependencyStatus(label, "font", False, False, fallback=fallback, notes="fontconfig fc-list not available")
    try:
        out = subprocess.check_output(["fc-list", f":lang={lang}"], text=True, timeout=5)
        lines = [ln for ln in out.splitlines() if ln.strip()]
        return DependencyStatus(
            name=label,
            kind="font",
            available=bool(lines),
            required=(lang == "ta"),
            version=f"{len(lines)} font(s)",
            path=lines[0].split(":")[0] if lines else "",
            fallback=fallback,
        )
    except Exception:
        return DependencyStatus(label, "font", False, False, fallback=fallback)


def check_all_dependencies() -> Dict[str, Any]:
    items: List[DependencyStatus] = [
        _check_binary("ffmpeg", True, ["-version"], "None — install FFmpeg to render MP4."),
        _check_binary("ffprobe", True, ["-version"], "Limited QA checks without FFprobe."),
        _check_binary("node", False, ["--version"], "Python + FFmpeg renderer handles core videos.", "Needed for Three.js/Canvas HTML engine & Remotion."),
        _check_binary("npm", False, ["--version"], "Optional for Studio frontend builds."),
        _check_binary("git", False, ["--version"], "Optional for updates and upstream adapters."),
        _check_binary("blender", False, ["--version"], "Three.js / Python isometric 3D fallback active."),
        _check_binary("espeak-ng", False, ["--version"], "edge-tts or timed silent track fallback."),
        _check_binary("piper", False, ["--version"], "edge-tts or offline fallback."),
        _check_binary("whisper", False, ["--help"], "Script-paced timing alignment fallback."),
        _check_python("PIL", True, "Install Pillow with HarfBuzz/raqm support."),
        _check_python("numpy", True, "Install numpy for procedural audio/frame rendering."),
        _check_python("scipy", False, "NumPy fallback for filters/audio envelopes."),
        _check_python("cv2", False, "PIL/FFmpeg fallback for frame ops & optical flow."),
        _check_python("soundfile", False, "stdlib wave module fallback."),
        _check_python("edge_tts", False, "Offline timed silent track fallback.", "Free neural TTS (supports Tamil ta-IN-ValluvarNeural/PallaviNeural when online)."),
        _check_python("playwright", False, "Python procedural renderer active."),
        _check_python("fastapi", False, "CLI & skill remain fully usable without Studio UI."),
        _check_python("uvicorn", False, "Required only for Begin Cut Studio local server."),
        _check_python("pydantic", False, "Required only for Studio API validation."),
        _check_python("faster_whisper", False, "Script-based timing alignment fallback."),
        _check_python("moviepy", False, "Direct FFmpeg filtergraph engine active (faster & leaner)."),
        _check_font("Tamil Unicode Font", "ta", "Copy bundled OFL Noto/Anek Tamil font into fonts/."),
        _check_font("Hindi Unicode Font", "hi", "Install fonts-noto-core for Devanagari."),
        _check_font("Telugu Unicode Font", "te", "Install fonts-noto-core for Telugu."),
        _check_font("Malayalam Unicode Font", "ml", "Install fonts-noto-core for Malayalam."),
        _check_font("Kannada Unicode Font", "kn", "Install fonts-noto-core for Kannada."),
    ]

    chrome_path = _find_chrome()
    items.append(
        DependencyStatus(
            name="chrome",
            kind="binary",
            available=bool(chrome_path),
            required=False,
            path=chrome_path,
            fallback="Python PIL/NumPy/FFmpeg engine renders all styles locally.",
            notes="Used for Three.js WebGL, HTML Canvas, and SVG deterministic frame capture.",
        )
    )

    # Check PIL raqm / HarfBuzz support explicitly
    raqm_ok = False
    try:
        from PIL import features

        raqm_ok = bool(features.check("raqm") and features.check("harfbuzz"))
    except Exception:
        pass
    items.append(
        DependencyStatus(
            name="pillow_harfbuzz_raqm",
            kind="python",
            available=raqm_ok,
            required=False,
            version="raqm+harfbuzz" if raqm_ok else "missing",
            fallback="Use Chromium/Playwright or libass for Tamil Indic shaping.",
            notes="Ensures Tamil vowel signs & conjunct ligatures never split.",
        )
    )

    # Check optional external MCP providers (never mandatory)
    items.append(
        DependencyStatus(
            name="unsora_mcp_optional",
            kind="optional_provider",
            available=bool(os.environ.get("UNSORA_API_KEY")),
            required=False,
            fallback="BEGIN CUT local FFmpeg+Python+Canvas+SVG collage engine active.",
            notes="Optional external provider; never required for local rendering.",
        )
    )

    # Engine readiness matrix
    has_ffmpeg = any(i.name == "ffmpeg" and i.available for i in items)
    has_pil_np = all(any(i.name == n and i.available for i in items) for n in ("PIL", "numpy"))
    has_chrome = bool(chrome_path)
    has_node = any(i.name == "node" and i.available for i in items)

    engines = {
        "ffmpeg": has_ffmpeg,
        "python_procedural": has_ffmpeg and has_pil_np,
        "canvas": has_ffmpeg and has_chrome and has_node,
        "threejs": has_ffmpeg and has_chrome and has_node,
        "blender": any(i.name == "blender" and i.available for i in items),
        "remotion": has_node and os.path.isdir("node_modules/remotion"),
        "moviepy": any(i.name == "moviepy" and i.available for i in items),
        "whisper": any(i.name in ("whisper", "faster_whisper") and i.available for i in items),
        "comfyui": bool(os.environ.get("COMFYUI_URL")),
        "studio_ui": all(any(i.name == n and i.available for i in items) for n in ("fastapi", "uvicorn")),
    }

    missing_required = [i.name for i in items if i.required and not i.available]
    return {
        "ready": len(missing_required) == 0,
        "missing_required": missing_required,
        "engines": engines,
        "dependencies": [asdict(i) for i in items],
    }
