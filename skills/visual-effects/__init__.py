"""18 romantic & poetic visual effects overlays extending modules/color_grading."""

from __future__ import annotations

import math
from typing import List

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from modules.color_grading.engine import apply_visual_effect

EXTRA_OVERLAYS: List[str] = ["flower_petals", "fireflies", "animated_stars", "mist", "water_reflection", "romantic_light_streaks"]
ALL_LYRIC_OVERLAYS: List[str] = [
    "golden_particles", "dust", "bokeh", "vintage_grain", "lens_flare",
    "light_rays", "rain", "mist", "flower_petals", "fireflies",
    "fog", "animated_stars", "paper_texture", "film_scratches",
    "water_reflection", "shadow_animation", "cinematic_black_bars", "romantic_light_streaks",
]


def apply_lyric_overlay(img: Image.Image, effect: str, t: float, intensity: float = 0.65, seed: int = 17) -> Image.Image:
    ef = (effect or "").lower()
    w, h = img.size
    rng = np.random.default_rng(seed)

    if ef == "flower_petals":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        cols = [(251, 113, 133), (253, 164, 175), (255, 228, 230)]
        for i in range(int(24 * intensity)):
            x = ((rng.uniform(0, 1) + t * 0.08 + math.sin(t * 1.4 + i) * 0.04) % 1.1 - 0.05) * w
            y = ((rng.uniform(0, 1) + t * rng.uniform(0.10, 0.22)) % 1.1 - 0.05) * h
            r = rng.uniform(6, 13)
            d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55], fill=(*cols[i % 3], 190))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "fireflies":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i in range(int(28 * intensity)):
            x = ((rng.uniform(0, 1) + math.sin(t * 0.8 + i * 2.1) * 0.05) % 1.0) * w
            y = ((rng.uniform(0.1, 0.9) + math.cos(t * 0.6 + i * 1.5) * 0.04) % 1.0) * h
            tw = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(t * 3.0 + i))
            r = 4 + 4 * tw
            d.ellipse([x - r, y - r, x + r, y + r], fill=(254, 240, 138, int(230 * tw)))
        base = img.convert("RGBA")
        base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(radius=3)))
        return base.convert("RGB")

    if ef == "animated_stars":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i in range(int(60 * intensity)):
            x = rng.uniform(0, w)
            y = rng.uniform(0, h * 0.62)
            tw = 0.3 + 0.7 * abs(math.sin(t * 2.2 + i * 1.7))
            r = 1.0 + 1.8 * tw
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 232, int(230 * tw)))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "mist":
        return apply_visual_effect(img, "fog", t, intensity=intensity * 0.8, seed=seed)

    if ef == "water_reflection":
        arr = np.asarray(img).copy()
        split = int(h * 0.72)
        refl_h = h - split
        src_band = np.flipud(arr[max(0, split - refl_h) : split])
        if src_band.shape[0] == refl_h:
            yy = np.arange(refl_h)
            for ry in range(refl_h):
                shift = int(math.sin(ry * 0.28 + t * 4.5) * 4.0 * intensity)
                src_band[ry] = np.roll(src_band[ry], shift, axis=0)
            arr[split:] = (arr[split:] * 0.45 + src_band * 0.55).astype(np.uint8)
        return Image.fromarray(arr)

    if ef == "romantic_light_streaks":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        sy = h * (0.28 + 0.35 * (0.5 + 0.5 * math.sin(t * 0.45)))
        d.rectangle([0, int(sy - 14), w, int(sy + 14)], fill=(255, 224, 150, int(55 * intensity)))
        base = img.convert("RGBA")
        base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(radius=14)))
        return base.convert("RGB")

    return apply_visual_effect(img, ef, t, intensity=intensity, seed=seed)
