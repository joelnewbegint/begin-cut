"""Sequential scene render manager with caching, resume, and CPU fallback."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from typing import Any, Callable, Dict, List, Optional

from core.hardware_detector import detect_hardware, query_gpu_memory_mb


def _hash_payload(payload: Dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def encode_frames_to_mp4(
    frame_iter: Any,
    width: int,
    height: int,
    fps: int,
    out_mp4: str,
    encoder: str = "libx264",
    preset: str = "medium",
    crf: int = 20,
    threads: int = 0,
    audio_path: Optional[str] = None,
    progress_cb: Optional[Callable[[int, int], None]] = None,
    total_frames: int = 0,
) -> Dict[str, Any]:
    """Pipe raw RGB24 numpy arrays or bytes directly into FFmpeg H.264 MP4."""
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("FFmpeg not found on PATH.")

    def _build_cmd(use_encoder: str) -> List[str]:
        cmd = [
            ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{width}x{height}",
            "-r", str(fps),
            "-i", "-",
        ]
        if audio_path and os.path.exists(audio_path):
            cmd.extend(["-i", audio_path, "-shortest"])
        if use_encoder == "h264_nvenc":
            cmd.extend(["-c:v", "h264_nvenc", "-preset", "p4", "-cq", str(crf)])
        elif use_encoder == "h264_videotoolbox":
            cmd.extend(["-c:v", "h264_videotoolbox", "-b:v", "6M"])
        else:
            cmd.extend(["-c:v", "libx264", "-preset", preset, "-crf", str(crf)])
            if threads > 0:
                cmd.extend(["-threads", str(threads)])
        cmd.extend(["-pix_fmt", "yuv420p", "-movflags", "+faststart"])
        if audio_path and os.path.exists(audio_path):
            cmd.extend(["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"])
        cmd.append(out_mp4)
        return cmd

    start_t = time.time()
    used_encoder = encoder
    cmd = _build_cmd(used_encoder)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    frames_written = 0
    try:
        for frame in frame_iter:
            raw = frame.tobytes() if hasattr(frame, "tobytes") else frame
            if proc.stdin:
                proc.stdin.write(raw)
            frames_written += 1
            if progress_cb and total_frames > 0 and (frames_written % max(1, total_frames // 20) == 0 or frames_written == total_frames):
                progress_cb(frames_written, total_frames)
        if proc.stdin:
            proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg encode failed ({used_encoder}): {stderr.strip()}")
    except BrokenPipeError:
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        proc.wait()
        raise RuntimeError(f"FFmpeg pipe closed unexpectedly ({used_encoder}): {stderr.strip()}")

    elapsed = round(time.time() - start_t, 2)
    return {
        "output": os.path.abspath(out_mp4),
        "frames": frames_written,
        "width": width,
        "height": height,
        "fps": fps,
        "encoder": used_encoder,
        "elapsed_s": elapsed,
        "gpu_mem": query_gpu_memory_mb(),
    }


def concat_scene_clips(clip_paths: List[str], out_mp4: str, audio_path: Optional[str] = None) -> str:
    """Losslessly concatenate rendered scene MP4 segments and optionally mux audio."""
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    list_file = f"{out_mp4}.concat.txt"
    with open(list_file, "w", encoding="utf-8") as fh:
        for p in clip_paths:
            safe = os.path.abspath(p).replace("'", "'\\''")
            fh.write(f"file '{safe}'\n")
    try:
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list_file]
        if audio_path and os.path.exists(audio_path):
            cmd.extend(["-i", audio_path, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest"])
        else:
            cmd.extend(["-c", "copy"])
        cmd.extend(["-movflags", "+faststart", out_mp4])
        subprocess.run(cmd, check=True)
    finally:
        if os.path.exists(list_file):
            os.unlink(list_file)
    return os.path.abspath(out_mp4)


def extract_thumbnail_webp(video_path: str, out_webp: str, at_seconds: float = 1.5, width: int = 640) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_webp)), exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{max(0.0, at_seconds):.3f}", "-i", video_path,
            "-frames:v", "1", "-vf", f"scale={width}:-2",
            "-c:v", "libwebp", "-quality", "82", out_webp,
        ],
        check=True,
    )
    return os.path.abspath(out_webp)


def create_proxy_video(input_video: str, out_proxy: str, height: int = 540) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_proxy)), exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", input_video,
            "-vf", f"scale=-2:{height}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
            "-c:a", "aac", "-b:a", "96k", out_proxy,
        ],
        check=True,
    )
    return os.path.abspath(out_proxy)


class RenderManager:
    """Manages cached sequential scene renders with resume capability."""

    def __init__(self, cache_dir: str) -> None:
        self.cache_dir = os.path.abspath(cache_dir)
        os.makedirs(self.cache_dir, exist_ok=True)
        self.state_file = os.path.join(self.cache_dir, "render_state.json")
        self.hw = detect_hardware()

    def cache_path_for(self, scene_key: str, params: Dict[str, Any]) -> str:
        digest = _hash_payload(params)
        return os.path.join(self.cache_dir, f"{scene_key}_{digest}.mp4")

    def has_cached(self, scene_key: str, params: Dict[str, Any]) -> Optional[str]:
        p = self.cache_path_for(scene_key, params)
        if os.path.exists(p) and os.path.getsize(p) > 2048:
            return p
        return None

    def save_state(self, state: Dict[str, Any]) -> None:
        with open(self.state_file, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2)

    def load_state(self) -> Dict[str, Any]:
        if not os.path.exists(self.state_file):
            return {}
        try:
            with open(self.state_file, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return {}

    def cleanup_cache(self, keep_final: bool = True) -> int:
        removed = 0
        for name in os.listdir(self.cache_dir):
            if keep_final and name.startswith("final"):
                continue
            p = os.path.join(self.cache_dir, name)
            if os.path.isfile(p):
                os.unlink(p)
                removed += 1
        return removed
