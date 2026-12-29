"""Professional FFmpeg audio engineering pipeline for AI Voice Over Studio.

Default broadcast specs:
- Sample rate: 48000 Hz
- Editing format: PCM WAV (`pcm_s16le`)
- Preview format: MP3 (192 kbps)
- Final mix loudness target: -14 LUFS
- True peak ceiling: -1.0 dBTP

Original audio files are NEVER modified (non-destructive processing).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from typing import Any, Dict, List, Optional

EQ_PROFILES: Dict[str, str] = {
    "cinematic_deep": "highpass=f=70,equalizer=f=125:w=1.2:g=3.5,equalizer=f=3200:w=1.3:g=2.4,equalizer=f=7500:w=1.5:g=1.2",
    "broadcast_clear": "highpass=f=85,equalizer=f=240:w=1.2:g=1.2,equalizer=f=3500:w=1.4:g=3.0",
    "noir_warm": "highpass=f=75,equalizer=f=150:w=1.2:g=3.0,equalizer=f=4800:w=1.2:g=-1.2",
    "warm_docu": "highpass=f=80,equalizer=f=190:w=1.2:g=2.2,equalizer=f=3000:w=1.4:g=1.8",
    "whisper_intimate": "highpass=f=100,equalizer=f=260:w=1.1:g=2.0,equalizer=f=6000:w=1.4:g=2.6",
    "soft_intimate": "highpass=f=85,equalizer=f=220:w=1.2:g=2.4,equalizer=f=4200:w=1.2:g=0.8",
    "punchy_vocal": "highpass=f=90,equalizer=f=200:w=1.2:g=1.8,equalizer=f=3800:w=1.3:g=3.6",
    "podcast_warm": "highpass=f=80,equalizer=f=170:w=1.1:g=2.8,equalizer=f=3200:w=1.3:g=2.0",
}


def measure_loudness(path: str) -> Dict[str, Any]:
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, timeout=30,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.DOTALL)
    if m:
        try:
            data = json.loads(m.group(0))
            return {
                "input_lufs": float(data.get("input_i", -99)),
                "input_tp": float(data.get("input_tp", -99)),
                "input_lra": float(data.get("input_lra", 0)),
            }
        except Exception:
            pass
    return {}


def master_voice_audio(
    src_path: str,
    dst_path: str,
    eq_profile: str = "broadcast_clear",
    denoise: bool = False,
    deess: bool = True,
    target_lufs: float = -14.0,
    true_peak: float = -1.0,
    sample_rate: int = 48000,
    fade_in_s: float = 0.08,
    fade_out_s: float = 0.14,
) -> Dict[str, Any]:
    """Apply full mastering chain cleanly without touching original source file."""
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", src_path],
        text=True,
    ).strip())

    chain: List[str] = []
    if denoise:
        chain.append("afftdn=nr=10:nf=-28")
    chain.append(EQ_PROFILES.get(eq_profile, EQ_PROFILES["broadcast_clear"]))
    if deess:
        chain.append("deesser=i=0.35:m=0.5:f=0.5:s=o")
    chain.append("acompressor=threshold=-20dB:ratio=3.0:attack=15:release=180:makeup=2")
    fo_start = max(0.0, dur - fade_out_s)
    chain.append(f"afade=t=in:st=0:d={fade_in_s},afade=t=out:st={fo_start:.3f}:d={fade_out_s}")
    chain.append(f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=11")
    chain.append(f"alimiter=limit={10**(true_peak/20.0):.4f}:attack=5:release=50")

    ext = os.path.splitext(dst_path)[1].lower()
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src_path, "-af", ",".join(chain), "-ar", str(sample_rate), "-ac", "2"]
    if ext == ".wav":
        cmd.extend(["-c:a", "pcm_s16le", dst_path])
    else:
        cmd.extend(["-b:a", "192k", dst_path])
    subprocess.run(cmd, check=True)
    stats = measure_loudness(dst_path)
    return {
        "source_preserved": os.path.abspath(src_path),
        "output": os.path.abspath(dst_path),
        "sample_rate": sample_rate,
        "eq_profile": eq_profile,
        "target_lufs": target_lufs,
        "true_peak_ceiling_dbtp": true_peak,
        "measured": stats,
    }


def concat_tracks_with_pauses(tracks: List[Dict[str, Any]], out_wav: str, sample_rate: int = 48000, lead_in_s: float = 0.25, tail_out_s: float = 0.45) -> Dict[str, Any]:
    """Assemble separate scene/dialogue WAV clips with natural silence gaps."""
    import wave
    import numpy as np

    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    pieces = [np.zeros((int(lead_in_s * sample_rate), 2), dtype=np.int16)]
    cursor_samples = len(pieces[0])
    schedule: List[Dict[str, Any]] = []

    for tr in tracks:
        p = tr["audio_path"]
        with wave.open(p, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            ch = wf.getnchannels()
            arr = np.frombuffer(raw, dtype=np.int16)
            if ch == 1:
                arr = np.column_stack((arr, arr))
            else:
                arr = arr.reshape(-1, ch)[:, :2]
        start_s = cursor_samples / sample_rate
        pieces.append(arr)
        cursor_samples += len(arr)
        end_s = cursor_samples / sample_rate
        schedule.append({**tr, "start_s": round(start_s, 3), "end_s": round(end_s, 3), "duration_s": round(end_s - start_s, 3)})
        pause_s = max(0.0, float(tr.get("pause_after_ms", 380)) / 1000.0)
        if pause_s > 0:
            gap = np.zeros((int(pause_s * sample_rate), 2), dtype=np.int16)
            pieces.append(gap)
            cursor_samples += len(gap)

    pieces.append(np.zeros((int(tail_out_s * sample_rate), 2), dtype=np.int16))
    full = np.vstack(pieces)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(full.tobytes())

    return {"output": os.path.abspath(out_wav), "total_duration_s": round(len(full) / sample_rate, 3), "schedule": schedule}


def mix_voice_with_bgm_ducking(
    voice_wav: str,
    bgm_wav: str,
    out_wav: str,
    bgm_gain: float = 0.30,
    target_lufs: float = -14.0,
    true_peak: float = -1.0,
    sample_rate: int = 48000,
) -> str:
    """Mix mastered voice with sidechain-ducked background music at -14 LUFS / -1.0 dBTP."""
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    fc = (
        f"[1:a]volume={bgm_gain:.3f}[bg];"
        f"[bg][0:a]sidechaincompress=threshold=0.025:ratio=6.5:attack=25:release=380[ducked];"
        f"[ducked][0:a]amix=inputs=2:duration=longest:normalize=0,"
        f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=11,"
        f"alimiter=limit={10**(true_peak/20.0):.4f}[out]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", voice_wav, "-i", bgm_wav,
            "-filter_complex", fc, "-map", "[out]",
            "-ar", str(sample_rate), "-ac", "2", "-c:a", "pcm_s16le", out_wav,
        ],
        check=True,
    )
    return os.path.abspath(out_wav)
