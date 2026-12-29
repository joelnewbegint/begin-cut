"""Real local software-3D perspective renderer (zero external deps, CPU-friendly).

Projects genuine 3D triangulated meshes (`vertices`, `faces`) through a real 3D
look-at camera matrix with perspective division, backface culling, depth-sorting
(painter's algorithm), Lambert + rim lighting, ground grid shadows, articulated
3D skeletons, Newtonian domino physics, particle effects, and extruded golden
HarfBuzz Tamil typography — outputting real playable H.264/AAC MP4 videos!
"""

from __future__ import annotations

import math
import os
import subprocess
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from core.render_manager import encode_frames_to_mp4, extract_thumbnail_webp
from engines.physics import simulate_domino_chain, simulate_rigid_bodies
from modules.animation_3d.body_animation import sample_pose
from modules.animation_3d.environments import get_environment
from modules.animation_3d.modelling import generate_mesh
from modules.animation_3d.styles_3d import get_3d_style
from modules.typography.engine import draw_shaped_text, load_font


def _normalize(v: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-8 else v


def _hex_rgb(h: str) -> Tuple[int, int, int]:
    hs = h.lstrip("#")
    if len(hs) != 6:
        return (16, 22, 36)
    return (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))


def _camera_basis(cam_pos: np.ndarray, target: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    fwd = _normalize(target - cam_pos)
    up_w = np.array([0.0, 1.0, 0.0], dtype=np.float64)
    right = _normalize(np.cross(fwd, up_w))
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0], dtype=np.float64)
    up = np.cross(right, fwd)
    return right, up, fwd


def _transform_verts(verts: np.ndarray, pos: Tuple[float, float, float], rot_y: float = 0.0, rot_z: float = 0.0, scale: float = 1.0) -> np.ndarray:
    v = verts * scale
    if abs(rot_z) > 1e-5:
        c, s = math.cos(rot_z), math.sin(rot_z)
        x, y = v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c
        v = np.stack([x, y, v[:, 2]], axis=1)
    if abs(rot_y) > 1e-5:
        c, s = math.cos(rot_y), math.sin(rot_y)
        x, z = v[:, 0] * c + v[:, 2] * s, -v[:, 0] * s + v[:, 2] * c
        v = np.stack([x, v[:, 1], z], axis=1)
    return v + np.array(pos, dtype=np.float64)[None, :]


def _project_triangles(
    draw_list: List[Tuple[float, List[Tuple[float, float]], Tuple[int, int, int], Tuple[int, int, int]]],
    verts_w: np.ndarray,
    faces: List[Tuple[int, int, int]],
    base_color: Tuple[int, int, int],
    cam_pos: np.ndarray,
    right: np.ndarray,
    up: np.ndarray,
    fwd: np.ndarray,
    focal: float,
    cx: float,
    cy: float,
    light_dir: np.ndarray,
    ambient: float = 0.30,
    wire_color: Optional[Tuple[int, int, int]] = None,
) -> None:
    rel = verts_w - cam_pos[None, :]
    rx = rel @ right
    ry = rel @ up
    rz = rel @ fwd
    for a, b, c in faces:
        za, zb, zc = rz[a], rz[b], rz[c]
        if za < 0.25 or zb < 0.25 or zc < 0.25:
            continue
        p0, p1, p2 = verts_w[a], verts_w[b], verts_w[c]
        n = _normalize(np.cross(p1 - p0, p2 - p0))
        view_dir = _normalize(cam_pos - (p0 + p1 + p2) / 3.0)
        if float(np.dot(n, view_dir)) <= -0.15:
            continue
        diff = max(0.0, float(np.dot(n, light_dir)))
        rim = max(0.0, 1.0 - max(0.0, float(np.dot(n, view_dir)))) ** 2.4 * 0.32
        shade = min(1.35, ambient + diff * 0.78 + rim)
        col = (
            int(min(255, base_color[0] * shade)),
            int(min(255, base_color[1] * shade)),
            int(min(255, base_color[2] * shade)),
        )
        edge = wire_color or (max(0, col[0] - 18), max(0, col[1] - 18), max(0, col[2] - 18))
        pts = [
            (cx + (rx[a] / za) * focal, cy - (ry[a] / za) * focal),
            (cx + (rx[b] / zb) * focal, cy - (ry[b] / zb) * focal),
            (cx + (rx[c] / zc) * focal, cy - (ry[c] / zc) * focal),
        ]
        z_avg = float((za + zb + zc) / 3.0)
        draw_list.append((z_avg, pts, col, edge))


