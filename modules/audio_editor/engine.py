"""Audio editing & restoration pipeline via local FFmpeg filters."""

from __future__ import annotations

import os
import re
import subprocess
from typing import Any, Dict, List, Tuple


def denoise_audio(src: str, dst: str, strength_db: float = 12.0) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
            "-af", f"highpass=f=80,afftdn=nr={strength_db}:nf=-25",
            dst,
        ],
        check=True,
    )
    return os.path.abspath(dst)


def enhance_voice(src: str, dst: str) -> str:
    """Apply vocal presence EQ, gentle compression, and EBU R128 loudnorm."""
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    af = (
        "highpass=f=85,afftdn=nr=10:nf=-28,"
        "equalizer=f=220:width_type=o:width=1.2:g=2.0,"
        "equalizer=f=3200:width_type=o:width=1.4:g=3.2,"
        "acompressor=threshold=-20dB:ratio=3:attack=15:release=180,"
        "loudnorm=I=-14:TP=-1.5:LRA=11"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", af, dst],
        check=True,
    )
    return os.path.abspath(dst)


def normalize_loudness(src: str, dst: str, target_lufs: float = -14.0) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
            "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
            "-c:v", "copy", dst,
        ],
        check=True,
    )
    return os.path.abspath(dst)


def detect_silence(src: str, noise_db: str = "-35dB", min_duration: float = 0.45) -> List[Tuple[float, float]]:
    res = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", src,
            "-af", f"silencedetect=noise={noise_db}:d={min_duration}",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    ranges: List[Tuple[float, float]] = []
    cur_start = None
    for line in res.stderr.splitlines():
        m_s = re.search(r"silence_start:\s*([\d.]+)", line)
        m_e = re.search(r"silence_end:\s*([\d.]+)", line)
        if m_s:
            cur_start = float(m_s.group(1))
        elif m_e and cur_start is not None:
            ranges.append((cur_start, float(m_e.group(1))))
            cur_start = None
    return ranges


def remove_silence(src: str, dst: str, threshold_db: str = "-35dB", min_duration: float = 0.45) -> str:
    """Remove silent gaps from audio or video cleanly."""
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    ext = os.path.splitext(src)[1].lower()
    is_audio_only = ext in (".wav", ".mp3", ".m4a", ".ogg", ".flac")
    af = f"silenceremove=start_periods=1:start_threshold={threshold_db}:stop_periods=-1:stop_duration={min_duration}:stop_threshold={threshold_db}"
    if is_audio_only:
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", af, dst]
    else:
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", af, "-c:v", "copy", dst]
    subprocess.run(cmd, check=True)
    return os.path.abspath(dst)


def apply_fades(src: str, dst: str, fade_in: float = 0.4, fade_out: float = 0.6, duration: float = 10.0) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    fo_start = max(0.0, duration - fade_out)
    af = f"afade=t=in:st=0:d={fade_in},afade=t=out:st={fo_start:.3f}:d={fade_out}"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af", af, dst],
        check=True,
    )
    return os.path.abspath(dst)


def duck_music_under_voice(voice_path: str, music_path: str, dst: str) -> str:
    """Sidechain-compress music whenever voice audio is active."""
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    fc = "[1:a][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=350[bg];[bg][0:a]amix=inputs=2:duration=longest:dropout_transition=2[out]"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", voice_path, "-i", music_path,
            "-filter_complex", fc, "-map", "[out]", dst,
        ],
        check=True,
    )
    return os.path.abspath(dst)


def estimate_beats(audio_path: str) -> Dict[str, Any]:
    """Simple energy-onset BPM estimator using NumPy/FFmpeg PCM decode."""
    import numpy as np, tempfile, wave

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp = tf.name
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", audio_path, "-ar", "16000", "-ac", "1", tmp],
            check=True,
        )
        with wave.open(tmp, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            sr = wf.getframerate()
        sig = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        hop = 320  # 20ms
        energies = np.array([np.mean(sig[i : i + hop] ** 2) for i in range(0, max(1, len(sig) - hop), hop)])
        diff = np.maximum(0.0, np.diff(energies, prepend=0.0))
        thresh = float(np.mean(diff) + 1.8 * np.std(diff))
        onsets = []
        last_t = -1.0
        for idx, val in enumerate(diff):
            t = idx * (hop / sr)
            if val > thresh and t - last_t > 0.25:
                onsets.append(round(t, 3))
                last_t = t
        bpm = 0.0
        if len(onsets) >= 3:
            intervals = np.diff(onsets)
            med = float(np.median(intervals))
            if med > 0.2:
                bpm = round(60.0 / med, 1)
        return {"bpm": bpm, "onset_count": len(onsets), "beats": onsets[:120]}
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
