"""15 lyric audio editing presets via FFmpeg (non-destructive + timestamp retimer)."""

from __future__ import annotations

import os
import subprocess
from typing import Any, Dict, List

AUDIO_EDIT_PRESETS: Dict[str, Dict[str, Any]] = {
    "slowed_reverb": {"speed": 0.84, "pitch_ratio": 0.90, "af": "asetrate=48000*0.90,aresample=48000,atempo=0.933,aecho=0.8:0.88:90|180:0.35|0.22,lowpass=f=9500"},
    "soft_romantic_reverb": {"speed": 1.0, "af": "aecho=0.8:0.85:60|120:0.28|0.18,equalizer=f=220:w=1.2:g=2.0"},
    "dreamy_ambience": {"speed": 0.95, "af": "atempo=0.95,aecho=0.85:0.9:110|240:0.40|0.24,extrastereo=m=1.45"},
    "cinematic_spatial": {"speed": 1.0, "af": "extrastereo=m=1.6,aecho=0.8:0.85:45|105:0.22|0.14,loudnorm=I=-14:TP=-1.0:LRA=11"},
    "bass_enhancement": {"speed": 1.0, "af": "bass=g=6:f=95:w=0.6,acompressor=threshold=-16dB:ratio=3"},
    "vocal_clarity": {"speed": 1.0, "af": "highpass=f=95,equalizer=f=3200:w=1.3:g=3.5,acompressor=threshold=-18dB:ratio=2.8,loudnorm=I=-14:TP=-1.0:LRA=11"},
    "instrumental_version": {"speed": 1.0, "af": "pan=stereo|c0=c0-c1|c1=c1-c0"},
    "vocal_only_version": {"speed": 1.0, "af": "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=180,lowpass=f=4200,pan=stereo|c0=c0|c1=c0"},
    "vintage_radio": {"speed": 1.0, "af": "highpass=f=380,lowpass=f=3200,acrusher=bits=10:mix=0.2"},
    "warm_analogue": {"speed": 1.0, "af": "equalizer=f=180:w=1.1:g=2.5,lowpass=f=11000,acompressor=threshold=-18dB:ratio=2.4"},
    "lofi_processing": {"speed": 0.92, "af": "atempo=0.92,highpass=f=120,lowpass=f=4800,aecho=0.8:0.78:85:0.25"},
    "stereo_widening": {"speed": 1.0, "af": "extrastereo=m=1.85"},
    "fade_in": {"speed": 1.0, "af": "afade=t=in:st=0:d=1.8"},
    "fade_out": {"speed": 1.0, "af": "afade=t=out:st=8:d=2.0"},
    "seamless_loop": {"speed": 1.0, "af": "acrossfade=d=0.6"},
}


def list_audio_presets() -> List[str]:
    return list(AUDIO_EDIT_PRESETS.keys())


def apply_audio_preset(src: str, dst: str, preset_name: str, fade_out_at: float | None = None, sample_rate: int = 48000) -> Dict[str, Any]:
    if not os.path.exists(src):
        raise FileNotFoundError(f"Audio source not found: {src}")
    if preset_name not in AUDIO_EDIT_PRESETS:
        raise ValueError(f"Unknown audio preset '{preset_name}'. Valid: {list_audio_presets()}")
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    p = AUDIO_EDIT_PRESETS[preset_name]
    af = p["af"]
    if preset_name == "fade_out" and fade_out_at is not None:
        af = f"afade=t=out:st={max(0.0, fade_out_at):.3f}:d=2.0"

    if preset_name == "seamless_loop":
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", src, "-i", src, "-filter_complex", "[0:a][1:a]acrossfade=d=0.6:c1=tri:c2=tri",
            "-ar", str(sample_rate), "-ac", "2", dst,
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", src, "-af", af, "-ar", str(sample_rate), "-ac", "2", dst,
        ]
    subprocess.run(cmd, check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", dst], text=True).strip())
    orig_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", src], text=True).strip())
    return {
        "preset": preset_name,
        "source_preserved": os.path.abspath(src),
        "output": os.path.abspath(dst),
        "orig_duration_s": round(orig_dur, 3),
        "new_duration_s": round(dur, 3),
        "timestamp_scale": round(dur / max(0.001, orig_dur), 4),
    }


def recalculate_timestamps(cues: List[Dict[str, Any]], timestamp_scale: float) -> List[Dict[str, Any]]:
    """Recalculate lyric/subtitle timestamps whenever audio speed or duration changes."""
    out = []
    for c in cues:
        nc = dict(c)
        nc["start_s"] = round(float(c.get("start_s", c.get("start", 0.0))) * timestamp_scale, 3)
        nc["end_s"] = round(float(c.get("end_s", c.get("end", 0.0))) * timestamp_scale, 3)
        if nc.get("words"):
            nc["words"] = [
                {**w, "start": round(float(w["start"]) * timestamp_scale, 3), "end": round(float(w["end"]) * timestamp_scale, 3)}
                for w in nc["words"]
            ]
        out.append(nc)
    return out
