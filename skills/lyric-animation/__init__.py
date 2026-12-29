"""30 editable cinematic lyric typography presets & rendering controls."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter

from modules.transitions.engine import ease_value
from modules.typography.engine import detect_script_lang, draw_shaped_text, load_font, reveal_graphemes, wrap_text

LYRIC_TYPOGRAPHY_PRESETS: List[Dict[str, Any]] = [
    {"id": "golden-cinematic-lyrics", "num": 1, "name": "Golden Cinematic Lyrics", "font_weight": "serif_bold", "color": "#F5C842", "glow": "#D97706", "entrance": "fade_up", "exit": "fade", "easing": "ease_in_out", "motion": 0.7},
    {"id": "handwritten-ink-reveal", "num": 2, "name": "Handwritten Ink Reveal", "font_weight": "serif_bold", "color": "#FFF6DF", "glow": "#F5C842", "entrance": "handwriting", "exit": "fade", "easing": "ease_out", "motion": 0.8},
    {"id": "glowing-white-lyrics", "num": 3, "name": "Glowing White Lyrics", "font_weight": "sans_bold", "color": "#FFFFFF", "glow": "#E2E8F0", "entrance": "fade", "exit": "fade", "easing": "ease_in_out", "motion": 0.5},
    {"id": "minimal-romantic", "num": 4, "name": "Minimal Romantic Typography", "font_weight": "serif_regular", "color": "#FDECE8", "glow": "#F9A8D4", "entrance": "drift", "exit": "fade", "easing": "ease_in_out", "motion": 0.4},
    {"id": "floating-tamil-calligraphy", "num": 5, "name": "Floating Tamil Calligraphy", "font_weight": "serif_bold", "color": "#F8E7B9", "glow": "#F5C842", "entrance": "handwriting", "exit": "float_out", "easing": "ease_in_out", "motion": 0.65},
    {"id": "typewriter-animation", "num": 6, "name": "Typewriter Animation", "font_weight": "mono", "color": "#E5E7EB", "glow": None, "entrance": "typewriter", "exit": "fade", "easing": "linear", "motion": 0.3},
    {"id": "word-by-word-reveal", "num": 7, "name": "Word-by-Word Reveal", "font_weight": "sans_bold", "color": "#F8FAFC", "glow": "#38BDF8", "entrance": "word_pop", "exit": "fade", "easing": "ease_out", "motion": 0.6},
    {"id": "karaoke-highlighting", "num": 8, "name": "Karaoke Highlighting", "font_weight": "sans_bold", "color": "#F5C842", "glow": "#F5C842", "entrance": "karaoke", "exit": "fade", "easing": "linear", "motion": 0.5},
    {"id": "brush-stroke-reveal", "num": 9, "name": "Brush Stroke Reveal", "font_weight": "serif_bold", "color": "#FFFBEB", "glow": "#FBBF24", "entrance": "wipe", "exit": "fade", "easing": "ease_out", "motion": 0.75},
    {"id": "liquid-ink-animation", "num": 10, "name": "Liquid Ink Animation", "font_weight": "serif_bold", "color": "#E2E8F0", "glow": "#60A5FA", "entrance": "ink_reveal", "exit": "blur_out", "easing": "ease_in_out", "motion": 0.7},
    {"id": "neon-glowing-text", "num": 11, "name": "Neon Glowing Text", "font_weight": "sans_bold", "color": "#00F5D4", "glow": "#FF006E", "entrance": "pulse_in", "exit": "fade", "easing": "ease_out", "motion": 0.85},
    {"id": "glass-typography", "num": 12, "name": "Glass Typography", "font_weight": "sans_bold", "color": "#E0F2FE", "glow": "#7DD3FC", "entrance": "fade_up", "exit": "fade", "easing": "ease_in_out", "motion": 0.45},
    {"id": "metallic-golden-text", "num": 13, "name": "Metallic Golden Text", "font_weight": "serif_bold", "color": "#FFD166", "glow": "#B45309", "entrance": "light_sweep", "exit": "fade", "easing": "ease_in_out", "motion": 0.6},
    {"id": "vintage-film-typography", "num": 14, "name": "Vintage Film Typography", "font_weight": "serif_regular", "color": "#EFE2C6", "glow": "#9A6B32", "entrance": "fade", "exit": "fade", "easing": "ease_in_out", "motion": 0.4},
    {"id": "paper-texture-lettering", "num": 15, "name": "Paper Texture Lettering", "font_weight": "serif_bold", "color": "#26211D", "glow": None, "entrance": "wipe", "exit": "fade", "easing": "ease_out", "motion": 0.5},
    {"id": "flower-petal-reveal", "num": 16, "name": "Flower Petal Reveal", "font_weight": "serif_bold", "color": "#FFE4E6", "glow": "#FB7185", "entrance": "drift", "exit": "float_out", "easing": "ease_in_out", "motion": 0.55},
    {"id": "dust-particle-reveal", "num": 17, "name": "Dust Particle Reveal", "font_weight": "serif_regular", "color": "#FEF3C7", "glow": "#F59E0B", "entrance": "fade_up", "exit": "blur_out", "easing": "ease_in_out", "motion": 0.5},
    {"id": "light-sweep-reveal", "num": 18, "name": "Light Sweep Reveal", "font_weight": "sans_bold", "color": "#FFFFFF", "glow": "#F5C842", "entrance": "light_sweep", "exit": "fade", "easing": "ease_in_out", "motion": 0.65},
    {"id": "smoke-dissolve-text", "num": 19, "name": "Smoke Dissolve Text", "font_weight": "serif_bold", "color": "#E2E8F0", "glow": "#94A3B8", "entrance": "blur_in", "exit": "blur_out", "easing": "ease_in_out", "motion": 0.5},
    {"id": "masked-text-reveal", "num": 20, "name": "Masked Text Reveal", "font_weight": "sans_bold", "color": "#F8FAFC", "glow": None, "entrance": "wipe", "exit": "fade", "easing": "ease_out", "motion": 0.6},
    {"id": "text-behind-character", "num": 21, "name": "Text Behind Character", "font_weight": "sans_bold", "color": "#F5C842", "glow": "#F5C842", "entrance": "fade_up", "exit": "fade", "easing": "ease_in_out", "motion": 0.45},
    {"id": "text-following-camera", "num": 22, "name": "Text Following Camera Movement", "font_weight": "sans_bold", "color": "#F8FAFC", "glow": "#38BDF8", "entrance": "drift", "exit": "fade", "easing": "ease_in_out", "motion": 0.8},
    {"id": "perspective-typography", "num": 23, "name": "Perspective Typography", "font_weight": "sans_bold", "color": "#FEF08A", "glow": "#F59E0B", "entrance": "fade_up", "exit": "fade", "easing": "ease_out", "motion": 0.7},
    {"id": "water-reflection-lyrics", "num": 24, "name": "Water Reflection Lyrics", "font_weight": "serif_regular", "color": "#E0F2FE", "glow": "#38BDF8", "entrance": "reflection", "exit": "fade", "easing": "ease_in_out", "motion": 0.5},
    {"id": "cinematic-blur-reveal", "num": 25, "name": "Cinematic Blur Reveal", "font_weight": "serif_bold", "color": "#F8FAFC", "glow": "#CBD5E1", "entrance": "blur_in", "exit": "blur_out", "easing": "ease_in_out", "motion": 0.45},
    {"id": "heartbeat-pulse-text", "num": 26, "name": "Heartbeat Pulse Text", "font_weight": "sans_bold", "color": "#FDA4AF", "glow": "#E11D48", "entrance": "pulse_in", "exit": "fade", "easing": "ease_out", "motion": 0.9},
    {"id": "film-title-typography", "num": 27, "name": "Film Title Typography", "font_weight": "serif_bold", "color": "#F5E9D3", "glow": "#D97706", "entrance": "fade", "exit": "fade", "easing": "ease_in_out", "motion": 0.35},
    {"id": "dreamy-floating-text", "num": 28, "name": "Dreamy Floating Text", "font_weight": "serif_regular", "color": "#F3E8FF", "glow": "#C084FC", "entrance": "drift", "exit": "float_out", "easing": "ease_in_out", "motion": 0.6},
    {"id": "minimal-lowercase-english", "num": 29, "name": "Minimal Lowercase English Lyrics", "font_weight": "sans_regular", "color": "#F1F5F9", "glow": None, "entrance": "fade", "exit": "fade", "easing": "ease_in_out", "motion": 0.25},
    {"id": "traditional-tamil-poetic", "num": 30, "name": "Traditional Tamil Poetic Typography", "font_weight": "serif_bold", "color": "#F5C842", "glow": "#B45309", "entrance": "handwriting", "exit": "fade", "easing": "ease_in_out", "motion": 0.55},
]

# Attach full editable schema defaults to every preset
for _p in LYRIC_TYPOGRAPHY_PRESETS:
    _p.update({
        "font_family": "Noto Serif Tamil" if "tamil" in _p["id"] or "serif" in _p["font_weight"] else "Noto Sans",
        "font_size_ratio": 0.062,
        "letter_spacing": 0,
        "line_spacing": 1.35,
        "position_y": 0.50,
        "rotation_deg": 0.0,
        "outline_width": 0,
        "shadow_offset": [3, 3],
        "glow_radius": 8 if _p["glow"] else 0,
        "anim_duration_s": 0.9,
        "background_contrast": True,
    })


def _hex(c: Optional[str]) -> Optional[Tuple[int, int, int]]:
    if not c:
        return None
    s = c.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def list_lyric_presets() -> List[Dict[str, Any]]:
    return list(LYRIC_TYPOGRAPHY_PRESETS)


def get_lyric_preset(preset_id: str) -> Dict[str, Any]:
    low = (preset_id or "").lower()
    for p in LYRIC_TYPOGRAPHY_PRESETS:
        if p["id"] == low or low in p["id"] or low in p["name"].lower():
            return dict(p)
    return dict(LYRIC_TYPOGRAPHY_PRESETS[0])


def render_lyric_overlay(
    img: Image.Image,
    text: str,
    progress: float,
    preset_id: str = "golden-cinematic-lyrics",
    translation: str = "",
    beat_pulse: float = 0.0,
    overrides: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    """Composite an animated lyric preset frame onto an image (grapheme-safe Tamil+EN)."""
    if not text:
        return img
    cfg = get_lyric_preset(preset_id)
    if overrides:
        cfg.update(overrides)
    w, h = img.size
    p = max(0.0, min(1.0, float(progress)))
    ep = ease_value(min(1.0, p * 2.2), cfg.get("easing", "ease_in_out"))
    fade_out = 1.0 if p < 0.86 else max(0.0, (1.0 - p) / 0.14)
    opacity = min(1.0, ep * 1.4) * fade_out

    lang = detect_script_lang(text)
    if cfg["id"] == "minimal-lowercase-english" and lang == "en":
        text = text.lower()

    f_sz = max(22, int(min(w, h) * float(cfg.get("font_size_ratio", 0.062)) * (1.0 + beat_pulse * 0.045)))
    font = load_font(lang, f_sz, cfg.get("font_weight", "serif_bold"))
    probe = ImageDraw.Draw(img)
    col = _hex(cfg.get("color")) or (245, 200, 66)
    glow = _hex(cfg.get("glow"))

    ent = cfg.get("entrance", "fade_up")
    dy = 0.0
    if ent == "fade_up":
        dy = (1.0 - ep) * 28.0
    elif ent == "drift":
        dy = math.sin(p * math.pi * 2.0) * 10.0 * float(cfg.get("motion", 0.5))
    elif ent == "word_pop":
        words = text.split()
        k = max(1, int(round(min(1.0, p * 1.8) * len(words))))
        text = " ".join(words[:k])
    elif ent in ("typewriter", "handwriting", "ink_reveal"):
        text = reveal_graphemes(text, min(1.0, p * 1.7))

    lines = wrap_text(probe, text, font, int(w * 0.82))[:3]
    line_h = int(f_sz * float(cfg.get("line_spacing", 1.35)))
    base_y = h * float(cfg.get("position_y", 0.48)) - (len(lines) * line_h * 0.5) + dy

    out = img.copy()
    # Optional soft dark contrast band for crisp legibility
    if cfg.get("background_contrast") and cfg["id"] != "paper-texture-lettering":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rectangle([0, int(base_y - 24), w, int(base_y + len(lines) * line_h + (54 if translation else 22))], fill=(6, 6, 10, int(86 * opacity)))
        base_rgba = out.convert("RGBA")
        base_rgba.alpha_composite(ov.filter(ImageFilter.GaussianBlur(radius=10)))
        out = base_rgba.convert("RGB")

    y = base_y
    sh = tuple(cfg.get("shadow_offset", [3, 3]))
    for ln in lines:
        draw_shaped_text(
            out, (w * 0.5, y), ln, font=font, fill=col, anchor="ma",
            shadow_offset=sh, glow_color=glow, glow_radius=int(cfg.get("glow_radius", 0)),
            opacity=opacity,
        )
        # Water reflection echo
        if ent == "reflection":
            draw_shaped_text(out, (w * 0.5, y + line_h * 0.88), ln, font=font, fill=col, anchor="ma", opacity=opacity * 0.25)
        y += line_h

    if translation:
        tf = load_font(detect_script_lang(translation), max(16, int(f_sz * 0.54)), "sans_regular")
        draw_shaped_text(out, (w * 0.5, y + 6), translation, font=tf, fill=(235, 228, 212), anchor="ma", shadow_offset=(2, 2), opacity=opacity * 0.92)
    return out
