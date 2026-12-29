"""Multilingual phoneme-to-viseme lip synchronization (Tamil, Tanglish, English, Hindi, etc.).

Clearly distinguishes heuristic grapheme->viseme mapping from Rhubarb/neural forced alignment,
and labels audio-RMS jaw animation honestly as `amplitude_fallback`.
"""

from __future__ import annotations

from typing import Any, Dict, List

from modules.typography.engine import split_graphemes

# Standard 9-viseme Preston Blair / Rhubarb-compatible shape set
VISEMES = ("REST", "AA", "EE", "OO", "MBP", "FV", "LTH", "SZ", "CH")

_TAMIL_VISEME = {
    "அ": "AA", "ஆ": "AA", "இ": "EE", "ஈ": "EE", "உ": "OO", "ஊ": "OO",
    "எ": "EE", "ஏ": "EE", "ஐ": "AA", "ஒ": "OO", "ஓ": "OO", "ஔ": "OO",
    "ப": "MBP", "ம": "MBP", "வ": "FV", "ல": "LTH", "ள": "LTH", "ழ": "LTH",
    "ச": "CH", "ஜ": "CH", "ஷ": "SZ", "ஸ": "SZ", "த": "LTH", "ந": "LTH", "ன": "LTH",
    "க": "AA", "ட": "LTH", "ண": "LTH", "ர": "LTH", "ற": "LTH", "ய": "EE",
}

_LATIN_VISEME = {
    "a": "AA", "e": "EE", "i": "EE", "o": "OO", "u": "OO",
    "m": "MBP", "b": "MBP", "p": "MBP", "f": "FV", "v": "FV",
    "l": "LTH", "t": "LTH", "d": "LTH", "n": "LTH", "s": "SZ", "z": "SZ", "c": "CH", "j": "CH",
}


def text_to_visemes(text: str, duration_s: float = 3.0, language: str = "ta") -> Dict[str, Any]:
    """Generate editable grapheme-safe viseme cues across duration_s."""
    clusters = [c for c in split_graphemes(text or "") if c.strip()]
    if not clusters:
        return {"method": "heuristic_grapheme_viseme", "language": language, "cues": [{"start_s": 0.0, "end_s": duration_s, "viseme": "REST"}]}
    step = duration_s / float(len(clusters))
    cues: List[Dict[str, Any]] = []
    for i, cl in enumerate(clusters):
        base_ch = cl[0]
        if base_ch in _TAMIL_VISEME:
            vis = _TAMIL_VISEME[base_ch]
        elif "\u0BBE" <= cl[-1] <= "\u0BC2":
            vis = "AA" if cl[-1] in ("\u0BBE",) else ("EE" if cl[-1] in ("\u0BBF", "\u0BC0") else "OO")
        elif base_ch.lower() in _LATIN_VISEME:
            vis = _LATIN_VISEME[base_ch.lower()]
        else:
            vis = "AA"
        cues.append({
            "char": cl,
            "start_s": round(i * step, 3),
            "end_s": round((i + 1) * step, 3),
            "viseme": vis,
        })
    return {
        "method": "heuristic_grapheme_viseme",
        "optional_upgrade": "rhubarb-lip-sync (MIT) or WhisperX forced alignment",
        "language": language,
        "duration_s": round(duration_s, 3),
        "cues": cues,
    }


def amplitude_jaw_fallback(rms_values: List[float], fps: int = 24) -> Dict[str, Any]:
    """Clearly labelled amplitude-based jaw fallback when no transcript exists."""
    mx = max(rms_values) if rms_values else 1.0
    mx = mx or 1.0
    frames = [{"frame": i, "t_s": round(i / fps, 3), "jaw_open": round(min(1.0, v / mx), 3)} for i, v in enumerate(rms_values)]
    return {"method": "amplitude_fallback", "note": "Derived purely from RMS energy — not phoneme lip sync.", "frames": frames}
