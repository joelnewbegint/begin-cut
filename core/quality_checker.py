"""Automated FFprobe + frame inspection QA checker for BEGIN CUT."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from typing import Any, Dict, List, Optional

import numpy as np
from PIL import Image


def probe_media(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Media file not found: {path}")
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        path,
    ]
    out = subprocess.check_output(cmd, text=True, timeout=20)
    return json.loads(out)


def _sample_frames(video_path: str, duration: float, count: int = 8) -> List[np.ndarray]:
    frames: List[np.ndarray] = []
    if duration <= 0.1:
        return frames
    times = np.linspace(min(0.15, duration * 0.1), max(0.2, duration - 0.15), num=min(count, max(2, int(duration * 2))))
    with tempfile.TemporaryDirectory(prefix="begincut-qa-") as tmpdir:
        for i, t in enumerate(times):
            out_png = os.path.join(tmpdir, f"f_{i:02d}.png")
            res = subprocess.run(
                [
                    "ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", video_path,
                    "-frames:v", "1", "-vf", "scale=320:-2", out_png,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=15,
            )
            if res.returncode == 0 and os.path.exists(out_png):
                frames.append(np.asarray(Image.open(out_png).convert("RGB"), dtype=np.float32))
    return frames


def _check_audio_levels(video_path: str) -> Dict[str, Any]:
    res = subprocess.run(
        [
            "ffmpeg", "-i", video_path, "-af", "volumedetect",
            "-vn", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        timeout=25,
    )
    mean_db = None
    max_db = None
    for line in res.stderr.splitlines():
        if "mean_volume:" in line:
            try:
                mean_db = float(line.split("mean_volume:")[1].split("dB")[0].strip())
            except Exception:
                pass
        elif "max_volume:" in line:
            try:
                max_db = float(line.split("max_volume:")[1].split("dB")[0].strip())
            except Exception:
                pass
    return {"mean_volume_db": mean_db, "max_volume_db": max_db, "clipping": (max_db is not None and max_db >= -0.05)}


def validate_video(
    video_path: str,
    expected_aspect: Optional[str] = None,
    expected_duration: Optional[float] = None,
    require_audio: bool = True,
    subtitles_path: Optional[str] = None,
    tamil_text: Optional[str] = None,
    report_path: Optional[str] = None,
) -> Dict[str, Any]:
    issues: List[Dict[str, Any]] = []
    warnings: List[str] = []
    checks: Dict[str, Any] = {}

    if not os.path.exists(video_path) or os.path.getsize(video_path) == 0:
        return {
            "passed": False,
            "video_path": video_path,
            "issues": [{"severity": "error", "code": "MISSING_OR_EMPTY_FILE", "message": "Output MP4 missing or 0 bytes."}],
            "warnings": [],
            "checks": {},
        }

    try:
        info = probe_media(video_path)
    except Exception as exc:
        return {
            "passed": False,
            "video_path": video_path,
            "issues": [{"severity": "error", "code": "CORRUPT_MEDIA", "message": f"FFprobe failed: {exc}"}],
            "warnings": [],
            "checks": {},
        }

    streams = info.get("streams", [])
    fmt = info.get("format", {})
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if not v_stream:
        issues.append({"severity": "error", "code": "NO_VIDEO_STREAM", "message": "No video stream found."})
        return {"passed": False, "video_path": video_path, "issues": issues, "warnings": warnings, "checks": checks}

    width = int(v_stream.get("width", 0))
    height = int(v_stream.get("height", 0))
    v_dur = float(v_stream.get("duration") or fmt.get("duration") or 0.0)
    f_size = os.path.getsize(video_path)

    checks.update({
        "width": width,
        "height": height,
        "codec": v_stream.get("codec_name", ""),
        "pix_fmt": v_stream.get("pix_fmt", ""),
        "video_duration_s": round(v_dur, 3),
        "file_size_bytes": f_size,
        "has_audio": a_stream is not None,
    })

    if expected_aspect:
        target_map = {"16:9": 16 / 9, "9:16": 9 / 16, "1:1": 1.0, "4:5": 4 / 5}
        if expected_aspect in target_map and height > 0:
            actual_r = width / height
            if abs(actual_r - target_map[expected_aspect]) > 0.05:
                issues.append({
                    "severity": "error",
                    "code": "ASPECT_RATIO_MISMATCH",
                    "message": f"Expected {expected_aspect}, got {width}x{height} ({actual_r:.3f}).",
                })

    if expected_duration is not None and abs(v_dur - expected_duration) > max(1.0, expected_duration * 0.15):
        warnings.append(f"Duration {v_dur:.2f}s differs from target {expected_duration:.2f}s.")

    # Audio checks
    if a_stream is None:
        if require_audio:
            warnings.append("No audio stream present in output.")
    else:
        a_dur = float(a_stream.get("duration") or v_dur)
        checks["audio_duration_s"] = round(a_dur, 3)
        checks["audio_codec"] = a_stream.get("codec_name", "")
        if abs(a_dur - v_dur) > 0.75:
            warnings.append(f"Audio/video duration mismatch: audio={a_dur:.2f}s, video={v_dur:.2f}s.")
        levels = _check_audio_levels(video_path)
        checks["audio_levels"] = levels
        if levels.get("clipping"):
            warnings.append(f"Potential audio clipping detected (max_volume={levels['max_volume_db']} dB).")
        if levels.get("mean_volume_db") is not None and levels["mean_volume_db"] < -65.0:
            warnings.append("Audio stream is nearly silent.")

    # Frame checks: black frames & frozen frames
    frames = _sample_frames(video_path, v_dur, count=8)
    if frames:
        lumas = [float(np.mean(f)) for f in frames]
        black_count = sum(1 for l in lumas if l < 4.5)
        diffs = [float(np.mean(np.abs(frames[i] - frames[i - 1]))) for i in range(1, len(frames))]
        frozen_pairs = sum(1 for d in diffs if d < 0.35)
        checks["frame_luma_mean"] = round(float(np.mean(lumas)), 2)
        checks["black_sample_frames"] = black_count
        checks["frozen_sample_pairs"] = frozen_pairs
        checks["motion_delta_mean"] = round(float(np.mean(diffs)) if diffs else 0.0, 2)
        if black_count >= len(frames) - 1:
            issues.append({"severity": "error", "code": "ALL_BLACK_FRAMES", "message": "Rendered video appears completely black."})
        elif black_count > len(frames) // 2:
            warnings.append(f"{black_count}/{len(frames)} sampled frames are nearly black.")
        if diffs and frozen_pairs == len(diffs):
            warnings.append("All sampled frames appear static (minimal motion detected).")

    # Subtitle check
    if subtitles_path:
        if not os.path.exists(subtitles_path):
            warnings.append(f"Subtitle file missing: {subtitles_path}")
        else:
            with open(subtitles_path, "r", encoding="utf-8") as fh:
                sub_txt = fh.read().strip()
            checks["subtitle_bytes"] = len(sub_txt.encode("utf-8"))
            if not sub_txt:
                warnings.append("Subtitle file is empty.")

    # Tamil font / shaping check
    if tamil_text:
        try:
            from PIL import features

            raqm = bool(features.check("raqm") and features.check("harfbuzz"))
            checks["tamil_shaping_ready"] = raqm
            if not raqm:
                warnings.append("Pillow lacks HarfBuzz/raqm; use Chromium or libass for Tamil text rendering.")
        except Exception:
            warnings.append("Unable to verify Pillow Tamil shaping support.")

    passed = all(i["severity"] != "error" for i in issues)
    report = {
        "passed": passed,
        "video_path": os.path.abspath(video_path),
        "issues": issues,
        "warnings": warnings,
        "checks": checks,
    }
    if report_path:
        os.makedirs(os.path.dirname(os.path.abspath(report_path)), exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)
    return report