def _project_pt(p: Tuple[float, float, float], cam_pos: np.ndarray, right: np.ndarray, up: np.ndarray, fwd: np.ndarray, focal: float, cx: float, cy: float) -> Optional[Tuple[float, float, float]]:
    r = np.array(p, dtype=np.float64) - cam_pos
    z = float(np.dot(r, fwd))
    if z < 0.2:
        return None
    return (cx + (float(np.dot(r, right)) / z) * focal, cy - (float(np.dot(r, up)) / z) * focal, z)


def _draw_3d_skeleton(draw: ImageDraw.ImageDraw, action: str, t: float, offset: Tuple[float, float, float], cam_pos: np.ndarray, right: np.ndarray, up: np.ndarray, fwd: np.ndarray, focal: float, cx: float, cy: float, color: Tuple[int, int, int]) -> None:
    pose = sample_pose(action, t)
    def wp(name: str):
        p = pose[name]
        return (p[0] + offset[0], p[1] + offset[1], p[2] + offset[2])
    bones = [
        ("pelvis", "chest"), ("chest", "head"),
        ("shoulder_L", "shoulder_R"), ("shoulder_L", "hand_L"), ("shoulder_R", "hand_R"),
        ("hip_L", "hip_R"), ("hip_L", "knee_L"), ("knee_L", "foot_L"),
        ("hip_R", "knee_R"), ("knee_R", "foot_R"),
    ]
    for a, b in bones:
        pa = _project_pt(wp(a), cam_pos, right, up, fwd, focal, cx, cy)
        pb = _project_pt(wp(b), cam_pos, right, up, fwd, focal, cx, cy)
        if pa and pb:
            lw = max(4, int(14.0 / max(1.0, (pa[2] + pb[2]) * 0.16)))
            draw.line([(pa[0], pa[1]), (pb[0], pb[1])], fill=color, width=lw)
    hd = _project_pt(wp("head"), cam_pos, right, up, fwd, focal, cx, cy)
    if hd:
        r = max(8, int(92.0 / max(1.0, hd[2])))
        draw.ellipse([hd[0] - r, hd[1] - r, hd[0] + r, hd[1] + r], fill=color, outline=(255, 240, 200), width=2)


