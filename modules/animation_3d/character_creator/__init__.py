"""Persistent 3D character profiles, turnaround specs, and consistency registry."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

CHARACTER_TEMPLATES: Dict[str, Dict[str, Any]] = {
    "meera": {
        "id": "meera", "name": "Meera", "archetype": "traditional_south_indian", "age": 23,
        "skin_tone": "#b57c56", "hair": "long_braid_with_jasmine", "eyes": "large_dark_expressive",
        "clothing": "maroon_silk_half_saree_gold_zari", "jewellery": ["gold_jhumkas", "bangles", "small_black_bindi"],
        "voice_id": "ta-IN-PallaviNeural", "height_m": 1.63,
        "expressions": ["neutral", "shy_smile", "joyful", "emotional", "surprised", "sad"],
    },
    "arin": {
        "id": "arin", "name": "Arin", "archetype": "traditional_south_indian", "age": 25,
        "skin_tone": "#ab734e", "hair": "short_wavy_black", "beard": "light_trim",
        "clothing": "cream_cotton_shirt_white_veshti_gold_border", "jewellery": [],
        "voice_id": "ta-IN-ValluvarNeural", "height_m": 1.76,
        "expressions": ["neutral", "warm_smile", "caring", "serious", "surprised", "emotional"],
    },
    "detective_rajan": {
        "id": "detective_rajan", "name": "Inspector Rajan", "archetype": "realistic_noir", "age": 42,
        "skin_tone": "#9d6b4b", "hair": "short_salt_pepper", "beard": "stubble",
        "clothing": "charcoal_trench_coat_dark_trousers", "jewellery": ["steel_watch"],
        "voice_id": "ta-IN-ValluvarNeural", "height_m": 1.79,
        "expressions": ["serious", "suspense", "thinking", "determined"],
    },
    "chibi_robo": {
        "id": "chibi_robo", "name": "Kutti Bot", "archetype": "robot_chibi", "age": 0,
        "skin_tone": "#dbe7f5", "hair": "antenna_fin", "clothing": "brushed_ceramic_shell_cyan_visor",
        "voice_id": "en-IN-NeerjaNeural", "height_m": 1.05,
        "expressions": ["happy", "curious", "surprised", "sleepy"],
    },
}


def list_characters() -> List[Dict[str, Any]]:
    return list(CHARACTER_TEMPLATES.values())


def create_character_profile(
    char_id: str,
    name: str,
    archetype: str = "stylized_cinematic",
    overrides: Optional[Dict[str, Any]] = None,
    out_json: Optional[str] = None,
) -> Dict[str, Any]:
    prof = dict(CHARACTER_TEMPLATES.get(char_id, CHARACTER_TEMPLATES["meera"]))
    prof.update({"id": char_id, "name": name, "archetype": archetype})
    if overrides:
        prof.update(overrides)
    prof["turnaround_views"] = ["front", "side_left", "side_right", "back", "three_quarter", "facial_closeup", "expression_sheet", "costume_sheet"]
    if out_json:
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(prof, fh, indent=2, ensure_ascii=False)
    return prof
