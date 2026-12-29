"""Multilingual & Tamil-first typography engine for BEGIN CUT.

Uses Pillow + HarfBuzz/raqm for authentic complex Indic text shaping and splits
text strictly by grapheme/akṣara clusters so Tamil vowel signs (உயிர்மெய்,
புள்ளி, கொம்பு) are NEVER broken during typewriter or kinetic animation.
"""

from __future__ import annotations

import os
import re
import unicodedata
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
INDIC_RE = re.compile(r"[\u0900-\u0DFF]")

# System Noto font candidates covering all 7 target languages cleanly
FONT_CANDIDATES: Dict[str, Dict[str, List[str]]] = {
    "ta": {
        "sans_bold": [
            "/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerifTamil-Bold.ttf",
        ],
        "sans_regular": [
            "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerifTamil-Regular.ttf",
        ],
        "serif_bold": [
            "/usr/share/fonts/truetype/noto/NotoSerifTamil-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf",
        ],
        "serif_regular": [
            "/usr/share/fonts/truetype/noto/NotoSerifTamil-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf",
        ],
    },
    "hi": {
        "sans_bold": ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"],
        "sans_regular": ["/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Regular.ttf"],
    },
    "te": {
        "sans_bold": ["/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf"],
        "sans_regular": ["/usr/share/fonts/truetype/noto/NotoSansTelugu-Regular.ttf"],
    },
    "ml": {
        "sans_bold": ["/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"],
        "sans_regular": ["/usr/share/fonts/truetype/noto/NotoSerifMalayalam-Regular.ttf"],
    },
    "kn": {
        "sans_bold": ["/usr/share/fonts/truetype/noto/NotoSansKannada-Bold.ttf"],
        "sans_regular": ["/usr/share/fonts/truetype/noto/NotoSansKannada-Regular.ttf"],
    },
    "en": {
        "sans_bold": [
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ],
        "sans_regular": [
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ],
        "serif_bold": [
            "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        ],
        "serif_regular": [
            "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ],
        "mono": [
            "/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ],
    },
}


def detect_script_lang(text: str) -> str:
    if TAMIL_RE.search(text or ""):
        return "ta"
    if re.search(r"[\u0900-\u097F]", text or ""):
        return "hi"
    if re.search(r"[\u0C00-\u0C7F]", text or ""):
        return "te"
    if re.search(r"[\u0D00-\u0D7F]", text or ""):
        return "ml"
    if re.search(r"[\u0C80-\u0CFF]", text or ""):
        return "kn"
    return "en"


def resolve_font_path(lang: str = "en", weight: str = "sans_bold") -> str:
    lang_map = FONT_CANDIDATES.get(lang, FONT_CANDIDATES["en"])
    candidates = list(lang_map.get(weight, [])) + list(lang_map.get("sans_bold", [])) + list(FONT_CANDIDATES["en"]["sans_bold"])
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"No suitable font found for lang={lang}, weight={weight}")


_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}


def load_font(text_or_lang: str, size: int, weight: str = "sans_bold") -> ImageFont.FreeTypeFont:
    lang = text_or_lang if text_or_lang in FONT_CANDIDATES else detect_script_lang(text_or_lang)
    path = resolve_font_path(lang, weight)
    key = (path, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, int(size))
    return _FONT_CACHE[key]


def split_graphemes(text: str) -> List[str]:
    """Split Unicode text into grapheme/akṣara clusters preserving Tamil ligatures.

    Never splits Tamil vowel signs (0BBE-0BCD, 0BD7), combining marks, ZWJ,
    or virama/pulli conjuncts (e.g. க்ஷ, ஸ்ரீ, கொ, கௌ stay intact).
    """
    if not text:
        return []
    text = unicodedata.normalize("NFC", text)
    clusters: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        cur = ch
        i += 1
        while i < n:
            nxt = text[i]
            cp = ord(nxt)
            cat = unicodedata.category(nxt)
            prev_cp = ord(cur[-1])
            # Attach combining marks, Indic matras, ZWJ/ZWNJ, variation selectors
            is_mark = cat in ("Mn", "Mc", "Cf") or (0x0BBE <= cp <= 0x0BD7) or (0x093E <= cp <= 0x094D)
            is_after_virama = prev_cp in (0x0BCD, 0x094D, 0x0C4D, 0x0D4D, 0x0CCD, 0x200D)
            if is_mark or is_after_virama:
                cur += nxt
                i += 1
            else:
                break
        clusters.append(cur)
    return clusters


def reveal_graphemes(text: str, progress: float) -> str:
    """Safely slice text by grapheme cluster fraction (0..1)."""
    clusters = split_graphemes(text)
    if not clusters:
        return ""
    k = max(0, min(len(clusters), int(round(progress * len(clusters)))))
    return "".join(clusters[:k])


def _split_script_runs(text: str, default_lang: str = "en") -> List[Tuple[str, str]]:
    """Split mixed Indic + Latin text into contiguous script runs so zero tofu boxes render."""
    if not text:
        return []
    runs: List[Tuple[str, str]] = []
    cur_lang = ""
    buf: List[str] = []
    for ch in text:
        cp = ord(ch)
        if 0x0B80 <= cp <= 0x0BFF:
            ch_lang = "ta"
        elif 0x0900 <= cp <= 0x097F:
            ch_lang = "hi"
        elif 0x0C00 <= cp <= 0x0C7F:
            ch_lang = "te"
        elif 0x0D00 <= cp <= 0x0D7F:
            ch_lang = "ml"
        elif 0x0C80 <= cp <= 0x0CFF:
            ch_lang = "kn"
        elif ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            ch_lang = "en"
        else:
            # Keep spaces/digits/punctuation glued to the active run for natural spacing
            ch_lang = cur_lang or default_lang
        if ch_lang != cur_lang and buf:
            runs.append((cur_lang, "".join(buf)))
            buf = [ch]
            cur_lang = ch_lang
        else:
            if not cur_lang:
                cur_lang = ch_lang
            buf.append(ch)
    if buf:
        runs.append((cur_lang, "".join(buf)))
    return runs


def _measure_mixed(draw: ImageDraw.ImageDraw, text: str, base_font: ImageFont.FreeTypeFont, weight: str = "sans_bold") -> float:
    size = getattr(base_font, "size", 32)
    def_lang = "ta" if "Tamil" in (getattr(base_font, "path", "") or "") else "en"
    total = 0.0
    for rlang, rtxt in _split_script_runs(text, def_lang):
        rf = base_font if rlang == def_lang else load_font(rlang, size, weight)
        total += float(draw.textlength(rtxt, font=rf, features=["kern", "liga"]))
    return total


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
    """Word-wrap mixed Unicode text safely using HarfBuzz-shaped run widths."""
    if not text:
        return []
    lines: List[str] = []
    for para in text.splitlines() or [""]:
        words = para.split(" ")
        cur = ""
        for w in words:
            cand = w if not cur else f"{cur} {w}"
            w_px = _measure_mixed(draw, cand, font)
            if w_px <= max_width or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def _draw_mixed_line(
    d: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    base_font: ImageFont.FreeTypeFont,
    fill: Tuple[int, ...],
    stroke_width: int = 0,
    stroke_fill: Optional[Tuple[int, ...]] = None,
    weight: str = "sans_bold",
) -> float:
    feats = ["kern", "liga"]
    size = getattr(base_font, "size", 32)
    def_lang = "ta" if "Tamil" in (getattr(base_font, "path", "") or "") else "en"
    cx = x
    for rlang, rtxt in _split_script_runs(text, def_lang):
        rf = base_font if rlang == def_lang else load_font(rlang, size, weight)
        d.text(
            (cx, y), rtxt, font=rf, fill=fill,
            stroke_width=stroke_width, stroke_fill=stroke_fill if stroke_width else None,
            features=feats,
        )
        cx += float(d.textlength(rtxt, font=rf, features=feats))
    return cx


def draw_shaped_text(
    img: Image.Image,
    xy: Tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, ...] = (245, 240, 228),
    anchor: Optional[str] = None,
    shadow_offset: Tuple[int, int] = (0, 0),
    shadow_color: Tuple[int, ...] = (0, 0, 0, 180),
    stroke_width: int = 0,
    stroke_fill: Tuple[int, ...] = (0, 0, 0),
    glow_color: Optional[Tuple[int, int, int]] = None,
    glow_radius: int = 0,
    opacity: float = 1.0,
) -> Tuple[int, int, int, int]:
    """Draw mixed-script HarfBuzz-shaped text (zero tofu boxes for Tamil+English)."""
    if not text or opacity <= 0.01:
        return (0, 0, 0, 0)
    alpha_scale = max(0.0, min(1.0, float(opacity)))
    probe = ImageDraw.Draw(img)
    total_w = _measure_mixed(probe, text, font)
    f_sz = getattr(font, "size", 32)
    tx, ty = float(xy[0]), float(xy[1])
    if anchor:
        if "m" == anchor[0]:
            tx -= total_w * 0.5
        elif "r" == anchor[0]:
            tx -= total_w
        if len(anchor) > 1:
            if anchor[1] == "m":
                ty -= f_sz * 0.55
            elif anchor[1] == "b":
                ty -= f_sz

    rgba_fill = (*fill[:3], int((fill[3] if len(fill) > 3 else 255) * alpha_scale))

    if glow_color and glow_radius > 0:
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        _draw_mixed_line(od, tx, ty, text, font, (*glow_color[:3], int(190 * alpha_scale)))
        overlay = overlay.filter(ImageFilter.GaussianBlur(radius=glow_radius))
        if img.mode != "RGBA":
            base = img.convert("RGBA")
            base.alpha_composite(overlay)
            img.paste(base.convert(img.mode))
        else:
            img.alpha_composite(overlay)

    if alpha_scale < 0.99 or img.mode == "RGBA":
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        if shadow_offset != (0, 0):
            sc = (*shadow_color[:3], int((shadow_color[3] if len(shadow_color) > 3 else 180) * alpha_scale))
            _draw_mixed_line(ld, tx + shadow_offset[0], ty + shadow_offset[1], text, font, sc)
        _draw_mixed_line(
            ld, tx, ty, text, font, rgba_fill,
            stroke_width=stroke_width,
            stroke_fill=(*stroke_fill[:3], int(255 * alpha_scale)) if stroke_width else None,
        )
        if img.mode != "RGBA":
            base = img.convert("RGBA")
            base.alpha_composite(layer)
            img.paste(base.convert(img.mode))
        else:
            img.alpha_composite(layer)
        return (int(tx), int(ty), int(tx + total_w), int(ty + f_sz * 1.25))

    d = ImageDraw.Draw(img)
    if shadow_offset != (0, 0):
        _draw_mixed_line(d, tx + shadow_offset[0], ty + shadow_offset[1], text, font, shadow_color[:3])
    _draw_mixed_line(d, tx, ty, text, font, fill[:3], stroke_width=stroke_width, stroke_fill=stroke_fill[:3] if stroke_width else None)
    return (int(tx), int(ty), int(tx + total_w), int(ty + f_sz * 1.25))


