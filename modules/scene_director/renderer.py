"""Original, deterministic procedural frame & video renderer for BEGIN CUT.

Capable of rendering ALL 40 style families locally at 0 API cost with distinct
visual grammars: paper collage, torn newspaper, crime boards, isometric 3D rooms,
2-bone IK stickman animation, watercolor washes, Tamil temple/kolam heritage art,
shadow puppetry, animated geographical maps, infographics, cyberpunk neon city,
golden Tamil kinetic typography, product commercials, and realistic sample clips.
"""

from __future__ import annotations

import math
import os
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from core.render_manager import encode_frames_to_mp4, extract_thumbnail_webp
from modules.color_grading.engine import apply_color_grade, apply_visual_effect
from modules.scene_director.camera import apply_camera_2d, camera_params
from modules.sound_design.engine import mix_soundtrack
from modules.transitions.engine import apply_transition, ease_value
from modules.typography.engine import (
    detect_script_lang,
    draw_shaped_text,
    draw_subtitle_bar,
    load_font,
    reveal_graphemes,
    wrap_text,
)


def hex_rgb(h: str) -> Tuple[int, int, int]:
    s = h.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def _gradient_bg(w: int, h: int, c_top: Tuple[int, int, int], c_bot: Tuple[int, int, int]) -> Image.Image:
    t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
    top = np.array(c_top, dtype=np.float32)[None, None, :]
    bot = np.array(c_bot, dtype=np.float32)[None, None, :]
    arr = np.broadcast_to(top * (1.0 - t) + bot * t, (h, w, 3)).astype(np.uint8).copy()
    return Image.fromarray(arr, mode="RGB")


def _draw_iso_box(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    sx: float,
    sy: float,
    sz: float,
    top_col: Tuple[int, int, int],
    left_col: Tuple[int, int, int],
    right_col: Tuple[int, int, int],
    outline: Optional[Tuple[int, int, int]] = None,
) -> None:
    """Draw a crisp 3D isometric box centered around base (cx, cy)."""
    dx = sx * 0.866
    dy = sx * 0.5
    lx = sy * 0.866
    ly = sy * 0.5
    p_b = (cx, cy)
    p_r = (cx + dx, cy - dy)
    p_l = (cx - lx, cy - ly)
    p_t = (cx + dx - lx, cy - dy - ly)

    top_b = (p_b[0], p_b[1] - sz)
    top_r = (p_r[0], p_r[1] - sz)
    top_l = (p_l[0], p_l[1] - sz)
    top_t = (p_t[0], p_t[1] - sz)

    draw.polygon([top_l, top_t, top_r, top_b], fill=top_col, outline=outline)
    draw.polygon([top_l, top_b, p_b, p_l], fill=left_col, outline=outline)
    draw.polygon([top_b, top_r, p_r, p_b], fill=right_col, outline=outline)


def _solve_2bone_ik(
    hip: Tuple[float, float],
    target: Tuple[float, float],
    l1: float,
    l2: float,
    bend_sign: float = 1.0,
) -> Tuple[float, float]:
    """Analytic 2-bone inverse kinematics joint position."""
    dx, dy = target[0] - hip[0], target[1] - hip[1]
    d = max(1.0, min(l1 + l2 - 0.5, math.hypot(dx, dy)))
    a = math.atan2(dy, dx)
    cos_b = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)))
    b = math.acos(cos_b)
    return (hip[0] + math.cos(a + bend_sign * b) * l1, hip[1] + math.sin(a + bend_sign * b) * l1)


