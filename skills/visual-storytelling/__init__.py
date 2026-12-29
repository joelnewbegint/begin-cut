"""AI Lyric-to-Visual Storytelling engine mapping Tamil & English lyrics to scenes."""

from __future__ import annotations

from typing import Any, Dict, List

CONCEPT_RULES: List[Dict[str, Any]] = [
    {"concept": "rain", "keywords": ("rain", "wet", "storm", "drops", "மழை", "நனை", "துளி"), "motif": "railway_mystery", "fx": ["rain"], "color_preset": "rainy_night", "camera": "slow_push_in", "transition": "rain_glass_transition"},
    {"concept": "love", "keywords": ("love", "heart", "darling", "kiss", "காதல்", "அன்பு", "இதயம்", "மனம்"), "motif": "dream", "fx": ["golden_particles", "bokeh"], "color_preset": "golden_romantic", "camera": "dolly_in", "transition": "cross_dissolve"},
    {"concept": "memories", "keywords": ("memory", "remember", "past", "photo", "நினைவு", "கடந்த", "படம்", "கடிதம்"), "motif": "collage", "fx": ["dust", "film_scratches"], "color_preset": "vintage_tamil_cinema", "camera": "parallax_movement", "transition": "photo_flip"},
    {"concept": "separation", "keywords": ("apart", "gone", "leave", "alone", "பிரிவு", "தனியே", "விட்டு", "கண்ணீர்"), "motif": "silhouette", "fx": ["fog"], "color_preset": "heartbreak_desaturation", "camera": "dolly_out", "transition": "fade"},
    {"concept": "moonlight", "keywords": ("moon", "night", "star", "sky", "நிலா", "நிலவு", "இரவு", "வானம்", "நட்சத்திரம்"), "motif": "dream", "fx": ["animated_stars", "bokeh"], "color_preset": "moonlight_romance", "camera": "slow_cinematic_drift", "transition": "dream_transition"},
    {"concept": "happiness", "keywords": ("smile", "joy", "laugh", "sun", "சிரிப்பு", "மகிழ்ச்சி", "சந்தோஷம்"), "motif": "watercolor", "fx": ["light_rays", "golden_particles"], "color_preset": "warm_sunset", "camera": "pan", "transition": "light_leak"},
    {"concept": "flowers", "keywords": ("flower", "rose", "petal", "garden", "பூ", "மலர்", "ரோஜா"), "motif": "watercolor", "fx": ["flower_petals"], "color_preset": "soft_pastel", "camera": "dolly_in", "transition": "watercolor_dissolve"},
    {"concept": "waiting", "keywords": ("wait", "window", "clock", "time", "காத்திரு", "ஜன்னல்", "நேரம்", "காலம்"), "motif": "railway_mystery", "fx": ["mist", "bokeh"], "color_preset": "moody_blue", "camera": "slow_push_in", "transition": "lens_blur"},
    {"concept": "hope", "keywords": ("hope", "dawn", "light", "rise", "நம்பிக்கை", "விடியல்", "ஒளி", "புதிய"), "motif": "title_sequence", "fx": ["light_rays", "golden_particles"], "color_preset": "golden_hour", "camera": "crane_shot", "transition": "golden_light_sweep"},
    {"concept": "childhood", "keywords": ("child", "kid", "home", "school", "குழந்தை", "வீடு", "சிறு"), "motif": "sketch", "fx": ["dust"], "color_preset": "warm_film_photography", "camera": "pan", "transition": "paper_tear"},
    {"concept": "friendship", "keywords": ("friend", "together", "walk", "நண்பன்", "நட்பு", "இணைந்து"), "motif": "stickman", "fx": ["light_rays"], "color_preset": "rich_natural_colours", "camera": "tracking_shot", "transition": "cross_dissolve"},
    {"concept": "distance", "keywords": ("far", "road", "train", "miles", "தூரம்", "பயணம்", "ரயில்", "சாலை"), "motif": "map", "fx": ["mist"], "color_preset": "moody_blue", "camera": "horizontal_tracking", "transition": "zoom_in"},
    {"concept": "heartbreak", "keywords": ("pain", "broken", "cry", "tear", "வலி", "உடை", "அழுகை"), "motif": "horror", "fx": ["rain", "fog"], "color_preset": "black_and_white_emotional", "camera": "dolly_out", "transition": "ink_spread"},
    {"concept": "reunion", "keywords": ("again", "return", "meet", "மீண்டும்", "சந்தி", "வருகை"), "motif": "tamil_art", "fx": ["golden_particles", "bokeh"], "color_preset": "golden_romantic", "camera": "orbit", "transition": "golden_light_sweep"},
    {"concept": "family", "keywords": ("mother", "father", "family", "amma", "அம்மா", "அப்பா", "குடும்பம்"), "motif": "watercolor", "fx": ["golden_particles"], "color_preset": "traditional_south_indian_wedding", "camera": "dolly_in", "transition": "cross_dissolve"},
]


def interpret_lyric_line(line: str, scene_index: int = 1) -> Dict[str, Any]:
    low = (line or "").lower()
    matched = None
    for rule in CONCEPT_RULES:
        if any(k in low for k in rule["keywords"]):
            matched = rule
            break
    if not matched:
        matched = {"concept": "poetic", "motif": "dream", "fx": ["golden_particles"], "color_preset": "dark_poetic", "camera": "dolly_in", "transition": "cross_dissolve"}

    visual_desc = f"Scene {scene_index}: Atmospheric {matched['concept']} visual composition using {matched['motif']} motif, smooth {matched['camera']}, selective {', '.join(matched['fx'])} overlay."
    return {
        "scene_index": scene_index,
        "lyric": line,
        "concept": matched["concept"],
        "visual_direction": visual_desc,
        "motif": matched["motif"],
        "effects": list(matched["fx"]),
        "color_preset": matched["color_preset"],
        "camera": matched["camera"],
        "transition": matched["transition"],
    }


def build_lyric_storyboard(lines: List[str]) -> List[Dict[str, Any]]:
    return [interpret_lyric_line(ln, i + 1) for i, ln in enumerate(lines) if ln.strip()]