def render_3d_scene_mp4(
    scene_preset: str,
    out_mp4: str,
    width: int = 1280,
    height: int = 720,
    fps: int = 24,
    duration_s: float = 5.0,
    style_id: str = "stylized-cinematic-3d",
    title_text: str = "",
    tamil_3d_text: str = "",
    audio_path: Optional[str] = None,
    out_thumbnail: Optional[str] = None,
) -> Dict[str, Any]:
    """Render a genuine real-time software-3D MP4 demo for any BEGIN CUT 3D preset."""
    t0 = time.time()
    style = get_3d_style(style_id)
    bg_rgb = _hex_rgb(style["bg"])
    accent = _hex_rgb(style["accent"])
    env = get_environment("tamil_village_morning" if "village" in scene_preset else ("crime_investigation_room" if "crime" in scene_preset else "luxury_studio"))
    light_dir = _normalize(np.array(env["lighting_cfg"]["key_dir"], dtype=np.float64))
    ambient = float(env["lighting_cfg"]["ambient"])

    # Pre-build procedural meshes once
    house_m = generate_mesh("house_tiled_tamil")
    gop_m = generate_mesh("temple_gopuram")
    cube_m = generate_mesh("cube", size=1.0)
    perfume_m = generate_mesh("perfume_bottle")
    domino_m = generate_mesh("domino", size=1.0)
    dom_sim = simulate_domino_chain(count=10, spacing=0.72, duration_s=duration_s, fps=fps) if scene_preset == "physics_domino" else None
    n_frames = max(12, int(round(duration_s * fps)))
    focal = min(width, height) * 0.92
    cx, cy = width * 0.5, height * 0.54
    target = np.array([0.0, 1.0, 0.0], dtype=np.float64)

    def frame_gen():
        for fi in range(n_frames):
            t = fi / float(fps)
            p = fi / max(1.0, n_frames - 1)
            # Orbiting / dolly 3D camera rig
            ang = p * math.pi * 0.72 - 0.36
            if scene_preset in ("product_turntable", "tamil_lyrics_3d"):
                ang = p * math.pi * 1.6
            dist = 8.4 if scene_preset == "tamil_village" else (6.6 if scene_preset == "physics_domino" else 5.8)
            cam_y = 3.2 if scene_preset != "crime_isometric" else 4.6
            cam_pos = np.array([math.sin(ang) * dist, cam_y + math.sin(p * math.pi) * 0.5, math.cos(ang) * dist], dtype=np.float64)
            right, up, fwd = _camera_basis(cam_pos, target)

            # Vertical horizon sky gradient
            yy = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
            top_c = np.array([max(4, bg_rgb[0] - 8), max(4, bg_rgb[1] - 6), max(8, bg_rgb[2] + 6)], dtype=np.float32)
            bot_c = np.array([min(255, bg_rgb[0] + accent[0] // 8), min(255, bg_rgb[1] + accent[1] // 8), min(255, bg_rgb[2] + accent[2] // 8)], dtype=np.float32)
            sky = (top_c * (1.0 - yy[:, :, None]) + bot_c * yy[:, :, None]).astype(np.uint8)
            img = Image.fromarray(np.repeat(sky, width, axis=1))
            d = ImageDraw.Draw(img)

            # Ground perspective 3D grid
            for gi in range(-5, 6):
                a1 = _project_pt((gi * 1.2, 0.0, -6.0), cam_pos, right, up, fwd, focal, cx, cy)
                a2 = _project_pt((gi * 1.2, 0.0, 6.0), cam_pos, right, up, fwd, focal, cx, cy)
                b1 = _project_pt((-6.0, 0.0, gi * 1.2), cam_pos, right, up, fwd, focal, cx, cy)
                b2 = _project_pt((6.0, 0.0, gi * 1.2), cam_pos, right, up, fwd, focal, cx, cy)
                g_col = (min(255, bg_rgb[0] + 28), min(255, bg_rgb[1] + 34), min(255, bg_rgb[2] + 44))
                if a1 and a2:
                    d.line([(a1[0], a1[1]), (a2[0], a2[1])], fill=g_col, width=1)
                if b1 and b2:
                    d.line([(b1[0], b1[1]), (b2[0], b2[1])], fill=g_col, width=1)

            tri_list: List[Tuple[float, List[Tuple[float, float]], Tuple[int, int, int], Tuple[int, int, int]]] = []
            if scene_preset == "tamil_village":
                _project_triangles(tri_list, _transform_verts(np.asarray(house_m["vertices"]), (-1.8, 0.0, -0.6), rot_y=0.2, scale=0.85), house_m["faces"], (196, 152, 118), cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
                _project_triangles(tri_list, _transform_verts(np.asarray(gop_m["vertices"]), (2.4, 0.0, -1.8), rot_y=-0.3, scale=0.9), gop_m["faces"], (222, 182, 108), cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
            elif scene_preset == "crime_isometric":
                _project_triangles(tri_list, _transform_verts(np.asarray(cube_m["vertices"]), (-1.2, 0.0, 0.0), scale=1.4), cube_m["faces"], (58, 72, 98), cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
                _project_triangles(tri_list, _transform_verts(np.asarray(cube_m["vertices"]), (1.4, 0.0, -0.6), scale=0.9), cube_m["faces"], (198, 72, 72), cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
                _project_triangles(tri_list, _transform_verts(np.asarray(cube_m["vertices"]), (0.0, 0.0, -2.0), scale=2.2), cube_m["faces"], (42, 50, 66), cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
            elif scene_preset == "physics_domino" and dom_sim:
                for idx, tile in enumerate(dom_sim["tiles"]):
                    tilt_rad = math.radians(tile["frames"][min(fi, len(tile["frames"]) - 1)]["tilt_deg"])
                    c_tile = (245, 200, 66) if idx % 2 == 0 else (56, 189, 248)
                    _project_triangles(tri_list, _transform_verts(np.asarray(domino_m["vertices"]), (tile["x"], 0.0, 0.0), rot_z=-tilt_rad, scale=1.0), domino_m["faces"], c_tile, cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
            elif scene_preset == "product_turntable":
                _project_triangles(tri_list, _transform_verts(np.asarray(perfume_m["vertices"]), (0.0, 0.2, 0.0), rot_y=p * math.pi * 2.0, scale=1.18), perfume_m["faces"], accent, cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
                _project_triangles(tri_list, _transform_verts(np.asarray(cube_m["vertices"]), (0.0, -0.25, 0.0), scale=2.4), cube_m["faces"], (32, 34, 44), cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)
            else:
                _project_triangles(tri_list, _transform_verts(np.asarray(gop_m["vertices"]), (0.0, 0.0, -1.6), rot_y=p * 0.8, scale=0.8), gop_m["faces"], accent, cam_pos, right, up, fwd, focal, cx, cy, light_dir, ambient)

            # Painter's Z-sort (far -> near)
            tri_list.sort(key=lambda item: item[0], reverse=True)
            for _, pts, col, edge in tri_list:
                d.polygon(pts, fill=col, outline=edge)

            # Articulated 3D character actions where applicable
            if scene_preset in ("character_action", "tamil_village", "crime_isometric"):
                act = "walk" if scene_preset == "tamil_village" else ("wave" if scene_preset == "character_action" else "talk")
                _draw_3d_skeleton(d, act, t, (0.0, 0.0, 1.2) if scene_preset != "character_action" else (0.0, 0.0, 0.0), cam_pos, right, up, fwd, focal, cx, cy, accent)
                if scene_preset == "tamil_village":
                    _draw_3d_skeleton(d, "happy", t + 0.6, (0.95, 0.0, 1.0), cam_pos, right, up, fwd, focal, cx, cy, (255, 118, 152))

            # Glowing golden particles
            rng = np.random.default_rng(19)
            for i in range(28):
                px = ((rng.uniform(0, 1) + math.sin(t * 0.9 + i) * 0.04) % 1.0) * width
                py = ((rng.uniform(0, 1) - t * 0.07) % 1.0) * height
                r = 2.0 + 2.5 * abs(math.sin(t * 3.0 + i))
                d.ellipse([px - r, py - r, px + r, py + r], fill=(*accent,))

            # 3D extruded golden Tamil typography
            if tamil_3d_text:
                tf = load_font("ta", max(36, int(min(width, height) * 0.078)), "serif_bold")
                float_y = height * 0.24 + math.sin(t * 2.2) * 8.0
                for dep in (8, 6, 4, 2):
                    draw_shaped_text(img, (width * 0.5 + dep, float_y + dep), tamil_3d_text, font=tf, fill=(78, 46, 12), anchor="mm")
                draw_shaped_text(img, (width * 0.5, float_y), tamil_3d_text, font=tf, fill=(255, 215, 0), anchor="mm", glow_color=(255, 200, 50), glow_radius=8)

            # Minimal clean HUD title
            if title_text:
                hf = load_font("en", max(20, int(min(width, height) * 0.036)), "sans_bold")
                draw_shaped_text(img, (width * 0.5, height * 0.08), title_text, font=hf, fill=(248, 244, 232), anchor="mm", shadow_offset=(2, 2))

            yield np.asarray(img, dtype=np.uint8)

    enc = encode_frames_to_mp4(frame_gen(), width, height, fps, out_mp4, preset="veryfast", crf=21, audio_path=audio_path, total_frames=n_frames)
    if out_thumbnail:
        extract_thumbnail_webp(out_mp4, out_thumbnail, at_seconds=duration_s * 0.48, width=640)
    return {**enc, "scene_preset": scene_preset, "style_id": style_id, "elapsed_s": round(time.time() - t0, 2)}