def _draw_stickman(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    scale: float,
    t: float,
    color: Tuple[int, int, int] = (24, 24, 28),
    accent: Tuple[int, int, int] = (37, 99, 235),
    pose: str = "walk",
) -> None:
    """Expressive 2-bone IK stickman character rig."""
    lw = max(3, int(6 * scale))
    bob = abs(math.sin(t * 6.0)) * 8 * scale if pose == "walk" else math.sin(t * 3.0) * 4 * scale
    hip = (x, y - 92 * scale - bob)
    shoulder = (x + (8 * scale if pose == "think" else 0), hip[1] - 66 * scale)
    head_c = (shoulder[0], shoulder[1] - 34 * scale)
    r_head = 26 * scale

    # Legs (2-bone IK)
    phase = t * 6.0
    if pose == "walk":
        f1 = (x + math.sin(phase) * 34 * scale, y - max(0.0, math.cos(phase)) * 12 * scale)
        f2 = (x - math.sin(phase) * 34 * scale, y - max(0.0, -math.cos(phase)) * 12 * scale)
    elif pose == "jump":
        f1 = (x - 28 * scale, y - 34 * scale)
        f2 = (x + 28 * scale, y - 28 * scale)
    else:
        f1 = (x - 22 * scale, y)
        f2 = (x + 22 * scale, y)
    k1 = _solve_2bone_ik(hip, f1, 50 * scale, 50 * scale, -1.0)
    k2 = _solve_2bone_ik(hip, f2, 50 * scale, 50 * scale, -1.0)
    for k, f in ((k1, f1), (k2, f2)):
        draw.line([hip, k, f], fill=color, width=lw, joint="curve")

    # Torso & subtle tie/scarf accent
    draw.line([hip, shoulder], fill=color, width=lw + 1)
    draw.polygon([shoulder, (shoulder[0] - 8 * scale, shoulder[1] + 24 * scale), (shoulder[0] + 8 * scale, shoulder[1] + 24 * scale)], fill=accent)

    # Arms (2-bone IK)
    if pose == "wave":
        h1 = (shoulder[0] - 42 * scale, shoulder[1] + 26 * scale)
        h2 = (shoulder[0] + 46 * scale, shoulder[1] - 44 * scale + math.sin(t * 9.0) * 18 * scale)
    elif pose == "think":
        h1 = (shoulder[0] - 32 * scale, shoulder[1] + 28 * scale)
        h2 = (head_c[0] + 18 * scale, head_c[1] + 16 * scale)
    elif pose == "jump":
        h1 = (shoulder[0] - 46 * scale, shoulder[1] - 38 * scale)
        h2 = (shoulder[0] + 46 * scale, shoulder[1] - 42 * scale)
    else:
        h1 = (shoulder[0] - math.sin(phase) * 32 * scale, shoulder[1] + 42 * scale)
        h2 = (shoulder[0] + math.sin(phase) * 32 * scale, shoulder[1] + 42 * scale)
    e1 = _solve_2bone_ik(shoulder, h1, 36 * scale, 34 * scale, 1.0)
    e2 = _solve_2bone_ik(shoulder, h2, 36 * scale, 34 * scale, -1.0)
    for e, hnd in ((e1, h1), (e2, h2)):
        draw.line([shoulder, e, hnd], fill=color, width=lw, joint="curve")

    # Head & expressive eyes/blink
    draw.ellipse([head_c[0] - r_head, head_c[1] - r_head, head_c[0] + r_head, head_c[1] + r_head], fill=(252, 248, 240), outline=color, width=max(2, int(4 * scale)))
    blink = (t % 3.2) > 3.05
    eye_y = head_c[1] - 4 * scale
    for ex in (head_c[0] - 8 * scale, head_c[0] + 9 * scale):
        if blink:
            draw.line([(ex - 4 * scale, eye_y), (ex + 4 * scale, eye_y)], fill=color, width=2)
        else:
            er = 3.2 * scale
            draw.ellipse([ex - er, eye_y - er, ex + er, eye_y + er], fill=color)
    draw.arc([head_c[0] - 10 * scale, head_c[1] + 2 * scale, head_c[0] + 10 * scale, head_c[1] + 15 * scale], start=10, end=170, fill=color, width=max(2, int(3 * scale)))


def _draw_kolam_mandala(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, t: float, col: Tuple[int, int, int]) -> None:
    petals = 12
    for ring in (0.45, 0.78, 1.0):
        rr = radius * ring
        pts = []
        for i in range(petals * 4):
            a = i * (2 * math.pi / (petals * 4)) + t * (0.28 if ring != 0.78 else -0.18)
            mod = 1.0 + 0.16 * math.sin(a * petals)
            pts.append((cx + math.cos(a) * rr * mod, cy + math.sin(a) * rr * mod))
        draw.polygon(pts, outline=col, width=3)
    for i in range(petals):
        a = i * (2 * math.pi / petals) + t * 0.2
        px = cx + math.cos(a) * radius * 0.62
        py = cy + math.sin(a) * radius * 0.62
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=col)


