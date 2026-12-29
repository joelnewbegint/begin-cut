"""Configurable color grading presets & 20+ visual effects engine for BEGIN CUT."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

COLOR_PRESETS: Dict[str, Dict[str, Any]] = {
    "cinematic_warm": {"exposure": 0.04, "contrast": 1.12, "saturation": 1.08, "tint": (1.06, 1.01, 0.91), "vignette": 0.30, "grain": 0.012},
    "cool_thriller": {"exposure": -0.05, "contrast": 1.24, "saturation": 0.78, "tint": (0.86, 0.97, 1.12), "vignette": 0.46, "grain": 0.016},
    "vintage_film": {"exposure": 0.02, "contrast": 0.98, "saturation": 0.76, "tint": (1.07, 1.00, 0.86), "vignette": 0.38, "grain": 0.018},
    "golden_hour": {"exposure": 0.06, "contrast": 1.10, "saturation": 1.20, "tint": (1.14, 1.02, 0.82), "vignette": 0.25, "grain": 0.010},
    "dark_crime": {"exposure": -0.08, "contrast": 1.30, "saturation": 0.66, "tint": (0.88, 0.93, 1.04), "vignette": 0.52, "grain": 0.018},
    "natural_daylight": {"exposure": 0.02, "contrast": 1.04, "saturation": 1.06, "tint": (1.00, 1.00, 1.00), "vignette": 0.12, "grain": 0.0},
    "teal_and_orange": {"exposure": 0.0, "contrast": 1.18, "saturation": 1.16, "tint": (1.08, 0.99, 0.96), "shadows": (-0.06, 0.05, 0.09), "highlights": (0.09, 0.03, -0.05), "vignette": 0.32, "grain": 0.010},
    "black_and_white": {"exposure": 0.0, "contrast": 1.26, "saturation": 0.0, "tint": (1.0, 1.0, 1.0), "vignette": 0.40, "grain": 0.016},
    "muted_documentary": {"exposure": -0.02, "contrast": 1.06, "saturation": 0.70, "tint": (0.98, 0.99, 0.95), "vignette": 0.28, "grain": 0.012},
    "traditional_indian_cinema": {"exposure": 0.03, "contrast": 1.16, "saturation": 1.28, "tint": (1.10, 0.99, 0.86), "vignette": 0.30, "grain": 0.012},
}

EFFECT_NAMES: List[str] = [
    "rain", "snow", "fog", "dust", "smoke", "fire_particles",
    "golden_particles", "light_rays", "lens_flare", "film_scratches",
    "vintage_grain", "vhs_distortion", "neon_glow", "bokeh",
    "depth_of_field", "shadow_animation", "cinematic_black_bars",
    "paper_texture", "watercolor_texture", "glass_effects",
]


_VIGNETTE_CACHE: Dict[Tuple[int, int, float], np.ndarray] = {}


def _vignette_mask(h: int, w: int, strength: float) -> np.ndarray:
    key = (h, w, round(float(strength), 3))
    if key in _VIGNETTE_CACHE:
        return _VIGNETTE_CACHE[key]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = h * 0.5, w * 0.5
    dist = np.sqrt(((xx - cx) / max(1.0, cx)) ** 2 + ((yy - cy) / max(1.0, cy)) ** 2)
    mask = 1.0 - np.clip((dist - 0.35) / 1.1, 0.0, 1.0) ** 1.8 * strength
    arr = mask[:, :, None]
    if len(_VIGNETTE_CACHE) < 32:
        _VIGNETTE_CACHE[key] = arr
    return arr


def apply_color_grade(
    arr: np.ndarray,
    preset: str = "cinematic_warm",
    overrides: Optional[Dict[str, Any]] = None,
    seed: int = 0,
) -> np.ndarray:
    cfg = dict(COLOR_PRESETS.get(preset, COLOR_PRESETS["cinematic_warm"]))
    if overrides:
        cfg.update(overrides)

    img = arr.astype(np.float32) / 255.0
    exposure = float(cfg.get("exposure", 0.0))
    contrast = float(cfg.get("contrast", 1.0))
    saturation = float(cfg.get("saturation", 1.0))
    tint = cfg.get("tint", (1.0, 1.0, 1.0))
    vig = float(cfg.get("vignette", 0.0))
    grain = float(cfg.get("grain", 0.0))

    img = np.clip(img + exposure, 0.0, 1.0)
    img = np.clip((img - 0.5) * contrast + 0.5, 0.0, 1.0)

    luma = (0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2])[:, :, None]
    img = np.clip(luma + (img - luma) * saturation, 0.0, 1.0)

    img[:, :, 0] *= float(tint[0])
    img[:, :, 1] *= float(tint[1])
    img[:, :, 2] *= float(tint[2])

    if "shadows" in cfg:
        sh = np.array(cfg["shadows"], dtype=np.float32)
        img += sh * (1.0 - luma)
    if "highlights" in cfg:
        hi = np.array(cfg["highlights"], dtype=np.float32)
        img += hi * luma

    if vig > 0.01:
        img *= _vignette_mask(img.shape[0], img.shape[1], vig)

    if grain > 0.005:
        # Subtle cached 4-frame cinema grain pattern — crisp look, ~40x smaller H.264 output
        rng = np.random.default_rng(101 + (seed % 4))
        gh, gw = max(16, img.shape[0] // 2), max(16, img.shape[1] // 2)
        small = rng.normal(0.0, grain, size=(gh, gw)).astype(np.float32)
        noise = np.repeat(np.repeat(small, 2, axis=0), 2, axis=1)[: img.shape[0], : img.shape[1], None]
        img = np.clip(img + noise, 0.0, 1.0)

    return (np.clip(img, 0.0, 1.0) * 255.0).astype(np.uint8)


def apply_visual_effect(
    img: Image.Image,
    effect: str,
    t: float,
    intensity: float = 0.7,
    seed: int = 7,
) -> Image.Image:
    """Apply a named procedural visual effect to a PIL RGB image at time t."""
    w, h = img.size
    inten = max(0.0, min(1.5, float(intensity)))
    rng = np.random.default_rng(seed)
    ef = effect.lower()

    if ef == "rain":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        count = int(110 * inten)
        for i in range(count):
            bx = rng.uniform(-0.1, 1.1)
            by = rng.uniform(0.0, 1.0)
            spd = rng.uniform(1.1, 2.3)
            x = ((bx - t * 0.12 * spd) % 1.2 - 0.1) * w
            y = ((by + t * spd) % 1.15 - 0.07) * h
            length = rng.uniform(18, 42)
            alpha = int(rng.uniform(70, 165) * min(1.0, inten))
            d.line([(x, y), (x - length * 0.22, y + length)], fill=(195, 220, 250, alpha), width=1 if i % 3 else 2)
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "snow":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for i in range(int(90 * inten)):
            x = ((rng.uniform(0, 1) + math.sin(t * 0.9 + i) * 0.025 + t * 0.02) % 1.0) * w
            y = ((rng.uniform(0, 1) + t * rng.uniform(0.10, 0.28)) % 1.0) * h
            r = rng.uniform(1.5, 5.2)
            a = int(rng.uniform(110, 235))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(248, 252, 255, a))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef in ("dust", "golden_particles", "fire_particles"):
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        col = (245, 200, 75) if ef == "golden_particles" else ((255, 118, 38) if ef == "fire_particles" else (225, 220, 200))
        dir_y = -0.22 if ef == "fire_particles" else (-0.06 if ef == "golden_particles" else 0.03)
        for i in range(int(65 * inten)):
            x = ((rng.uniform(0, 1) + math.sin(t * 0.7 + i * 1.3) * 0.03) % 1.0) * w
            y = ((rng.uniform(0, 1) + t * dir_y * rng.uniform(0.5, 1.5)) % 1.0) * h
            r = rng.uniform(1.8, 5.5) if ef != "dust" else rng.uniform(1.0, 3.0)
            tw = 0.55 + 0.45 * math.sin(t * 3.1 + i)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(*col, int(200 * tw * min(1.0, inten))))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=1.2))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef in ("fog", "smoke"):
        arr = np.asarray(img, dtype=np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        xn = xx / max(1, w)
        yn = yy / max(1, h)
        wave = (
            np.sin((xn + t * 0.08) * math.pi * 2.5) * 0.5
            + np.cos((xn * 1.7 - t * 0.05) * math.pi * 2.0 + yn * 2.5) * 0.5
        ) * 0.5 + 0.5
        band = np.clip((yn - (0.28 if ef == "fog" else 0.15)) / 0.72, 0.0, 1.0)
        fog_col = np.array([210, 218, 228], dtype=np.float32) if ef == "fog" else np.array([170, 175, 182], dtype=np.float32)
        alpha = np.clip(wave * band * (0.42 if ef == "fog" else 0.52) * inten, 0.0, 0.75)[:, :, None]
        out = arr * (1.0 - alpha) + fog_col * alpha
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if ef == "light_rays":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        ox = w * (0.22 + 0.08 * math.sin(t * 0.4))
        for i in range(6):
            ang = 0.25 + i * 0.14 + math.sin(t * 0.35 + i) * 0.03
            ex = ox + math.cos(ang) * w * 1.4
            ey = -40 + math.sin(ang) * h * 1.6
            spread = 50 + i * 18
            d.polygon([(ox, -30), (ex - spread, ey), (ex + spread, ey)], fill=(255, 228, 150, int(26 * inten)))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=14))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "lens_flare":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        lx = w * (0.28 + 0.35 * (0.5 + 0.5 * math.sin(t * 0.5)))
        ly = h * 0.32
        for rad, col, alpha in [(140, (255, 232, 170), 55), (65, (255, 250, 225), 95), (30, (120, 210, 255), 75)]:
            r = rad * inten
            cx = lx if rad != 30 else (w - lx) * 0.7 + w * 0.15
            cy = ly if rad != 30 else h * 0.62
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*col, int(alpha * min(1.0, inten))))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=12))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "film_scratches":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        step = int(t * 10)
        srng = np.random.default_rng(seed + step)
        for _ in range(int(5 * inten)):
            sx = srng.uniform(0, w)
            d.line([(sx, 0), (sx + srng.uniform(-3, 3), h)], fill=(235, 225, 200, int(90 * inten)), width=1)
        for _ in range(int(16 * inten)):
            px, py = srng.uniform(0, w), srng.uniform(0, h)
            pr = srng.uniform(1, 3)
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(245, 238, 220, int(130 * inten)))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "vintage_grain":
        arr = apply_color_grade(np.asarray(img), "vintage_film", {"grain": 0.10 * inten}, seed=int(t * 24) + seed)
        return Image.fromarray(arr)

    if ef == "vhs_distortion":
        arr = np.asarray(img).copy()
        shift = int(4 * inten * (0.6 + 0.4 * math.sin(t * 11)))
        arr[:, :, 0] = np.roll(arr[:, :, 0], shift, axis=1)
        arr[:, :, 2] = np.roll(arr[:, :, 2], -shift, axis=1)
        arr[::4, :, :] = (arr[::4, :, :].astype(np.float32) * 0.78).astype(np.uint8)
        band_y = int((t * 140) % max(1, h - 20))
        arr[band_y : band_y + 10, :, :] = np.roll(arr[band_y : band_y + 10, :, :], int(14 * inten), axis=1)
        return Image.fromarray(arr)

    if ef == "neon_glow":
        glow = img.filter(ImageFilter.GaussianBlur(radius=max(2, int(8 * inten))))
        arr = np.asarray(img, dtype=np.float32)
        garr = np.asarray(glow, dtype=np.float32)
        out = arr + garr * (0.48 * inten)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if ef == "bokeh":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        palette = [(255, 210, 100), (255, 160, 90), (110, 200, 255), (245, 240, 220)]
        for i in range(int(18 * inten)):
            bx = ((rng.uniform(0, 1) + math.sin(t * 0.3 + i) * 0.02) % 1.0) * w
            by = ((rng.uniform(0, 1) + math.cos(t * 0.25 + i) * 0.02) % 1.0) * h
            r = rng.uniform(18, 56)
            col = palette[i % len(palette)]
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=(*col, int(48 * min(1.0, inten))))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=8))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "depth_of_field":
        blur = img.filter(ImageFilter.GaussianBlur(radius=max(2, int(7 * inten))))
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        sharp_band = np.exp(-((yy - 0.52) ** 2) / 0.075)
        out = np.asarray(img, dtype=np.float32) * sharp_band + np.asarray(blur, dtype=np.float32) * (1.0 - sharp_band)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if ef == "shadow_animation":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        offset = math.sin(t * 0.8) * w * 0.14
        for i in range(5):
            x = -w * 0.2 + i * (w * 0.26) + offset
            d.polygon([(x, 0), (x + 120, 0), (x + 40, h), (x - 80, h)], fill=(0, 0, 0, int(92 * inten)))
        ov = ov.filter(ImageFilter.GaussianBlur(radius=6))
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    if ef == "cinematic_black_bars":
        out = img.copy()
        d = ImageDraw.Draw(out)
        bar_h = int(h * 0.115 * min(1.0, inten))
        d.rectangle([0, 0, w, bar_h], fill=(0, 0, 0))
        d.rectangle([0, h - bar_h, w, h], fill=(0, 0, 0))
        return out

    if ef in ("paper_texture", "watercolor_texture"):
        arr = np.asarray(img, dtype=np.float32)
        small = rng.normal(0.0, 12.0 if ef == "paper_texture" else 16.0, (max(8, h // 3), max(8, w // 3))).astype(np.float32)
        tex = np.asarray(Image.fromarray(np.clip(small + 128, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32) - 128.0
        if ef == "paper_texture":
            out = arr + tex[:, :, None] * 0.9 * inten
            out = out * np.array([1.02, 0.99, 0.93], dtype=np.float32)
        else:
            soft = np.asarray(img.filter(ImageFilter.GaussianBlur(radius=1.5)), dtype=np.float32)
            out = soft * 0.65 + arr * 0.35 + tex[:, :, None] * 0.6 * inten
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if ef == "glass_effects":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        cx = w * (0.25 + 0.5 * (0.5 + 0.5 * math.sin(t * 0.6)))
        d.polygon([(cx - 120, 0), (cx + 120, 0), (cx - 10, h), (cx - 250, h)], fill=(255, 255, 255, int(42 * inten)))
        d.rounded_rectangle([int(w * 0.08), int(h * 0.14), int(w * 0.92), int(h * 0.86)], radius=24, outline=(255, 255, 255, int(90 * inten)), width=3)
        base = img.convert("RGBA")
        base.alpha_composite(ov)
        return base.convert("RGB")

    return img


def ffmpeg_filter_for_preset(preset: str) -> str:
    """Return an FFmpeg video filter string approximating a color preset."""
    mapping = {
        "cinematic_warm": "eq=contrast=1.12:saturation=1.08:brightness=0.02,colorbalance=rs=0.06:bs=-0.06,vignette=PI/5",
        "cool_thriller": "eq=contrast=1.22:saturation=0.78:brightness=-0.04,colorbalance=rs=-0.08:bs=0.10,vignette=PI/4",
        "vintage_film": "eq=contrast=0.95:saturation=0.72,colorbalance=rs=0.08:bs=-0.10,noise=alls=8:allf=t,vignette=PI/4",
        "golden_hour": "eq=contrast=1.10:saturation=1.20:brightness=0.03,colorbalance=rs=0.10:gs=0.03:bs=-0.10",
        "dark_crime": "eq=contrast=1.30:saturation=0.62:brightness=-0.08,colorbalance=rs=-0.06:bs=0.05,vignette=PI/3.5",
        "natural_daylight": "eq=contrast=1.04:saturation=1.06:brightness=0.01",
        "teal_and_orange": "eq=contrast=1.18:saturation=1.16,colorbalance=rs=-0.08:bs=0.08:rh=0.10:bh=-0.06",
        "black_and_white": "hue=s=0,eq=contrast=1.26,vignette=PI/4",
        "muted_documentary": "eq=contrast=1.06:saturation=0.68:brightness=-0.01,vignette=PI/5",
        "traditional_indian_cinema": "eq=contrast=1.16:saturation=1.26:brightness=0.02,colorbalance=rs=0.09:bs=-0.09",
    }
    return mapping.get(preset, mapping["cinematic_warm"])
