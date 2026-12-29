"""Procedural Tamil & general 3D environments, 19 lighting presets, and PBR material definitions."""

from __future__ import annotations

from typing import Any, Dict, List

LIGHTING_PRESETS_3D: Dict[str, Dict[str, Any]] = {
    "three_point": {"key_dir": [0.6, 0.8, 0.5], "key_color": [1.0, 0.96, 0.90], "ambient": 0.28, "bg": "#101828"},
    "golden_hour": {"key_dir": [0.9, 0.42, 0.3], "key_color": [1.0, 0.78, 0.45], "ambient": 0.26, "bg": "#241712"},
    "blue_hour": {"key_dir": [-0.4, 0.65, 0.6], "key_color": [0.55, 0.75, 1.0], "ambient": 0.24, "bg": "#0b1428"},
    "moonlight": {"key_dir": [-0.5, 0.85, 0.4], "key_color": [0.72, 0.84, 1.0], "ambient": 0.16, "bg": "#071022"},
    "candlelight": {"key_dir": [0.2, 0.4, 0.9], "key_color": [1.0, 0.62, 0.25], "ambient": 0.14, "bg": "#180d0a"},
    "rainy_night": {"key_dir": [-0.3, 0.9, 0.3], "key_color": [0.58, 0.76, 1.0], "ambient": 0.18, "bg": "#090f1c"},
    "neon": {"key_dir": [0.8, 0.5, 0.5], "key_color": [1.0, 0.22, 0.62], "ambient": 0.20, "bg": "#0b0714"},
    "studio": {"key_dir": [0.5, 0.9, 0.7], "key_color": [1.0, 0.98, 0.96], "ambient": 0.38, "bg": "#161b26"},
    "product_studio": {"key_dir": [0.7, 0.85, 0.55], "key_color": [1.0, 0.94, 0.82], "ambient": 0.25, "bg": "#0a0a10"},
    "volumetric": {"key_dir": [0.8, 0.7, -0.2], "key_color": [1.0, 0.88, 0.64], "ambient": 0.22, "bg": "#0d1a22"},
    "dramatic": {"key_dir": [0.95, 0.45, 0.2], "key_color": [1.0, 0.84, 0.65], "ambient": 0.12, "bg": "#08090e"},
    "rim_dramatic": {"key_dir": [-0.8, 0.6, -0.5], "key_color": [0.95, 0.75, 0.42], "ambient": 0.14, "bg": "#0a0c14"},
    "soft_cinematic": {"key_dir": [0.4, 0.8, 0.6], "key_color": [0.98, 0.94, 0.88], "ambient": 0.32, "bg": "#141a28"},
    "window_light": {"key_dir": [0.9, 0.6, 0.3], "key_color": [1.0, 0.92, 0.80], "ambient": 0.22, "bg": "#1a1716"},
    "hdri_day": {"key_dir": [0.4, 0.95, 0.4], "key_color": [1.0, 0.98, 0.94], "ambient": 0.42, "bg": "#1d2d44"},
    "key_light": {"key_dir": [0.7, 0.7, 0.6], "key_color": [1.0, 0.95, 0.86], "ambient": 0.15, "bg": "#0e1018"},
    "fill_light": {"key_dir": [-0.7, 0.5, 0.7], "key_color": [0.82, 0.88, 1.0], "ambient": 0.36, "bg": "#141824"},
    "rim_light": {"key_dir": [0.0, 0.7, -0.9], "key_color": [1.0, 0.85, 0.58], "ambient": 0.18, "bg": "#0b0e18"},
    "backlight": {"key_dir": [0.0, 0.55, -1.0], "key_color": [1.0, 0.76, 0.48], "ambient": 0.16, "bg": "#101018"},
}

ENVIRONMENTS_3D: Dict[str, Dict[str, Any]] = {
    "tamil_village_morning": {"category": "tamil", "lighting": "golden_hour", "ground_color": [92, 118, 66], "props": ["house_tiled_tamil", "temple_gopuram", "tree", "paddy_field"]},
    "traditional_courtyard": {"category": "tamil", "lighting": "candlelight", "ground_color": [112, 88, 70], "props": ["house_tiled_tamil", "pillars", "fairy_lights"]},
    "temple_street": {"category": "tamil", "lighting": "golden_hour", "ground_color": [122, 108, 92], "props": ["temple_gopuram", "house_tiled_tamil", "lantern"]},
    "rainy_railway_station": {"category": "tamil", "lighting": "rainy_night", "ground_color": [54, 62, 74], "props": ["platform", "lamp_post", "shelter", "rain"]},
    "crime_investigation_room": {"category": "general", "lighting": "dramatic", "ground_color": [42, 48, 58], "props": ["desk", "evidence_board", "lamp", "chair"]},
    "paddy_fields": {"category": "tamil", "lighting": "golden_hour", "ground_color": [74, 134, 62], "props": ["palm", "ridge", "river"]},
    "modern_city": {"category": "general", "lighting": "neon", "ground_color": [34, 38, 48], "props": ["tower", "street_lamp", "car"]},
    "luxury_studio": {"category": "commercial", "lighting": "product_studio", "ground_color": [24, 24, 30], "props": ["pedestal", "perfume_bottle"]},
    "forest": {"category": "general", "lighting": "volumetric", "ground_color": [44, 72, 42], "props": ["tree", "rock", "fireflies"]},
    "space": {"category": "general", "lighting": "rim_dramatic", "ground_color": [12, 14, 28], "props": ["planet", "ring", "stars"]},
}


def list_environments() -> List[Dict[str, Any]]:
    return [{"id": k, **v} for k, v in ENVIRONMENTS_3D.items()]


def get_environment(env_id: str) -> Dict[str, Any]:
    data = dict(ENVIRONMENTS_3D.get(env_id, ENVIRONMENTS_3D["tamil_village_morning"]))
    data["id"] = env_id if env_id in ENVIRONMENTS_3D else "tamil_village_morning"
    data["lighting_cfg"] = LIGHTING_PRESETS_3D.get(data["lighting"], LIGHTING_PRESETS_3D["golden_hour"])
    return data
