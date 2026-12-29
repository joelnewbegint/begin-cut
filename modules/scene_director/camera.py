"""Reusable cinematic camera system (19 movements) with smooth easing."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

from PIL import Image

from modules.transitions.engine import ease_value

CAMERA_MOVEMENTS: List[str] = [
    "dolly_in", "dolly_out", "pan", "tilt", "orbit",
    "crane_shot", "tracking_shot", "push_in", "pull_out",
    "rack_focus", "dutch_angle", "handheld", "aerial_reveal",
    "extreme_close_up", "wide_establishing", "over_the_shoulder",
    "parallax_movement", "dramatic_reveal", "vertigo_dolly_zoom",
]


def camera_params(movement: str, progress: float, intensity: float = 1.0, easing: str = "ease_in_out") -> Dict[str, float]:
    """Return normalized camera transform parameters for time progress (0..1)."""
    p = ease_value(progress, easing)
    inten = max(0.0, min(1.8, float(intensity)))
    m = (movement or "dolly_in").lower()

    zoom, px, py, rot, blur = 1.0, 0.0, 0.0, 0.0, 0.0
    if m == "dolly_in":
        zoom = 1.0 + 0.16 * p * inten
    elif m == "dolly_out":
        zoom = 1.18 - 0.18 * p * inten
    elif m == "push_in":
        zoom = 1.0 + 0.24 * p * inten
    elif m == "pull_out":
        zoom = 1.24 - 0.24 * p * inten
    elif m == "pan":
        zoom, px = 1.12, (p - 0.5) * 0.10 * inten
    elif m == "tilt":
        zoom, py = 1.12, (p - 0.5) * 0.10 * inten
    elif m == "orbit":
        zoom = 1.10 + 0.04 * math.sin(p * math.pi)
        px = math.sin(p * math.pi * 2.0) * 0.04 * inten
        py = math.cos(p * math.pi * 2.0) * 0.02 * inten
    elif m == "crane_shot":
        zoom = 1.05 + 0.08 * p * inten
        py = (0.5 - p) * 0.10 * inten
    elif m == "tracking_shot":
        zoom, px, py = 1.14, (p - 0.5) * 0.12 * inten, math.sin(p * math.pi * 3.0) * 0.008 * inten
    elif m == "rack_focus":
        zoom = 1.06 + 0.04 * p
        blur = abs(math.cos(p * math.pi)) * 3.2 * inten
    elif m == "dutch_angle":
        zoom = 1.16
        rot = -4.5 * inten + 9.0 * inten * p
    elif m == "handheld":
        zoom = 1.06
        px = math.sin(progress * 11.0) * 0.012 * inten
        py = math.cos(progress * 8.5) * 0.010 * inten
        rot = math.sin(progress * 6.2) * 0.7 * inten
    elif m == "aerial_reveal":
        zoom = 1.26 - 0.26 * p * inten
        py = (0.4 - p * 0.4) * 0.08 * inten
    elif m == "extreme_close_up":
        zoom = 1.28 + 0.08 * p * inten
    elif m == "wide_establishing":
        zoom = 1.0 + 0.05 * p * inten
    elif m == "over_the_shoulder":
        zoom, px = 1.18, 0.05 * (p - 0.3) * inten
    elif m == "parallax_movement":
        zoom, px = 1.10, (p - 0.5) * 0.07 * inten
    elif m == "dramatic_reveal":
        zoom = 1.30 - 0.30 * p * inten
        rot = (1.0 - p) * 2.5 * inten
    elif m == "vertigo_dolly_zoom":
        zoom = 1.04 + 0.28 * (math.sin(p * math.pi) ** 1.1) * inten
        px = math.sin(p * math.pi) * 0.01 * inten

    return {"zoom": zoom, "pan_x": px, "pan_y": py, "rotation_deg": rot, "blur": blur}


def apply_camera_2d(img: Image.Image, params: Dict[str, float]) -> Image.Image:
    """Apply smooth zoom/pan/rotation/focus transform to a PIL image."""
    w, h = img.size
    zoom = max(1.0, float(params.get("zoom", 1.0)))
    px = float(params.get("pan_x", 0.0))
    py = float(params.get("pan_y", 0.0))
    rot = float(params.get("rotation_deg", 0.0))
    blur = float(params.get("blur", 0.0))

    work = img
    if abs(rot) > 0.05:
        work = work.rotate(rot, resample=Image.BICUBIC, expand=False)
    cw = max(8, int(w / zoom))
    ch = max(8, int(h / zoom))
    cx = int(w * 0.5 + px * w)
    cy = int(h * 0.5 + py * h)
    x0 = max(0, min(w - cw, cx - cw // 2))
    y0 = max(0, min(h - ch, cy - ch // 2))
    out = work.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)
    if blur > 0.3:
        from PIL import ImageFilter

        out = out.filter(ImageFilter.GaussianBlur(radius=blur))
    return out
