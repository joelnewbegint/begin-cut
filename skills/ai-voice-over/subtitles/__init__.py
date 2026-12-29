"""Subtitle builder reusing BEGIN CUT's subtitle engine with authentic-timestamp honesty.

NEVER fabricates word-level timestamps when the voice engine didn't provide them.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.subtitles.engine import export_caption_bundle


def build_cues_from_schedule(schedule: List[Dict[str, Any]], lang: str = "en") -> List[Dict[str, Any]]:
    """Convert narration schedule (with optional real WordBoundary lists) into subtitle cues."""
    cues: List[Dict[str, Any]] = []
    for idx, item in enumerate(schedule, 1):
        st = float(item["start_s"])
        en = float(item["end_s"])
        raw_words = item.get("words") or []
        authentic = bool(item.get("timestamps_authentic")) and bool(raw_words)
        shifted_words = [
            {"text": w["text"], "start": round(st + float(w["start"]), 3), "end": round(st + float(w["end"]), 3)}
            for w in raw_words
        ] if authentic else []
        cue: Dict[str, Any] = {
            "index": idx,
            "start": round(st, 3),
            "end": round(en, 3),
            "text": item["text"],
            "lang": item.get("language", lang),
            "words": shifted_words,
            "timestamps_authentic": authentic,
        }
        if item.get("translation"):
            cue["translation"] = item["translation"]
        cues.append(cue)
    return cues


def export_voice_subtitles(schedule: List[Dict[str, Any]], out_dir: str, stem: str = "subtitles", lang: str = "en", width: int = 1280, height: int = 720) -> Dict[str, Any]:
    cues = build_cues_from_schedule(schedule, lang=lang)
    paths = export_caption_bundle(cues, out_dir, stem=stem, lang=lang, width=width, height=height)
    return {
        "cues": cues,
        "paths": paths,
        "all_word_timestamps_authentic": all(c.get("timestamps_authentic", False) for c in cues) if cues else False,
    }
