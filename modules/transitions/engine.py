"""25 reusable, reduced-motion-safe video transition effects for BEGIN CUT."""

from __future__ import annotations

import math
from typing import List

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TRANSITION_NAMES: List[str] = [
    "fade", "cross_dissolve", "zoom_in", "zoom_out", "whip_pan",
    "camera_shake", "glitch", "light_leak", "film_burn", "paper_tear",
    "page_turn", "ink_spread", "watercolor_reveal", "lens_blur",
    "circular_reveal", "mask_wipe", "match_cut", "flash_transition",
    "slide_transition", "3d_rotation", "parallax_reveal", "smoke_reveal",
    "newspaper_transition", "cinematic_shutter", "split_screen",
]


def ease_value(p: float, easing: str = "ease_in_out") -> float:
    x = max(0.0, min(1.0, float(p)))
    if easing == "linear":
        return x
    if easing == "ease_in":
        return x * x * x
    if easing == "ease_out":
        return 1.0 - (1.0 - x) ** 3
    # smooth ease_in_out cubic
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def apply_transition(
    frame_a: Image.Image,
    frame_b: Image.Image,
    progress: float,
    transition: str = "cross_dissolve",
    easing: str = "ease_in_out",
    direction: str = "left",
    intensity: float = 1.0,
    reduced_motion: bool = False,
) -> Image.Image:
    """Blend PIL RGB frames A -> B at normalized progress (0..1)."""
    tr = transition.lower()
    if reduced_motion and tr in ("flash_transition", "glitch", "camera_shake", "whip_pan"):
        tr = "cross_dissolve"

    p = ease_value(progress, easing)
    w, h = frame_a.size
    if frame_b.size != (w, h):
        frame_b = frame_b.resize((w, h), Image.BILINEAR)
    a = np.asarray(frame_a, dtype=np.float32)
    b = np.asarray(frame_b, dtype=np.float32)
    inten = max(0.2, min(1.5, float(intensity)))

    if tr == "cross_dissolve":
        out = a * (1.0 - p) + b * p
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr == "fade":
        if p < 0.5:
            out = a * (1.0 - p * 2.0)
        else:
            out = b * ((p - 0.5) * 2.0)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr == "flash_transition":
        # Safe soft warm glow — never harsh strobe
        base = a if p < 0.5 else b
        flash = math.sin(p * math.pi) ** 1.6 * 0.72 * min(1.0, inten)
        warm = np.array([255.0, 245.0, 222.0], dtype=np.float32)
        out = base * (1.0 - flash) + warm * flash
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr in ("zoom_in", "zoom_out"):
        scale_a = 1.0 + p * 0.45 * inten if tr == "zoom_in" else max(0.55, 1.0 - p * 0.35 * inten)
        cw, ch = max(8, int(w / scale_a)), max(8, int(h / scale_a))
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        if tr == "zoom_in":
            za = np.asarray(frame_a.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR), dtype=np.float32)
        else:
            canvas = Image.new("RGB", (w, h), (10, 10, 14))
            sub = frame_a.resize((max(8, int(w * scale_a)), max(8, int(h * scale_a))), Image.BILINEAR)
            canvas.paste(sub, ((w - sub.width) // 2, (h - sub.height) // 2))
            za = np.asarray(canvas, dtype=np.float32)
        out = za * (1.0 - p) + b * p
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr in ("whip_pan", "slide_transition", "parallax_reveal"):
        sign = -1 if direction in ("left", "up") else 1
        shift = int(w * p * sign)
        out = np.zeros_like(a)
        if direction in ("left", "right"):
            if sign < 0:
                ax = max(0, w - abs(shift))
                out[:, :ax] = a[:, w - ax :]
                out[:, ax:] = b[:, : w - ax]
            else:
                ax = min(w, abs(shift))
                out[:, :ax] = b[:, w - ax :]
                out[:, ax:] = a[:, : w - ax]
        else:
            sy = int(h * p)
            out[: h - sy, :] = a[sy:, :]
            out[h - sy :, :] = b[:sy, :]
        res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        if tr == "whip_pan":
            blur_amt = math.sin(p * math.pi) * 6.0 * inten
            if blur_amt > 0.6:
                res = res.filter(ImageFilter.BoxBlur(radius=blur_amt))
        return res

    if tr == "camera_shake":
        amp = math.sin(p * math.pi) * 18.0 * inten
        dx = int(math.sin(p * 37.0) * amp)
        dy = int(math.cos(p * 29.0) * amp * 0.7)
        base = a * (1.0 - p) + b * p
        out = np.roll(np.roll(base, dx, axis=1), dy, axis=0)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr == "glitch":
        base = (a if p < 0.5 else b).copy()
        band_amt = math.sin(p * math.pi) * 28.0 * inten
        rng = np.random.default_rng(int(p * 100))
        for _ in range(8):
            y0 = int(rng.integers(0, max(1, h - 24)))
            bh = int(rng.integers(8, 28))
            base[y0 : y0 + bh] = np.roll(base[y0 : y0 + bh], int(rng.uniform(-band_amt, band_amt)), axis=1)
        ch_shift = int(band_amt * 0.35)
        base[:, :, 0] = np.roll(base[:, :, 0], ch_shift, axis=1)
        return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

    if tr in ("light_leak", "film_burn"):
        col = np.array([255, 165, 65], dtype=np.float32) if tr == "light_leak" else np.array([255, 92, 24], dtype=np.float32)
        xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        wave = np.exp(-((xx - p) ** 2 + (yy - 0.4) ** 2) / 0.22) * math.sin(p * math.pi) * 1.15 * inten
        mask = np.clip(wave, 0.0, 0.92)[:, :, None]
        base = a * (1.0 - p) + b * p
        out = base * (1.0 - mask * 0.6) + col * mask
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr in ("paper_tear", "newspaper_transition"):
        yy = np.arange(h, dtype=np.float32)
        jag = np.sin(yy * 0.065) * 16.0 + np.sin(yy * 0.23) * 8.0 + np.cos(yy * 0.51) * 4.0
        edge = (p * (w + 120) - 60) + jag
        xx = np.arange(w, dtype=np.float32)[None, :]
        is_b = xx < edge[:, None]
        fiber = (np.abs(xx - edge[:, None]) < 14.0)
        out = np.where(is_b[:, :, None], b, a)
        paper_col = np.array([244, 236, 214], dtype=np.float32) if tr == "paper_tear" else np.array([225, 212, 182], dtype=np.float32)
        out = np.where(fiber[:, :, None], paper_col, out)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr == "page_turn":
        fold_x = int(w * (1.0 - p))
        out = b.copy()
        if fold_x > 0:
            out[:, :fold_x] = a[:, :fold_x]
            strip = min(48, w - fold_x)
            if strip > 0:
                grad = np.linspace(0.55, 1.0, strip, dtype=np.float32)[None, :, None]
                out[:, fold_x : fold_x + strip] = out[:, fold_x : fold_x + strip] * grad
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr in ("ink_spread", "watercolor_reveal", "circular_reveal", "smoke_reveal"):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cy, cx = h * 0.5, w * 0.5
        ang = np.arctan2(yy - cy, xx - cx)
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        max_r = math.hypot(cx, cy) * 1.15
        wobble = 0.0
        if tr == "ink_spread":
            wobble = np.sin(ang * 9.0) * 32.0 + np.cos(ang * 15.0) * 18.0
        elif tr in ("watercolor_reveal", "smoke_reveal"):
            wobble = np.sin(ang * 5.0 + p * 4.0) * 42.0
        radius = p * max_r + wobble * math.sin(p * math.pi)
        soft = 28.0 if tr in ("watercolor_reveal", "smoke_reveal") else 6.0
        mask = np.clip((radius - dist) / soft + 0.5, 0.0, 1.0)[:, :, None]
        out = a * (1.0 - mask) + b * mask
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr == "lens_blur":
        r = max(1, int(math.sin(p * math.pi) * 18 * inten))
        bl_a = np.asarray(frame_a.filter(ImageFilter.GaussianBlur(radius=r)), dtype=np.float32)
        bl_b = np.asarray(frame_b.filter(ImageFilter.GaussianBlur(radius=r)), dtype=np.float32)
        out = bl_a * (1.0 - p) + bl_b * p
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr in ("mask_wipe", "match_cut"):
        xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        diag = (xx * 0.78 + yy * 0.22)
        mask = np.clip((p * 1.15 - diag) * 28.0, 0.0, 1.0)[:, :, None]
        out = a * (1.0 - mask) + b * mask
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr == "3d_rotation":
        canvas = np.full_like(a, 14.0)
        if p < 0.5:
            sx = max(0.05, math.cos(p * math.pi))
            nw = max(4, int(w * sx))
            sub = np.asarray(frame_a.resize((nw, h), Image.BILINEAR), dtype=np.float32) * (0.45 + 0.55 * sx)
            ox = (w - nw) // 2
            canvas[:, ox : ox + nw] = sub
        else:
            sx = max(0.05, abs(math.cos(p * math.pi)))
            nw = max(4, int(w * sx))
            sub = np.asarray(frame_b.resize((nw, h), Image.BILINEAR), dtype=np.float32) * (0.45 + 0.55 * sx)
            ox = (w - nw) // 2
            canvas[:, ox : ox + nw] = sub
        return Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))

    if tr == "cinematic_shutter":
        stripes = 8
        out = a.copy()
        sw = max(1, h // stripes)
        for i in range(stripes):
            y0, y1 = i * sw, min(h, (i + 1) * sw)
            local = max(0.0, min(1.0, p * 1.6 - i * 0.07))
            sh_w = int((y1 - y0) * local)
            if sh_w > 0:
                out[y0 : y0 + sh_w, :] = b[y0 : y0 + sh_w, :]
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    if tr == "split_screen":
        mid = w // 2
        off = int((1.0 - p) * (mid + 20))
        out = a.copy()
        left_end = max(0, mid - off)
        right_start = min(w, mid + off)
        if left_end > 0:
            out[:, :left_end] = b[:, :left_end]
        if right_start < w:
            out[:, right_start:] = b[:, right_start:]
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    out = a * (1.0 - p) + b * p
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
