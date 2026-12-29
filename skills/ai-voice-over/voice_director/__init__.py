"""Intelligent AI Voice Director analyzing story context, tension, emotion, and pacing."""

from __future__ import annotations

from typing import Any, Dict, List

from ..language_detection import detect_script_and_language
from ..presets import get_preset

SCENE_RULES: List[Dict[str, Any]] = [
    {"name": "suspense", "keywords": ("shadow", "secret", "midnight", "mystery", "hidden", "dark", "quiet", "thriller", "மர்மம்", "நிழல்", "இரவு", "ரகசியம்", "திகில்"), "rate": "-14%", "pitch": "-6Hz", "volume": "+0%", "pause_ms": 620, "bgm_db": -16, "tension": 0.85, "preset": "dark-psychological-thriller"},
    {"name": "horror", "keywords": ("ghost", "haunted", "whisper", "scream", "blood", "knock", "பயம்", "பேய்", "இருள்"), "rate": "-18%", "pitch": "-9Hz", "volume": "-4%", "pause_ms": 760, "bgm_db": -18, "tension": 0.95, "preset": "horror-whisper"},
    {"name": "investigation", "keywords": ("clue", "case", "evidence", "detective", "file", "police", "murder", "தடயம்", "வழக்கு", "விசாரணை"), "rate": "-8%", "pitch": "-4Hz", "volume": "+2%", "pause_ms": 500, "bgm_db": -15, "tension": 0.78, "preset": "crime-investigation-doc"},
    {"name": "emotional", "keywords": ("love", "mother", "memory", "tears", "smile", "heart", "miss", "அம்மா", "அன்பு", "நினைவு", "கண்ணீர்"), "rate": "-10%", "pitch": "-2Hz", "volume": "-2%", "pause_ms": 580, "bgm_db": -17, "tension": 0.55, "preset": "emotional-storytelling"},
    {"name": "action", "keywords": ("run", "boom", "fast", "escape", "crash", "explode", "chase", "ஓடு", "வேகம்", "சண்டை"), "rate": "+12%", "pitch": "+2Hz", "volume": "+6%", "pause_ms": 200, "bgm_db": -11, "tension": 0.92, "preset": "deep-cinematic-trailer"},
    {"name": "climax", "keywords": ("finally", "revealed", "truth", "forever", "never", "destiny", "உண்மை", "வெளிச்சம்", "திருப்பம்", "இறுதியில்"), "rate": "-10%", "pitch": "-5Hz", "volume": "+6%", "pause_ms": 650, "bgm_db": -12, "tension": 0.96, "preset": "emotional-climax-narration"},
    {"name": "comedy", "keywords": ("funny", "coffee", "monday", "inbox", "laugh", "joke", "காமெடி", "சிரிப்பு"), "rate": "+10%", "pitch": "+3Hz", "volume": "+3%", "pause_ms": 210, "bgm_db": -13, "tension": 0.35, "preset": "comedy-conversation"},
]


def direct_scene(text: str, scene_index: int = 1, total_scenes: int = 1, preferred_mood: str | None = None, gender: str | None = None) -> Dict[str, Any]:
    low = (text or "").lower()
    lang_info = detect_script_and_language(text)
    chosen = None
    if preferred_mood:
        chosen = next((r for r in SCENE_RULES if r["name"] == preferred_mood.lower()), None)
    if not chosen:
        for rule in SCENE_RULES:
            if any(k in low for k in rule["keywords"]):
                chosen = rule
                break
    # Climax bias for final beat
    if not chosen and scene_index == total_scenes and total_scenes >= 3:
        chosen = next(r for r in SCENE_RULES if r["name"] == "climax")

    if chosen:
        preset = get_preset(chosen["preset"])
        rate, pitch, volume, pause_ms, tension, mood = chosen["rate"], chosen["pitch"], chosen["volume"], chosen["pause_ms"], chosen["tension"], chosen["name"]
    else:
        preset = get_preset("natural-tamil-storytelling" if lang_info["language"] in ("ta", "tanglish") else "youtube-explainer")
        rate, pitch, volume, pause_ms, tension, mood = preset["rate"], preset["pitch"], preset["volume"], preset["pause_ms"], 0.50, "narrative"

    parler_desc = (
        f"Speaks clearly in a {mood} cinematic tone with natural breathing pauses, "
        f"{'deep authoritative' if gender == 'male' else 'warm expressive'} voice, clean studio recording, no background noise."
    )

    return {
        "scene_index": scene_index,
        "language": lang_info["language"],
        "mood": mood,
        "tension": tension,
        "preset_id": preset["id"],
        "rate": rate,
        "pitch": pitch,
        "volume": volume,
        "pause_after_ms": pause_ms,
        "eq_profile": preset["eq"],
        "emotion_mode": "simulated_prosody (Edge TTS) / native_description (Indic Parler-TTS)",
        "parler_description": parler_desc,
    }


def direct_script(lines: List[str], preferred_mood: str | None = None, gender: str | None = None) -> List[Dict[str, Any]]:
    total = len(lines)
    return [direct_scene(ln, i + 1, total, preferred_mood=preferred_mood, gender=gender) for i, ln in enumerate(lines)]
