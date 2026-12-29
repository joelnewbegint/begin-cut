"""Scriptwriter, scene splitter, storyboard, and character consistency planner."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from core.intent_detector import DetectedIntent
from styles.registry import get_style


def split_script_into_beats(prompt_or_script: str, target_duration: float = 15.0, min_scenes: int = 3, max_scenes: int = 8) -> List[str]:
    text = (prompt_or_script or "").strip()
    if not text:
        return ["Opening establishing shot", "The central turning point", "Final reveal"]

    # Prefer explicit line breaks / sentences
    parts = [p.strip() for p in re.split(r"[\n.!?।]+", text) if p.strip()]
    if len(parts) < min_scenes:
        # Derive dramatic story beats from the topic when prompt is short
        topic = text[:80].strip()
        if any(ord(ch) >= 0x0B80 and ord(ch) <= 0x0BFF for ch in topic):
            parts = [
                f"{topic}",
                "இருளில் மறைந்திருக்கும் ரகசியம்",
                "அடுத்த நொடி நிகழ்ந்த திருப்பம்",
            ]
        else:
            parts = [
                f"Opening: {topic}",
                "Every clue points to the hidden truth",
                "The final moment changes everything",
            ]

    n = max(min_scenes, min(max_scenes, len(parts), max(3, int(round(target_duration / 4.5)))))
    if len(parts) > n:
        # Merge extra sentences smoothly
        merged: List[str] = []
        chunk = len(parts) / n
        for i in range(n):
            lo = int(round(i * chunk))
            hi = int(round((i + 1) * chunk))
            merged.append(" ".join(parts[lo:hi]).strip())
        parts = [m for m in merged if m]
    return parts


def _trim_word_safe(text: str, max_chars: int = 56) -> str:
    txt = (text or "").strip()
    if len(txt) <= max_chars:
        return txt
    words = txt.split()
    out = []
    cur = 0
    for w in words:
        if cur + len(w) + (1 if out else 0) > max_chars and out:
            break
        out.append(w)
        cur += len(w) + (1 if len(out) > 1 else 0)
    return " ".join(out)


def build_production_package(
    intent: DetectedIntent,
    script_text: Optional[str] = None,
    camera_moves: Optional[List[str]] = None,
    transitions: Optional[List[str]] = None,
) -> Dict[str, Any]:
    style = get_style(intent.style_id)
    source_txt = (script_text or intent.raw_prompt).strip()
    beats = split_script_into_beats(source_txt, target_duration=intent.duration_seconds)
    dur_per_scene = round(intent.duration_seconds / max(1, len(beats)), 3)

    cams = camera_moves or [style.get("camera", "dolly_in"), "pan", "push_in", "pull_out"]
    trs = transitions or [style.get("transition", "cross_dissolve"), "fade", "paper_tear"]

    # Consistent character reference guide across all scenes
    character_guide = {
        "lead": {
            "id": "char-lead-01",
            "name": "Protagonist" if intent.language != "ta" else "முக்கிய கதாபாத்திரம்",
            "silhouette": "trench_coat_noir" if intent.genre in ("thriller", "crime_investigation", "horror") else "classic_rig",
            "primary_color": style["palette"][2],
            "outline_color": style["palette"][1],
            "accessories": ["lantern_or_phone"] if intent.genre in ("thriller", "horror") else ["notebook"],
        }
    }

    scenes: List[Dict[str, Any]] = []
    cursor = 0.0
    for idx, line in enumerate(beats):
        dur = dur_per_scene if idx < len(beats) - 1 else round(max(1.5, intent.duration_seconds - cursor), 3)
        cam = cams[idx % len(cams)]
        tr = trs[idx % len(trs)]
        scenes.append({
            "index": idx + 1,
            "scene_id": f"scene-{idx + 1:02d}",
            "title": _trim_word_safe(line, 44),
            "narration": line,
            "start": round(cursor, 3),
            "duration": dur,
            "style_id": style["id"],
            "motif": style.get("motif", "collage"),
            "camera": cam,
            "transition_in": tr if idx > 0 else "fade",
            "palette": style["palette"],
            "lighting": style.get("lighting", "soft_studio"),
            "sfx": "boom" if idx == 0 else ("paper_tear" if "paper" in tr else ("heartbeat" if intent.genre in ("thriller", "horror") else "whoosh")),
            "character_ref": "char-lead-01",
        })
        cursor += dur

    return {
        "title": source_txt[:60] if source_txt else style["name"],
        "language": intent.language,
        "style": style,
        "duration_seconds": round(cursor, 3),
        "character_guide": character_guide,
        "scenes": scenes,
        "shot_list": [
            {
                "shot": s["index"],
                "scene_id": s["scene_id"],
                "shot_type": "establishing" if i == 0 else ("climax" if i == len(scenes) - 1 else "medium"),
                "camera": s["camera"],
                "duration_s": s["duration"],
                "transition": s["transition_in"],
            }
            for i, s in enumerate(scenes)
        ],
    }
