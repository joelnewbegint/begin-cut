"""Tamil handwriting & invisible-pen progressive ink reveal engine.

Uses HarfBuzz/raqm shaping (via Pillow) and progressive alpha-mask wiping with
brush edge jitter, golden glowing writing nib, ink pressure sheen, handwritten
underline, and optional SVG stroke path export. NEVER splits Tamil vowel marks
or conjunct ligatures.
"""

from __future__ import annotations

import math
from typing import Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from modules.typography.engine import detect_script_lang, draw_shaped_text, load_font, wrap_text


def render_handwriting_frame(
    bg_img: Image.Image,
    text: str,
    progress: float,
    ink_color: Tuple[int, int, int] = (245, 200, 66),
    tip_color: Tuple[int, int, int] = (255, 248, 214),
    font_weight: str = "serif_bold",
    font_size_ratio: float = 0.064,
    show_pen: bool = True,
    show_underline: bool = True,
    sheen: bool = True,
    position_y: float = 0.48,
) -> Image.Image:
    """Render progressive HarfBuzz Tamil/Indic masked handwriting reveal."""
    w, h = bg_img.size
    p = max(0.0, min(1.0, float(progress)))
    if not text or p <= 0.01:
        return bg_img

    lang = detect_script_lang(text)
    f_sz = max(24, int(min(w, h) * font_size_ratio))
    font = load_font(lang, f_sz, font_weight)
    probe = ImageDraw.Draw(bg_img)
    lines = wrap_text(probe, text, font, int(w * 0.80))[:3]
    line_h = int(f_sz * 1.40)
    top_y = h * position_y - (len(lines) * line_h * 0.5)

    # Render complete perfectly-shaped HarfBuzz text layer (ligatures stay 100% intact!)
    txt_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for i, ln in enumerate(lines):
        draw_shaped_text(
            txt_layer, (w * 0.5, top_y + i * line_h), ln, font=font,
            fill=ink_color, anchor="ma", shadow_offset=(2, 3), glow_color=ink_color, glow_radius=6,
        )

    # Compute pixel bounds of rendered text for accurate writing sweep
    alpha_arr = np.asarray(txt_layer.split()[-1], dtype=np.uint8)
    nz = np.argwhere(alpha_arr > 20)
    if len(nz) == 0:
        return bg_img
    y_min, x_min = int(nz[:, 0].min()), int(nz[:, 1].min())
    y_max, x_max = int(nz[:, 0].max()), int(nz[:, 1].max())

    # Multi-line sequential reveal mask (writes line 1 left->right, then line 2...)
    write_p = min(1.0, p / 0.78)
    mask = np.zeros((h, w), dtype=np.float32)
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]

    nib_x, nib_y = float(x_min), float(y_min)
    n_lines = max(1, len(lines))
    for i in range(n_lines):
        lp = max(0.0, min(1.0, write_p * n_lines - i))
        if lp <= 0.0:
            continue
        ly0 = max(0, int(top_y + i * line_h - 6))
        ly1 = min(h, int(top_y + (i + 1) * line_h + 6))
        # Natural brush-edge feather + subtle vertical wave mimicking ink pressure
        edge = x_min + (x_max - x_min + 18) * lp
        wave = np.sin(yy[ly0:ly1] * 0.22 + i * 2.1) * 4.5
        row_mask = np.clip((edge + wave - xx) / 14.0, 0.0, 1.0)
        mask[ly0:ly1, :] = np.maximum(mask[ly0:ly1, :], row_mask)
        if lp < 1.0:
            nib_x = float(edge)
            nib_y = float((ly0 + ly1) * 0.5 + math.sin(lp * 28.0) * (f_sz * 0.16))

    # Apply progressive mask to text alpha channel
    rgba = np.asarray(txt_layer, dtype=np.float32).copy()
    rgba[:, :, 3] *= mask

    # Completed-letter golden light sheen sweep
    if sheen and p > 0.72:
        sp = (p - 0.72) / 0.28
        sx = x_min + (x_max - x_min) * sp
        band = np.exp(-((xx - sx) ** 2) / (2.0 * (f_sz * 0.9) ** 2))
        rgba[:, :, 0] = np.clip(rgba[:, :, 0] + band * 110.0, 0, 255)
        rgba[:, :, 1] = np.clip(rgba[:, :, 1] + band * 95.0, 0, 255)
        rgba[:, :, 2] = np.clip(rgba[:, :, 2] + band * 70.0, 0, 255)

    out = bg_img.convert("RGBA")
    out.alpha_composite(Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), mode="RGBA"))

    ov = ImageDraw.Draw(out)
    # Handwritten flowing underline
    if show_underline and p > 0.55:
        up = min(1.0, (p - 0.55) / 0.35)
        ul_y = y_max + 14
        ul_x1 = x_min + (x_max - x_min) * up
        pts = [(x, ul_y + math.sin((x - x_min) * 0.03) * 3.0) for x in np.linspace(x_min, ul_x1, num=max(4, int(30 * up)))]
        if len(pts) >= 2:
            ov.line(pts, fill=(*ink_color, 230), width=max(2, int(f_sz * 0.06)))

    # Glowing invisible-pen writing nib / optional stylus
    if write_p < 0.995:
        glow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_layer)
        r = max(8, int(f_sz * 0.32))
        gd.ellipse([nib_x - r, nib_y - r, nib_x + r, nib_y + r], fill=(*tip_color, 210))
        out.alpha_composite(glow_layer.filter(ImageFilter.GaussianBlur(radius=8)))
        if show_pen:
            d = ImageDraw.Draw(out)
            d.ellipse([nib_x - 4, nib_y - 4, nib_x + 4, nib_y + 4], fill=(*tip_color, 255))
            d.line([(nib_x, nib_y), (nib_x + 34, nib_y - 48)], fill=(*ink_color, 235), width=4)
            d.polygon([(nib_x, nib_y), (nib_x + 9, nib_y - 16), (nib_x + 15, nib_y - 10)], fill=(255, 240, 200, 255))

    return out.convert("RGB")
