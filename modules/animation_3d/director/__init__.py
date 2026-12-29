"""AI 3D Production Director — converts natural-language prompts into persistent 3D project data."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from engines.blender import generate_blender_scene_script, status as blender_status
from engines.physics import status as physics_status
from engines.threejs import generate_threejs_preview_html, status as threejs_status
from modules.animation_3d.character_creator import create_character_profile
from modules.animation_3d.director.renderer_3d import render_3d_scene_mp4
from modules.animation_3d.environments import get_environment
from modules.animation_3d.lip_sync import text_to_visemes
from modules.animation_3d.modelling import export_obj, generate_mesh, validate_mesh
from modules.animation_3d.rigging import build_humanoid_rig, validate_rig
from modules.animation_3d.styles_3d import get_3d_style


def plan_3d_production(
    prompt: str,
    project_dir: str,
    render_mode: str = "BALANCED",
    duration_s: float = 6.0,
    resolution: Optional[List[int]] = None,
    fps: int = 24,
    dialogue_text: str = "",
) -> Dict[str, Any]:
    """Generate all 10 persistent 3D JSON manifests + Blender .py + Three.js .html + OBJ mesh."""
    os.makedirs(project_dir, exist_ok=True)
    low = (prompt or "").lower()

    if any(k in low for k in ("domino", "physics", "gravity", "bounce", "shatter")):
        preset = "physics_domino"
        style_id = "low-poly-3d"
        env_id = "luxury_studio"
        mesh_kind = "domino"
    elif any(k in low for k in ("product", "perfume", "ad", "commercial", "bottle", "watch")):
        preset = "product_turntable"
        style_id = "luxury-product-3d"
        env_id = "luxury_studio"
        mesh_kind = "perfume_bottle"
    elif any(k in low for k in ("crime", "investigation", "detective", "mystery", "murder")):
        preset = "crime_isometric"
        style_id = "crime-scene-reconstruction-3d"
        env_id = "crime_investigation_room"
        mesh_kind = "cube"
    elif any(k in low for k in ("lyric", "golden", "typography", "tamil text")):
        preset = "tamil_lyrics_3d"
        style_id = "cinematic-lyric-3d"
        env_id = "traditional_courtyard"
        mesh_kind = "temple_gopuram"
    elif any(k in low for k in ("walk", "wave", "dance", "action", "character", "rig")):
        preset = "character_action"
        style_id = "stylized-cinematic-3d"
        env_id = "tamil_village_morning"
        mesh_kind = "house_tiled_tamil"
    else:
        preset = "tamil_village"
        style_id = "traditional-tamil-3d"
        env_id = "tamil_village_morning"
        mesh_kind = "house_tiled_tamil"

    res = resolution or ([854, 480] if render_mode == "ECO" else ([1920, 1080] if render_mode == "CINEMATIC" else [1280, 720]))
    style = get_3d_style(style_id)
    env = get_environment(env_id)
    meera = create_character_profile("meera", "Meera")
    arin = create_character_profile("arin", "Arin")
    rig_m = build_humanoid_rig("meera")
    rig_check = validate_rig(rig_m)
    mesh = generate_mesh(mesh_kind)
    mesh_check = validate_mesh(mesh)
    obj_path = export_obj(mesh, os.path.join(project_dir, "assets", f"{mesh_kind}.obj"))
    visemes = text_to_visemes(dialogue_text or "தங்கமே வணக்கம்", duration_s=min(duration_s, 4.0), language="ta")

    scene_spec = {
        "title": f"BEGIN CUT 3D — {prompt[:48] or preset}",
        "preset": preset,
        "render_mode": render_mode,
        "resolution": res,
        "fps": fps,
        "duration_s": duration_s,
        "bg_hex": style["bg"],
        "lighting": env["lighting_cfg"],
        "objects": [
            {"name": mesh_kind, "kind": "cylinder" if mesh_kind == "perfume_bottle" else "cube", "location": [0, 0, 0.8], "scale": [1.0, 1.0, 1.4], "color": [0.95, 0.78, 0.25], "metallic": 0.4, "roughness": 0.28, "rotate_turntable": preset == "product_turntable"},
        ],
    }
    bpy_path = generate_blender_scene_script(scene_spec, os.path.join(project_dir, "scene_blender.py"))
    three_path = generate_threejs_preview_html(scene_spec, os.path.join(project_dir, "preview_threejs.html"))

    manifests: Dict[str, Any] = {
        "characters.json": {"characters": [meera, arin], "rig_validation": rig_check},
        "environments.json": env,
        "assets.json": {"primary_mesh": mesh_kind, "obj_path": obj_path, "mesh_validation": mesh_check, "blender_script": bpy_path, "threejs_preview": three_path},
        "animation.json": {"preset": preset, "actions": ["idle", "walk", "wave", "talk"], "lip_sync": visemes},
        "cameras.json": {"rig": style["camera"], "composition": ["rule_of_thirds", "eyeline_safe", "180_degree_rule"]},
        "lighting.json": env["lighting_cfg"],
        "physics.json": {"enabled": preset == "physics_domino", "backend": physics_status()},
        "timeline.json": {"duration_s": duration_s, "fps": fps, "resolution": res, "scenes": [{"id": "s1", "start_s": 0.0, "end_s": duration_s, "preset": preset}]},
        "render_settings.json": {"mode": render_mode, "resolution": res, "fps": fps, "blender": blender_status(), "threejs": threejs_status()},
        "continuity.json": {"character_ids": ["meera", "arin"], "style_id": style_id, "palette_bg": style["bg"], "accent": style["accent"]},
    }
    for fname, payload in manifests.items():
        with open(os.path.join(project_dir, fname), "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)

    return {
        "project_dir": os.path.abspath(project_dir),
        "preset": preset,
        "style": style,
        "blender_script": bpy_path,
        "threejs_preview": three_path,
        "obj_mesh": obj_path,
        "mesh_validation": mesh_check,
        "rig_validation": rig_check,
        "manifests": list(manifests.keys()),
    }