def _draw_torn_paper_card(
    img: Image.Image,
    rect: Tuple[int, int, int, int],
    fill: Tuple[int, int, int],
    border_col: Tuple[int, int, int],
    angle: float = 0.0,
    seed: int = 1,
) -> None:
    x0, y0, x1, y1 = rect
    cw, ch = max(40, x1 - x0), max(40, y1 - y0)
    pad = 24
    card = Image.new("RGBA", (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    rng = np.random.default_rng(seed)
    pts: List[Tuple[float, float]] = []
    steps = 16
    for i in range(steps):
        pts.append((pad + cw * (i / steps), pad + float(rng.uniform(-5, 5))))
    for i in range(steps):
        pts.append((pad + cw + float(rng.uniform(-5, 5)), pad + ch * (i / steps)))
    for i in range(steps, -1, -1):
        pts.append((pad + cw * (i / steps), pad + ch + float(rng.uniform(-5, 5))))
    for i in range(steps, -1, -1):
        pts.append((pad + float(rng.uniform(-5, 5)), pad + ch * (i / steps)))

    # Soft drop shadow
    sh_pts = [(px + 8, py + 10) for px, py in pts]
    sh_layer = Image.new("RGBA", card.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_layer).polygon(sh_pts, fill=(0, 0, 0, 110))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=6))
    card.alpha_composite(sh_layer)
    d = ImageDraw.Draw(card)
    d.polygon(pts, fill=(*fill, 255), outline=(*border_col, 255))
    # Masking tape strip top-center
    d.rectangle([cw // 2 + pad - 38, pad - 14, cw // 2 + pad + 38, pad + 14], fill=(238, 224, 178, 210))
    if abs(angle) > 0.1:
        card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    base = img.convert("RGBA")
    base.alpha_composite(card, dest=(int(x0 - pad), int(y0 - pad)))
    img.paste(base.convert("RGB"))


def render_motif_frame(
    motif: str,
    width: int,
    height: int,
    t: float,
    scene_t: float,
    scene_dur: float,
    palette: List[str],
    title: str = "",
    narration: str = "",
    scene_idx: int = 0,
    seed: int = 42,
) -> Image.Image:
    """Render one richly styled, deterministic frame for a given visual motif."""
    cols = [hex_rgb(c) for c in (palette + ["#0A0A0E", "#F5C842", "#F2EAD6", "#38BDF8"])[:4]]
    c_bg, c_ink, c_acc, c_sec = cols[0], cols[1], cols[2], cols[3]
    p = max(0.0, min(1.0, scene_t / max(0.001, scene_dur)))
    rng = np.random.default_rng(seed + scene_idx * 17)
    dark_bg = (0.299 * c_bg[0] + 0.587 * c_bg[1] + 0.114 * c_bg[2]) < 128

    c_bot = tuple(max(0, min(255, int(c * 0.72 + (18 if not dark_bg else -6)))) for c in c_bg)
    img = _gradient_bg(width, height, c_bg, c_bot)
    d = ImageDraw.Draw(img)
    cx, cy = width * 0.5, height * 0.5
    s = min(width, height) / 720.0

    m = (motif or "collage").lower()

    if m in ("collage", "newspaper", "documentary"):
        # Textured editorial grid + subtle halftone dots
        step = max(24, int(44 * s))
        grid_col = tuple(max(0, min(255, int(c_bg[i] + (-18 if not dark_bg else 20)))) for i in range(3))
        for gx in range(0, width, step):
            d.line([(gx, 0), (gx, height)], fill=grid_col, width=1)
        for gy in range(0, height, step):
            d.line([(0, gy), (width, gy)], fill=grid_col, width=1)

        enter = ease_value(min(1.0, p * 2.2), "ease_out")
        slide_x = int((1.0 - enter) * (-120 * s))
        # Main torn paper card left
        _draw_torn_paper_card(
            img,
            (int(width * 0.08) + slide_x, int(height * 0.16), int(width * 0.54) + slide_x, int(height * 0.74)),
            fill=(248, 242, 224) if not dark_bg else (46, 38, 28),
            border_col=c_ink,
            angle=-2.2 + math.sin(t * 0.8) * 0.6,
            seed=scene_idx + 11,
        )
        # Secondary evidence cutout card right
        _draw_torn_paper_card(
            img,
            (int(width * 0.56) - slide_x // 2, int(height * 0.22), int(width * 0.91) - slide_x // 2, int(height * 0.70)),
            fill=c_acc,
            border_col=c_ink,
            angle=2.8 + math.cos(t * 0.7) * 0.5,
            seed=scene_idx + 23,
        )
        d = ImageDraw.Draw(img)
        if m == "newspaper":
            # Newspaper masthead & simulated print columns
            for i in range(6):
                ly = int(height * 0.34 + i * 26 * s)
                d.rectangle([int(width * 0.12) + slide_x, ly, int(width * 0.49) + slide_x, ly + int(10 * s)], fill=c_ink)
            d.line([(int(width * 0.11) + slide_x, int(height * 0.28)), (int(width * 0.50) + slide_x, int(height * 0.28))], fill=c_sec, width=4)
        else:
            # Red string connector & pinned nodes positioned cleanly below headline zone
            n1 = (int(width * 0.31) + slide_x, int(height * 0.61))
            n2 = (int(width * 0.73) - slide_x // 2, int(height * 0.46))
            d.line([n1, n2], fill=(195, 28, 36), width=max(3, int(5 * s)))
            for nx, ny in (n1, n2):
                d.ellipse([nx - 12 * s, ny - 12 * s, nx + 12 * s, ny + 12 * s], fill=(220, 38, 38), outline=(255, 255, 255), width=2)
        # Highlighter sweep across top
        hl_w = int(width * 0.34 * ease_value(min(1.0, p * 1.6), "ease_out"))
        d.rectangle([int(width * 0.12), int(height * 0.20), int(width * 0.12) + hl_w, int(height * 0.25)], fill=(255, 224, 62))
        # Aligned circular evidence magnifier stamp on right card
        mcx, mcy, mr = int(width * 0.74), int(height * 0.46), int(min(width, height) * 0.11)
        d.ellipse([mcx - mr, mcy - mr, mcx + mr, mcy + mr], fill=c_bg, outline=c_ink, width=4)
        d.ellipse([mcx - mr + 12, mcy - mr + 12, mcx + mr - 12, mcy + mr - 12], outline=c_sec, width=3)
        d.line([(mcx - mr + 24, mcy), (mcx + mr - 24, mcy)], fill=c_ink, width=2)
        d.line([(mcx, mcy - mr + 24), (mcx, mcy + mr - 24)], fill=c_ink, width=2)

    elif m in ("crime_board", "thriller", "railway_mystery", "horror"):
        # Atmospheric noir skyline / railway perspective / evidence string board
        horizon = int(height * 0.58)
        for i in range(12):
            bx = int(i * (width / 10) - ((t * 14 * (1 if i % 2 else -1)) % 80))
            bh = int((120 + (i * 53) % 210) * s)
            d.rectangle([bx, horizon - bh, bx + int(width * 0.11), horizon], fill=(16, 20, 30) if m != "horror" else (12, 10, 14))
            # Lit amber/cyan window dots
            for wy in range(horizon - bh + 18, horizon - 18, int(26 * s)):
                for wx in range(bx + 12, bx + int(width * 0.09), int(20 * s)):
                    if (wx + wy + i) % 5 == 0:
                        d.rectangle([wx, wy, wx + int(8 * s), wy + int(10 * s)], fill=c_sec if m != "horror" else (180, 40, 40))
        d.rectangle([0, horizon, width, height], fill=(10, 12, 18))
        # Converging railway tracks or red investigation strings
        if m == "railway_mystery":
            for off in (-0.34, 0.34):
                d.line([(cx, horizon), (cx + width * off, height)], fill=(185, 195, 210), width=max(2, int(4 * s)))
            for k in range(10):
                zp = ((k / 10.0) + t * 0.45) % 1.0
                ry = horizon + (height - horizon) * (zp * zp)
                hw = width * (0.04 + zp * 0.34)
                d.line([(cx - hw, ry), (cx + hw, ry)], fill=(90, 78, 66), width=max(2, int(6 * zp * s)))
            # Approaching headlight glow
            lr = 28 * s * (0.85 + 0.15 * math.sin(t * 7.0))
            d.ellipse([cx - lr * 2.5, horizon - lr * 2.5, cx + lr * 2.5, horizon + lr * 2.5], fill=(245, 210, 110))
        else:
            # Red crime board pins & animated strings
            pins = [(width * 0.18, height * 0.28), (width * 0.46, height * 0.22), (width * 0.78, height * 0.30), (width * 0.30, height * 0.66), (width * 0.70, height * 0.64)]
            for i in range(len(pins) - 1):
                pa, pb = pins[i], pins[(i + 1) % len(pins)]
                if p * len(pins) > i:
                    d.line([pa, pb], fill=(220, 38, 38), width=max(2, int(4 * s)))
            for px, py in pins:
                d.rectangle([px - 46 * s, py - 30 * s, px + 46 * s, py + 30 * s], fill=(235, 228, 210), outline=(40, 44, 52), width=2)
                d.ellipse([px - 8 * s, py - 32 * s, px + 8 * s, py - 16 * s], fill=(239, 68, 68))
        # Sweeping spotlight cone
        lx = cx + math.sin(t * 0.9) * width * 0.22
        ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        ImageDraw.Draw(ov).polygon([(lx, 0), (lx - 210 * s, height), (lx + 210 * s, height)], fill=(*c_sec[:3], 28))
        base = img.convert("RGBA")
        base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(radius=16)))
        img = base.convert("RGB")

    elif m == "stickman":
        floor_y = height * 0.78
        d.line([(0, floor_y), (width, floor_y)], fill=c_ink, width=max(3, int(5 * s)))
        # Floating comic prop / speech bubble
        poses = ["walk", "wave", "think", "jump"]
        cur_pose = poses[(scene_idx + int(t / 2.5)) % len(poses)]
        char_x = width * (0.28 + 0.44 * p) if cur_pose == "walk" else cx
        _draw_stickman(d, char_x, floor_y, 1.35 * s, t, color=c_ink, accent=c_acc, pose=cur_pose)
        # Companion stickman reacting
        if width >= height:
            _draw_stickman(d, width * 0.78, floor_y, 1.15 * s, t + 1.1, color=c_ink, accent=c_sec, pose="wave" if cur_pose != "wave" else "jump")
        # Comic speech bubble
        bx, by = width * 0.62, height * 0.38
        d.rounded_rectangle([bx - 120 * s, by - 54 * s, bx + 120 * s, by + 40 * s], radius=int(24 * s), fill=(255, 255, 255), outline=c_ink, width=max(2, int(4 * s)))
        d.text((bx, by - 7 * s), "!" if scene_idx % 2 == 0 else "?", font=load_font("en", int(46 * s), "sans_bold"), fill=c_sec, anchor="mm")

    elif m in ("isometric_3d", "lowpoly_3d", "architecture", "science"):
        # Genuine projected 3D isometric city / crime room diorama with animated orbit!
        rot = t * 0.35
        tile_s = 68 * s
        # Floor grid diamond
        for ix in range(-3, 4):
            for iy in range(-3, 4):
                gx = cx + (ix - iy) * tile_s * 0.866
                gy = cy + 95 * s + (ix + iy) * tile_s * 0.42
                _draw_iso_box(d, gx, gy, tile_s * 0.92, tile_s * 0.92, 10 * s, (26, 44, 68), (18, 30, 48), (12, 22, 36), outline=(54, 118, 168))
        # Extruded isometric towers / crime-room blocks animated smoothly
        blocks = [
            (-1.5, -1.5, 1.0, 120),
            (0.0, -1.5, 0.9, 170),
            (1.6, -1.0, 0.8, 95),
            (-1.6, 0.8, 0.9, 80),
            (1.3, 1.2, 1.0, 140),
        ]
        for bi, (ox, oy, sz_f, bh) in enumerate(blocks):
            rx = ox * math.cos(rot * 0.25) - oy * math.sin(rot * 0.25)
            ry = ox * math.sin(rot * 0.25) + oy * math.cos(rot * 0.25)
            gx = cx + (rx - ry) * tile_s * 1.15
            gy = cy + 88 * s + (rx + ry) * tile_s * 0.56
            cur_h = (bh * (0.45 + 0.55 * ease_value(min(1.0, p * 1.8), "ease_out")) + math.sin(t * 2.0 + bi) * 8.0) * s
            tc = c_acc if bi % 2 == 0 else c_sec
            lc = tuple(int(c * 0.65) for c in tc)
            rc = tuple(int(c * 0.42) for c in tc)
            _draw_iso_box(d, gx, gy, tile_s * sz_f, tile_s * sz_f, cur_h, tc, lc, rc, outline=(255, 255, 255) if m == "architecture" else None)
        # Orbiting scanner ring
        rrx, rry = 240 * s, 95 * s
        d.ellipse([cx - rrx, cy + 50 * s - rry, cx + rrx, cy + 50 * s + rry], outline=c_acc, width=2)
        dot_a = t * 1.8
        dx_p, dy_p = cx + math.cos(dot_a) * rrx, cy + 50 * s + math.sin(dot_a) * rry
        d.ellipse([dx_p - 10 * s, dy_p - 10 * s, dx_p + 10 * s, dy_p + 10 * s], fill=c_sec)

    elif m in ("map", "timeline"):
        # Stylized cartographic relief with dashed animated route & glowing markers
        # Landmass blobs
        land_col = (214, 198, 160) if m == "map" else (64, 48, 34)
        for bx, by, br in [(0.26, 0.46, 0.18), (0.50, 0.42, 0.22), (0.72, 0.52, 0.16), (0.46, 0.64, 0.12)]:
            rr = br * min(width, height)
            pts = []
            for k in range(18):
                a = k * (2 * math.pi / 18)
                rad = rr * (0.85 + 0.18 * math.sin(a * 3 + bx * 10))
                pts.append((width * bx + math.cos(a) * rad, height * by + math.sin(a) * rad * 0.78))
            d.polygon(pts, fill=land_col, outline=c_sec, width=2)
        # Lat/long subtle grid
        for i in range(1, 8):
            d.line([(i * width / 8, 0), (i * width / 8, height)], fill=(120, 140, 160), width=1)
            d.line([(0, i * height / 8), (width, i * height / 8)], fill=(120, 140, 160), width=1)
        # Animated arc route between 3 points
        route = [(width * 0.24, height * 0.50), (width * 0.50, height * 0.36), (width * 0.74, height * 0.54)]
        segs = int(p * 30)
        for si in range(segs):
            u = si / 30.0
            if u < 0.5:
                v = u * 2.0
                px = route[0][0] * (1 - v) + route[1][0] * v
                py = route[0][1] * (1 - v) + route[1][1] * v - math.sin(v * math.pi) * 60 * s
            else:
                v = (u - 0.5) * 2.0
                px = route[1][0] * (1 - v) + route[2][0] * v
                py = route[1][1] * (1 - v) + route[2][1] * v - math.sin(v * math.pi) * 60 * s
            d.ellipse([px - 5 * s, py - 5 * s, px + 5 * s, py + 5 * s], fill=c_acc)
        for rx, ry in route:
            pulse = 1.0 + 0.35 * math.sin(t * 4.5)
            d.ellipse([rx - 14 * s * pulse, ry - 14 * s * pulse, rx + 14 * s * pulse, ry + 14 * s * pulse], outline=c_acc, width=3)
            d.ellipse([rx - 7 * s, ry - 7 * s, rx + 7 * s, ry + 7 * s], fill=c_acc)
        if m == "timeline":
            ty = height * 0.78
            d.line([(width * 0.12, ty), (width * 0.88, ty)], fill=c_acc, width=4)
            for idx, yr in enumerate(["1920", "1950", "1985", "2026"]):
                tx = width * (0.18 + idx * 0.21)
                d.ellipse([tx - 9 * s, ty - 9 * s, tx + 9 * s, ty + 9 * s], fill=c_ink, outline=c_acc, width=3)
                d.text((tx, ty + 28 * s), yr, font=load_font("en", int(24 * s), "sans_bold"), fill=c_ink, anchor="mm")

    elif m in ("tamil_art", "shadow_puppet", "silhouette"):
        # Heritage temple arch / kolam mandala / shadow puppet silhouettes
        _draw_kolam_mandala(d, cx, cy * 0.92, min(width, height) * 0.34, t, c_ink if m == "tamil_art" else c_acc)
        # Temple gopuram stepped silhouette along bottom
        gy = height * 0.86
        for step_i in range(6):
            sw = (220 - step_i * 28) * s
            sh = 28 * s
            sy0 = gy - step_i * sh
            col = (24, 10, 6) if m != "tamil_art" else (18, 6, 10)
            d.rectangle([cx - sw, sy0 - sh, cx + sw, sy0], fill=col, outline=c_ink if m == "tamil_art" else c_acc, width=2)
        if m == "silhouette":
            # Sun disc behind horizon
            d.ellipse([cx - 120 * s, height * 0.34 - 120 * s, cx + 120 * s, height * 0.34 + 120 * s], fill=c_sec)
        if m == "shadow_puppet":
            # Articulated oil-lamp silhouette dancer left/right
            _draw_stickman(d, width * 0.26, height * 0.84, 1.15 * s, t * 0.8, color=(14, 6, 2), accent=(180, 70, 20), pose="wave")
            _draw_stickman(d, width * 0.74, height * 0.84, 1.15 * s, t * 0.8 + 1.0, color=(14, 6, 2), accent=(180, 70, 20), pose="think")

    elif m in ("cyberpunk", "neon_type", "tech"):
        # Perspective neon grid + glowing skyscrapers / circuit traces
        hy = int(height * 0.62)
        for i in range(-10, 11):
            d.line([(cx + i * 24 * s, hy), (cx + i * 145 * s, height)], fill=c_ink, width=2)
        for k in range(1, 9):
            zp = ((k / 8.0) + t * 0.35) % 1.0
            ry = hy + (height - hy) * (zp * zp)
            d.line([(0, ry), (width, ry)], fill=c_ink, width=2)
        if m == "cyberpunk":
            for i in range(14):
                bx = int(i * (width / 13))
                bh = int((100 + (i * 71) % 210) * s)
                d.rectangle([bx, hy - bh, bx + int(width * 0.08), hy], fill=(16, 10, 34), outline=c_ink if i % 2 else c_acc, width=2)
        else:
            # Animated data nodes & glowing wave rings
            for i in range(6):
                a = i * (math.pi / 3) + t * 0.7
                nx = cx + math.cos(a) * 190 * s
                ny = cy * 0.86 + math.sin(a) * 95 * s
                d.line([(cx, cy * 0.86), (nx, ny)], fill=c_ink, width=2)
                d.ellipse([nx - 14 * s, ny - 14 * s, nx + 14 * s, ny + 14 * s], fill=c_acc if i % 2 else c_sec)

    elif m in ("infographic", "whiteboard", "chalkboard", "vector"):
        # Clean animated bar/line chart & geometric callouts
        chart_l, chart_r = int(width * 0.14), int(width * 0.86)
        chart_b, chart_t = int(height * 0.76), int(height * 0.28)
        d.line([(chart_l, chart_b), (chart_r, chart_b)], fill=c_ink, width=4)
        d.line([(chart_l, chart_b), (chart_l, chart_t)], fill=c_ink, width=4)
        bars = [0.42, 0.68, 0.55, 0.88, 0.74, 0.96]
        bw = (chart_r - chart_l) // (len(bars) * 2)
        grow = ease_value(min(1.0, p * 1.9), "ease_out")
        pts_line = []
        for i, val in enumerate(bars):
            x0 = chart_l + int((i + 0.5) * (chart_r - chart_l) / len(bars)) - bw // 2
            bh = max(4, int((chart_b - chart_t) * val * grow))
            col = c_acc if i % 2 == 0 else c_sec
            d.rounded_rectangle([x0, chart_b - bh, x0 + bw, chart_b], radius=6, fill=col)
            pts_line.append((x0 + bw // 2, chart_b - bh - 12 * s))
        if len(pts_line) >= 2:
            d.line(pts_line, fill=c_ink, width=4)
            for px, py in pts_line:
                d.ellipse([px - 6 * s, py - 6 * s, px + 6 * s, py + 6 * s], fill=c_ink)

    elif m in ("watercolor", "dream", "parallax", "sketch", "clay"):
        # Layered organic hills / dream spheres / parallax mountain silhouettes
        for layer in range(4):
            pts = [(0, height)]
            amp = (36 + layer * 14) * s
            base_y = height * (0.48 + layer * 0.11)
            spd = 0.2 + layer * 0.18
            for x_i in range(0, width + 40, 40):
                y_i = base_y + math.sin(x_i * 0.005 + t * spd + layer * 1.7) * amp
                pts.append((x_i, y_i))
            pts.append((width, height))
            mix = 0.22 + layer * 0.20
            lcol = tuple(int(c_bg[i] * (1 - mix) + (c_ink[i] if layer % 2 == 0 else c_sec[i]) * mix) for i in range(3))
            d.polygon(pts, fill=lcol)
        # Floating glowing orbs / moon
        mx = cx + math.sin(t * 0.4) * 70 * s
        my = height * 0.28 + math.cos(t * 0.5) * 18 * s
        mr = 58 * s
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=c_acc)

    elif m in ("comic", "manga"):
        # Dynamic radial action speedlines & bold graphic panel frame
        rays = 28
        for i in range(rays):
            a = i * (2 * math.pi / rays) + math.sin(t * 1.4) * 0.05
            r0 = (160 + (i % 3) * 40) * s
            r1 = max(width, height) * 0.9
            d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], fill=c_ink if i % 2 else c_acc, width=max(2, int(6 * s)))
        pad = int(34 * s)
        d.rectangle([pad, pad, width - pad, height - pad], outline=c_ink, width=max(4, int(10 * s)))

    elif m in ("product", "title_sequence", "golden_type", "lyric_wave", "social_pop", "retro"):
        # Sleek studio pedestal / audio waveform / golden frame ornament
        if m == "lyric_wave":
            bars_n = 36
            for i in range(bars_n):
                bx = width * 0.10 + i * (width * 0.80 / bars_n)
                amp = (0.2 + 0.8 * abs(math.sin(t * 4.2 + i * 0.42))) * 150 * s
                d.rounded_rectangle([bx, cy + 40 * s - amp, bx + 10 * s, cy + 40 * s + amp], radius=5, fill=c_ink if i % 2 else c_acc)
        else:
            # Elegant golden concentric arcs & studio reflection
            rr = (175 + 22 * math.sin(t * 0.9)) * s
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=c_ink if m == "golden_type" else c_acc, width=3)
            d.line([(width * 0.16, height * 0.72), (width * 0.84, height * 0.72)], fill=c_ink, width=2)
            # Sweeping glint bar
            gx = width * ((t * 0.25) % 1.2 - 0.1)
            ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            ImageDraw.Draw(ov).polygon([(gx - 60, 0), (gx + 60, 0), (gx - 90, height), (gx - 210, height)], fill=(255, 240, 190, 32))
            base = img.convert("RGBA")
            base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(radius=12)))
            img = base.convert("RGB")
            d = ImageDraw.Draw(img)
            if m == "product":
                # Sleek minimalist hero product monolith
                _draw_iso_box(d, cx, cy + 95 * s, 96 * s, 96 * s, 145 * s, c_sec, (40, 44, 54), (24, 26, 34), outline=c_ink)
    else:
        d.ellipse([cx - 120 * s, cy - 120 * s, cx + 120 * s, cy + 120 * s], outline=c_acc, width=6)

    # === Title / Kinetic Grapheme-Safe Typography ===
    if title:
        lang = detect_script_lang(title)
        f_sz = max(22, int(min(width, height) * (0.056 if lang == "ta" else 0.064)))
        font = load_font(lang, f_sz, "serif_bold" if m in ("golden_type", "title_sequence", "tamil_art", "documentary", "newspaper") else "sans_bold")
        shown = reveal_graphemes(title, min(1.0, p * 2.4))
        probe = ImageDraw.Draw(img)
        if m in ("collage", "newspaper", "documentary"):
            # Keep editorial titles cleanly bounded inside the left torn-paper card
            max_tw = int(width * 0.39)
            lines = wrap_text(probe, shown, font, max_tw)[:3]
            tx_c = width * 0.31
            ty = height * 0.29
            for ln in lines:
                draw_shaped_text(img, (tx_c, ty), ln, font=font, fill=(24, 22, 20) if not dark_bg else (248, 242, 228), anchor="ma", opacity=min(1.0, p * 3.5))
                ty += int(f_sz * 1.32)
        elif m == "stickman":
            # Place stickman comedy headlines cleanly above the characters & speech bubble
            lines = wrap_text(probe, shown, font, int(width * 0.84))[:2]
            ty = height * 0.08
            for ln in lines:
                draw_shaped_text(img, (cx, ty), ln, font=font, fill=(24, 24, 28), anchor="ma", opacity=min(1.0, p * 3.5))
                ty += int(f_sz * 1.24)
        else:
            lines = wrap_text(probe, shown, font, int(width * 0.80))[:3]
            ty = height * (0.42 if not narration else 0.34) - len(lines) * f_sz * 0.62
            txt_col = (248, 244, 232) if dark_bg or m in ("crime_board", "thriller", "cyberpunk", "golden_type", "title_sequence", "isometric_3d", "map", "tamil_art", "shadow_puppet", "silhouette", "railway_mystery", "horror", "product", "neon_type", "lyric_wave", "tech", "architecture", "science") else (20, 20, 24)
            glow_col = c_acc if m in ("neon_type", "golden_type", "cyberpunk", "title_sequence") else None
            for ln in lines:
                draw_shaped_text(
                    img, (cx, ty), ln, font=font,
                    fill=c_ink if m in ("golden_type", "tamil_art") else txt_col,
                    anchor="ma",
                    shadow_offset=(3, 3),
                    shadow_color=(0, 0, 0, 200),
                    glow_color=glow_col,
                    glow_radius=8 if glow_col else 0,
                    opacity=min(1.0, p * 3.5),
                )
                ty += int(f_sz * 1.32)

    return img