def draw_subtitle_bar(
    img: Image.Image,
    text: str,
    progress_word_idx: int = -1,
    lang: Optional[str] = None,
    translation: str = "",
    accent_color: Tuple[int, int, int] = (245, 200, 66),
    text_color: Tuple[int, int, int] = (248, 244, 232),
    font_size: Optional[int] = None,
    bottom_margin: Optional[int] = None,
) -> None:
    """Render crisp, mixed-script wrapped subtitle with optional karaoke highlight."""
    if not text:
        return
    w, h = img.size
    det_lang = lang or detect_script_lang(text)
    f_size = font_size or max(20, int(min(w, h) * (0.036 if det_lang == "ta" else 0.040)))
    font = load_font(det_lang, f_size, "sans_bold")
    probe = ImageDraw.Draw(img)
    max_w = int(w * 0.84)
    lines = wrap_text(probe, text, font, max_w)[:3]
    if not lines:
        return
    line_h = int(f_size * 1.44)
    trans_font = load_font("en", max(15, int(f_size * 0.66)), "sans_regular") if translation else None
    total_h = len(lines) * line_h + (int(f_size * 0.95) if translation else 0)
    margin = bottom_margin if bottom_margin is not None else int(h * 0.085)
    box_top = h - margin - total_h - 14
    box_bot = h - margin + 12

    max_line_w = max(_measure_mixed(probe, ln, font) for ln in lines)
    if translation and trans_font:
        max_line_w = max(max_line_w, _measure_mixed(probe, translation, trans_font, weight="sans_regular"))
    pad_x = 28
    x0 = max(20, int((w - max_line_w) * 0.5) - pad_x)
    x1 = min(w - 20, int((w + max_line_w) * 0.5) + pad_x)

    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle([x0, box_top, x1, box_bot], radius=16, fill=(10, 10, 14, 210), outline=(*accent_color, 130), width=2)
    if img.mode != "RGBA":
        base = img.convert("RGBA")
        base.alpha_composite(overlay)
        img.paste(base.convert(img.mode))
    else:
        img.alpha_composite(overlay)

    y = box_top + 12
    word_cursor = 0
    for ln in lines:
        words = ln.split(" ")
        if progress_word_idx >= 0 and len(words) > 1:
            lw = _measure_mixed(probe, ln, font)
            cx = (w - lw) * 0.5
            for wi, word in enumerate(words):
                seg = word + (" " if wi < len(words) - 1 else "")
                col = accent_color if word_cursor == progress_word_idx else text_color
                draw_shaped_text(img, (cx, y), seg, font=font, fill=col, shadow_offset=(2, 2))
                cx += _measure_mixed(probe, seg, font)
                word_cursor += 1
        else:
            draw_shaped_text(img, (w * 0.5, y), ln, font=font, fill=text_color, anchor="ma", shadow_offset=(2, 2))
            word_cursor += len(words)
        y += line_h
    if translation and trans_font:
        draw_shaped_text(img, (w * 0.5, y - 2), translation, font=trans_font, fill=(220, 215, 200), anchor="ma")
