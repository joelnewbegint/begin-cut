"""Professional non-destructive FFmpeg video editing engine for BEGIN CUT."""

from __future__ import annotations

import os
import re
import subprocess
from typing import Any, Dict, List, Optional

from modules.color_grading.engine import ffmpeg_filter_for_preset


def _run(cmd: List[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def trim_clip(src: str, dst: str, start: float, end: float) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    dur = max(0.1, end - start)
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{start:.3f}", "-i", src, "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst,
    ])
    return os.path.abspath(dst)


def merge_clips(inputs: List[str], dst: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    lst = f"{dst}.list.txt"
    with open(lst, "w", encoding="utf-8") as fh:
        for p in inputs:
            safe = os.path.abspath(p).replace("'", "'\\''")
            fh.write(f"file '{safe}'\n")
    try:
        _run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", lst,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst,
        ])
    finally:
        if os.path.exists(lst):
            os.unlink(lst)
    return os.path.abspath(dst)


def detect_scenes(src: str, threshold: float = 12.0) -> List[float]:
    res = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", src,
            "-vf", f"scdet=threshold={threshold}",
            "-an", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    cuts: List[float] = []
    for line in res.stderr.splitlines():
        m = re.search(r"lavfi\.scd\.time:\s*([\d.]+)", line)
        if m:
            cuts.append(round(float(m.group(1)), 3))
    return cuts


def change_speed(src: str, dst: str, speed: float = 0.5, has_audio: bool = True) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    spd = max(0.25, min(4.0, float(speed)))
    vf = f"setpts={1.0 / spd:.4f}*PTS"
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-vf", vf]
    if has_audio:
        # Chain atempo safely within 0.5..2.0 bounds
        af_parts = []
        rem = spd
        while rem > 2.0:
            af_parts.append("atempo=2.0")
            rem /= 2.0
        while rem < 0.5:
            af_parts.append("atempo=0.5")
            rem /= 0.5
        af_parts.append(f"atempo={rem:.4f}")
        cmd.extend(["-af", ",".join(af_parts), "-c:a", "aac", "-b:a", "192k"])
    else:
        cmd.append("-an")
    cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-movflags", "+faststart", dst])
    _run(cmd)
    return os.path.abspath(dst)


def reverse_clip(src: str, dst: str, has_audio: bool = False) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-vf", "reverse"]
    if has_audio:
        cmd.extend(["-af", "areverse", "-c:a", "aac"])
    else:
        cmd.append("-an")
    cmd.extend(["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", dst])
    _run(cmd)
    return os.path.abspath(dst)


def stabilize_video(src: str, dst: str, rx: int = 24, ry: int = 24) -> str:
    """Two-pass vidstab stabilization when available, falling back to deshake."""
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    trf = f"{dst}.trf"
    try:
        _run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
            "-vf", f"vidstabdetect=shakiness=6:accuracy=10:result={trf}", "-f", "null", "-",
        ])
        _run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
            "-vf", f"vidstabtransform=input={trf}:smoothing=15:optzoom=1",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", dst,
        ])
    except Exception:
        _run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
            "-vf", f"deshake=rx={rx}:ry={ry}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", dst,
        ])
    finally:
        if os.path.exists(trf):
            os.unlink(trf)
    return os.path.abspath(dst)


def chromakey_composite(fg_video: str, bg_video: str, dst: str, color: str = "0x00ff00", similarity: float = 0.25, blend: float = 0.08) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    fc = f"[1:v]scale=iw:ih[bg];[0:v]chromakey={color}:{similarity}:{blend}[fg];[bg][fg]overlay=shortest=1:format=auto[out]"
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", fg_video, "-i", bg_video, "-filter_complex", fc,
        "-map", "[out]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", dst,
    ])
    return os.path.abspath(dst)


def convert_aspect_ratio(src: str, dst: str, target_aspect: str = "9:16", mode: str = "blur_pad") -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    dims = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}
    tw, th = dims.get(target_aspect, (1080, 1920))
    if mode == "crop":
        vf = f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}"
    else:
        vf = (
            f"split[bg][fg];"
            f"[bg]scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},boxblur=20:10[b];"
            f"[fg]scale={tw}:{th}:force_original_aspect_ratio=decrease[f];"
            f"[b][f]overlay=(W-w)/2:(H-h)/2"
        )
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
        "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", "-pix_fmt", "yuv420p", dst,
    ])
    return os.path.abspath(dst)


def add_watermark(src: str, watermark_img: str, dst: str, x: str = "W-w-28", y: str = "28", opacity: float = 0.72) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    fc = f"[1:v]format=rgba,colorchannelmixer=aa={opacity:.2f}[wm];[0:v][wm]overlay={x}:{y}[out]"
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", src, "-i", watermark_img, "-filter_complex", fc,
        "-map", "[out]", "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", dst,
    ])
    return os.path.abspath(dst)


def apply_color_preset_video(src: str, dst: str, preset: str = "cinematic_warm") -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    vf = ffmpeg_filter_for_preset(preset)
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
        "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", "-pix_fmt", "yuv420p", dst,
    ])
    return os.path.abspath(dst)


def apply_motion_blur_video(src: str, dst: str, frames: int = 3) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
        "-vf", f"tmix=frames={frames}:weights='1 2 1'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", "-pix_fmt", "yuv420p", dst,
    ])
    return os.path.abspath(dst)


def compress_video(src: str, dst: str, crf: int = 26) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", dst,
    ])
    return os.path.abspath(dst)


def make_before_after_comparison(raw_video: str, edited_video: str, dst: str, width: int = 1280, height: int = 720) -> str:
    """Create a synchronized side-by-side Before | After MP4."""
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    hw = width // 2
    fc = (
        f"[0:v]scale={hw}:{height}:force_original_aspect_ratio=decrease,pad={hw}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x0A0A0D[left];"
        f"[1:v]scale={hw}:{height}:force_original_aspect_ratio=decrease,pad={hw}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x0A0A0D[right];"
        f"[left][right]hstack=inputs=2,drawbox=x={hw-2}:y=0:w=4:h={height}:color=0xF5C842:t=fill[out]"
    )
    _run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", raw_video, "-i", edited_video,
        "-filter_complex", fc, "-map", "[out]", "-map", "1:a?", "-shortest",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst,
    ])
    return os.path.abspath(dst)