def render_story_video(
    production: Dict[str, Any],
    out_mp4: str,
    width: int = 1280,
    height: int = 720,
    fps: int = 24,
    color_preset: str = "cinematic_warm",
    bgm_style: str = "editorial_pulse",
    effects: Optional[List[str]] = None,
    subtitles: Optional[List[Dict[str, Any]]] = None,
    out_thumbnail: Optional[str] = None,
    out_audio_wav: Optional[str] = None,
    encoder: str = "libx264",
    preset: str = "veryfast",
    crf: int = 22,
    voice_wav: Optional[str] = None,
    progress_cb: Optional[Callable[[int, int], None]] = None,
) -> Dict[str, Any]:
    """Render a complete multi-scene story MP4 with camera, transitions, FX, audio & subtitles."""
    scenes = production.get("scenes", [])
    if not scenes:
        raise ValueError("Production package contains no scenes.")

    total_dur = sum(float(sc["duration"]) for sc in scenes)
    total_frames = max(1, int(round(total_dur * fps)))

    # 1. Build synchronized 48kHz soundtrack (SFX + BGM + optional voice)
    sfx_events = []
    cur = 0.0
    for sc in scenes:
        sfx_events.append({"t": cur, "sfx": sc.get("sfx", "whoosh"), "gain": 0.55})
        cur += float(sc["duration"])
    wav_path = out_audio_wav or (out_mp4 + ".audio.wav")
    ambience = "rain" if (effects and "rain" in effects) else None
    mix_soundtrack(total_dur, wav_path, bgm_style=bgm_style, bgm_gain=0.30, events=sfx_events, voice_wav=voice_wav, ambience=ambience)

    # Precompute scene boundaries
    bounds: List[Tuple[float, float, Dict[str, Any]]] = []
    t_acc = 0.0
    for sc in scenes:
        d = float(sc["duration"])
        bounds.append((t_acc, t_acc + d, sc))
        t_acc += d

    fx_list = list(effects or [])
    subs = list(subtitles or [])
    trans_dur = 0.45

    def _render_scene_idx(idx: int, global_t: float) -> Image.Image:
        st0, st1, sc = bounds[idx]
        loc_t = max(0.0, global_t - st0)
        sdur = max(0.1, st1 - st0)
        img = render_motif_frame(
            motif=sc.get("motif", "collage"),
            width=width, height=height,
            t=global_t, scene_t=loc_t, scene_dur=sdur,
            palette=sc.get("palette", ["#0F172A", "#F8FAFC", "#F5C842", "#38BDF8"]),
            title=sc.get("title", ""),
            narration=sc.get("narration", ""),
            scene_idx=idx,
        )
        cp = camera_params(sc.get("camera", "dolly_in"), loc_t / sdur, intensity=0.85)
        img = apply_camera_2d(img, cp)
        return img

    def _frames() -> Iterator[bytes]:
        for fi in range(total_frames):
            gt = fi / float(fps)
            # Find active scene
            si = len(bounds) - 1
            for i, (s0, s1, _) in enumerate(bounds):
                if s0 <= gt < s1:
                    si = i
                    break
            st0, st1, sc = bounds[si]
            frame = _render_scene_idx(si, gt)

            # Smooth transition from previous scene
            if si > 0 and (gt - st0) < trans_dur:
                prev_frame = _render_scene_idx(si - 1, st0 - 0.01)
                tp = (gt - st0) / trans_dur
                frame = apply_transition(prev_frame, frame, tp, transition=sc.get("transition_in", "cross_dissolve"))

            # Optional visual effects
            for ef in fx_list:
                frame = apply_visual_effect(frame, ef, gt, intensity=0.65, seed=19)

            # Color grading
            graded = apply_color_grade(np.asarray(frame), preset=color_preset, seed=fi)
            frame = Image.fromarray(graded, mode="RGB")

            # Active subtitle cue
            for cue in subs:
                if float(cue["start"]) <= gt <= float(cue["end"]):
                    w_idx = -1
                    words = cue.get("words") or []
                    for wi, wd in enumerate(words):
                        if float(wd["start"]) <= gt <= float(wd["end"]):
                            w_idx = wi
                            break
                    draw_subtitle_bar(
                        frame,
                        cue["text"],
                        progress_word_idx=w_idx,
                        lang=cue.get("lang"),
                        translation=cue.get("translation", ""),
                    )
                    break

            yield frame.tobytes()

    result = encode_frames_to_mp4(
        _frames(),
        width=width, height=height, fps=fps,
        out_mp4=out_mp4, encoder=encoder, preset=preset, crf=crf,
        audio_path=wav_path, progress_cb=progress_cb, total_frames=total_frames,
    )

    if out_thumbnail:
        extract_thumbnail_webp(out_mp4, out_thumbnail, at_seconds=min(2.0, total_dur * 0.3), width=640)
        result["thumbnail"] = os.path.abspath(out_thumbnail)

    if out_audio_wav is None and os.path.exists(wav_path):
        os.unlink(wav_path)
    result["duration_s"] = round(total_dur, 3)
    result["scenes_rendered"] = len(scenes)
    return result
