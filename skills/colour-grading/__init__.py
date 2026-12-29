"""16 lyric-focused colour grading presets + .cube LUT loader extending BEGIN CUT core."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import numpy as np

from modules.color_grading.engine import COLOR_PRESETS, apply_color_grade

LYRIC_COLOUR_PRESETS: Dict[str, Dict[str, Any]] = {
    "golden_romantic": {"exposure": 0.05, "contrast": 1.12, "saturation": 1.18, "tint": (1.13, 1.03, 0.85), "vignette": 0.28, "grain": 0.012},
    "warm_sunset": {"exposure": 0.04, "contrast": 1.14, "saturation": 1.24, "tint": (1.16, 0.99, 0.82), "vignette": 0.26, "grain": 0.010},
    "vintage_tamil_cinema": {"exposure": 0.02, "contrast": 1.10, "saturation": 1.12, "tint": (1.10, 1.00, 0.84), "vignette": 0.40, "grain": 0.018},
    "soft_pastel": {"exposure": 0.08, "contrast": 0.92, "saturation": 0.88, "tint": (1.04, 1.02, 1.04), "vignette": 0.16, "grain": 0.006},
    "moody_blue": {"exposure": -0.06, "contrast": 1.18, "saturation": 0.78, "tint": (0.84, 0.96, 1.15), "vignette": 0.45, "grain": 0.014},
    "heartbreak_desaturation": {"exposure": -0.04, "contrast": 1.14, "saturation": 0.36, "tint": (0.94, 0.97, 1.04), "vignette": 0.48, "grain": 0.016},
    "rich_cinematic_teal_and_orange": COLOR_PRESETS["teal_and_orange"],
    "dreamy_pink": {"exposure": 0.06, "contrast": 1.02, "saturation": 1.10, "tint": (1.10, 0.95, 1.08), "vignette": 0.22, "grain": 0.008},
    "rainy_night": {"exposure": -0.08, "contrast": 1.26, "saturation": 0.72, "tint": (0.82, 0.95, 1.14), "vignette": 0.50, "grain": 0.016},
    "warm_film_photography": {"exposure": 0.03, "contrast": 1.04, "saturation": 0.94, "tint": (1.08, 1.01, 0.90), "vignette": 0.32, "grain": 0.016},
    "black_and_white_emotional": COLOR_PRESETS["black_and_white"],
    "traditional_south_indian_wedding": {"exposure": 0.04, "contrast": 1.15, "saturation": 1.32, "tint": (1.12, 1.00, 0.84), "vignette": 0.24, "grain": 0.010},
    "golden_hour": COLOR_PRESETS["golden_hour"],
    "moonlight_romance": {"exposure": -0.04, "contrast": 1.16, "saturation": 0.86, "tint": (0.88, 0.97, 1.16), "vignette": 0.38, "grain": 0.012},
    "dark_poetic": {"exposure": -0.09, "contrast": 1.24, "saturation": 0.65, "tint": (0.95, 0.95, 1.02), "vignette": 0.54, "grain": 0.018},
    "rich_natural_colours": {"exposure": 0.02, "contrast": 1.08, "saturation": 1.14, "tint": (1.01, 1.01, 1.00), "vignette": 0.14, "grain": 0.004},
}


def list_colour_presets() -> List[str]:
    return list(LYRIC_COLOUR_PRESETS.keys())


def apply_lyric_grade(arr: np.ndarray, preset: str = "golden_romantic", seed: int = 0, overrides: Optional[Dict[str, Any]] = None) -> np.ndarray:
    cfg = dict(LYRIC_COLOUR_PRESETS.get(preset, LYRIC_COLOUR_PRESETS["golden_romantic"]))
    if overrides:
        cfg.update(overrides)
    return apply_color_grade(arr, "natural_daylight", overrides=cfg, seed=seed)


def match_clip_color(source_rgb: np.ndarray, target_ref_rgb: np.ndarray, strength: float = 0.5) -> np.ndarray:
    """Match channel mean/std of source frame gently to reference palette."""
    s = source_rgb.astype(np.float32)
    r = target_ref_rgb.astype(np.float32)
    alpha = max(0.0, min(1.0, strength))
    out = s.copy()
    for ch in range(3):
        sm, ss = float(np.mean(s[:, :, ch])), max(1.0, float(np.std(s[:, :, ch])))
        rm, rs = float(np.mean(r[:, :, ch])), max(1.0, float(np.std(r[:, :, ch])))
        matched = (s[:, :, ch] - sm) * (rs / ss) + rm
        out[:, :, ch] = s[:, :, ch] * (1.0 - alpha) + matched * alpha
    return np.clip(out, 0, 255).astype(np.uint8)
