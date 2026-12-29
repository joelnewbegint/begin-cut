"""Subtitle generation (SRT / ASS / VTT), alignment, and optional neural TTS."""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
from typing import Any, Dict, List, Optional

from modules.typography.engine import resolve_font_path

DEFAULT_TTS_VOICES: Dict[str, str] = {
    "ta": "ta-IN-ValluvarNeural",
    "ta-female": "ta-IN-PallaviNeural",
    "en": "en-US-ChristopherNeural",
    "en-in": "en-IN-PrabhatNeural",
    "tanglish": "en-IN-PrabhatNeural",
    "hi": "hi-IN-MadhurNeural",
    "te": "te-IN-MohanNeural",
    "ml": "ml-IN-MidhunNeural",
    "kn": "kn-IN-GaganNeural",
}


def format_srt_ts(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000)))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_vtt_ts(seconds: float) -> str:
    return format_srt_ts(seconds).replace(",", ".")


def format_ass_ts(seconds: float) -> str:
    cs = max(0, int(round(seconds * 100)))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_srt(cues: List[Dict[str, Any]], out_path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    lines: List[str] = []
    for idx, c in enumerate(cues, 1):
        txt = c["text"]
        if c.get("translation"):
            txt = f"{txt}\n{c['translation']}"
        lines.extend([
            str(idx),
            f"{format_srt_ts(float(c['start']))} --> {format_srt_ts(float(c['end']))}",
            txt,
            "",
        ])
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    return os.path.abspath(out_path)


def write_vtt(cues: List[Dict[str, Any]], out_path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    lines = ["WEBVTT", ""]
    for idx, c in enumerate(cues, 1):
        lines.extend([
            str(idx),
            f"{format_vtt_ts(float(c['start']))} --> {format_vtt_ts(float(c['end']))}",
            c["text"],
            "",
        ])
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    return os.path.abspath(out_path)


def write_ass(
    cues: List[Dict[str, Any]],
    out_path: str,
    width: int = 1920,
    height: int = 1080,
    lang: str = "en",
    karaoke: bool = False,
) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    font_name = "Noto Sans Tamil" if lang == "ta" else "Noto Sans"
    font_size = max(28, int(min(width, height) * 0.045))
    header = "\n".join([
        "[Script Info]",
        "Title: BEGIN CUT Subtitles",
        "ScriptType: v4.00+",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,{font_name},{font_size},&H00E8F4F8,&H0042C8F5,&H000A0A0E,&HAA0A0A0E,-1,0,0,0,100,100,0,0,1,3,2,2,60,60,72,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ])
    lines = [header]
    for c in cues:
        st = format_ass_ts(float(c["start"]))
        en = format_ass_ts(float(c["end"]))
        if karaoke and c.get("words"):
            parts = []
            for w in c["words"]:
                dur_cs = max(8, int(round((float(w["end"]) - float(w["start"])) * 100)))
                parts.append(f"{{\\k{dur_cs}}}{w['text']}")
            txt = " ".join(parts)
        else:
            txt = c["text"].replace("\n", "\\N")
        if c.get("translation"):
            txt += f"\\N{{\\fs{int(font_size * 0.72)}\\c&H00C8D7DC&}}{c['translation']}"
        lines.append(f"Dialogue: 0,{st},{en},Default,,0,0,0,,{txt}")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return os.path.abspath(out_path)


def align_script_to_duration(script_lines: List[str], total_duration: float, lang: str = "en", translations: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """Distribute script lines and approximate word timings across a duration."""
    clean = [ln.strip() for ln in script_lines if ln.strip()]
    if not clean:
        return []
    weights = [max(1, len(ln.split())) for ln in clean]
    total_w = float(sum(weights))
    usable = max(0.5, total_duration - 0.6)
    cursor = 0.3
    cues: List[Dict[str, Any]] = []
    for idx, (ln, wt) in enumerate(zip(clean, weights), 1):
        dur = max(0.8, usable * (wt / total_w))
        end = min(total_duration - 0.05, cursor + dur)
        words_raw = ln.split()
        w_dur = (end - cursor) / max(1, len(words_raw))
        words = [
            {
                "text": wr,
                "start": round(cursor + wi * w_dur, 3),
                "end": round(cursor + (wi + 1) * w_dur, 3),
            }
            for wi, wr in enumerate(words_raw)
        ]
        cue: Dict[str, Any] = {
            "index": idx,
            "start": round(cursor, 3),
            "end": round(end, 3),
            "text": ln,
            "lang": lang,
            "words": words,
        }
        if translations and idx - 1 < len(translations):
            cue["translation"] = translations[idx - 1]
        cues.append(cue)
        cursor = end + 0.06
    return cues


def burn_subtitles_ffmpeg(video_in: str, ass_or_srt: str, video_out: str) -> str:
    """Burn subtitles onto video using FFmpeg libass filter."""
    os.makedirs(os.path.dirname(os.path.abspath(video_out)), exist_ok=True)
    safe_sub = os.path.abspath(ass_or_srt).replace("\\", "/").replace(":", "\\:")
    ext = os.path.splitext(ass_or_srt)[1].lower()
    vf = f"ass='{safe_sub}'" if ext == ".ass" else f"subtitles='{safe_sub}'"
    subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", video_in, "-vf", vf,
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "copy", "-movflags", "+faststart", video_out,
        ],
        check=True,
    )
    return os.path.abspath(video_out)


async def _edge_tts_async(text: str, voice: str, out_mp3: str, rate: str = "+0%") -> List[Dict[str, Any]]:
    import edge_tts

    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    words: List[Dict[str, Any]] = []
    with open(out_mp3, "wb") as fh:
        async for chunk in comm.stream():
            if chunk.get("type") == "audio":
                fh.write(chunk["data"])
            elif chunk.get("type") == "WordBoundary":
                st = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                words.append({"text": chunk["text"], "start": round(st, 3), "end": round(st + dur, 3)})
    return words


def synthesize_narration(
    text: str,
    out_wav: str,
    lang: str = "en",
    voice: Optional[str] = None,
    rate: str = "+0%",
    allow_online: bool = False,
) -> Dict[str, Any]:
    """Synthesize narration optionally via edge-tts; offline fallback preserves timing."""
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    if allow_online:
        try:
            chosen = voice or DEFAULT_TTS_VOICES.get(lang, DEFAULT_TTS_VOICES["en"])
            tmp_mp3 = out_wav + ".tmp.mp3"
            words = asyncio.run(_edge_tts_async(text, chosen, tmp_mp3, rate=rate))
            subprocess.run(
                ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", tmp_mp3, "-ar", "48000", "-ac", "2", out_wav],
                check=True,
            )
            os.unlink(tmp_mp3)
            return {"engine": "edge_tts", "voice": chosen, "audio_path": os.path.abspath(out_wav), "words": words, "online": True}
        except Exception as exc:
            note = f"edge_tts unavailable ({exc}); falling back to offline timed cues."
    else:
        note = "Offline mode: generated timed script alignment without uploading text."

    est_dur = max(3.0, len(text.split()) / 2.2)
    cues = align_script_to_duration([ln for ln in text.splitlines() if ln.strip()] or [text], est_dur, lang=lang)
    return {
        "engine": "offline_script_pacing",
        "voice": None,
        "audio_path": None,
        "duration": round(est_dur, 3),
        "cues": cues,
        "online": False,
        "note": note,
        "font_path": resolve_font_path(lang),
    }


def export_caption_bundle(cues: List[Dict[str, Any]], out_dir: str, stem: str = "subtitles", lang: str = "en", width: int = 1920, height: int = 1080) -> Dict[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    srt_p = write_srt(cues, os.path.join(out_dir, f"{stem}.srt"))
    ass_p = write_ass(cues, os.path.join(out_dir, f"{stem}.ass"), width=width, height=height, lang=lang, karaoke=True)
    vtt_p = write_vtt(cues, os.path.join(out_dir, f"{stem}.vtt"))
    json_p = os.path.join(out_dir, f"{stem}.json")
    with open(json_p, "w", encoding="utf-8") as fh:
        json.dump({"lang": lang, "cues": cues}, fh, indent=2, ensure_ascii=False)
    return {"srt": srt_p, "ass": ass_p, "vtt": vtt_p, "json": os.path.abspath(json_p)}
