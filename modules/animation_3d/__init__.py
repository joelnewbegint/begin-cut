"""BEGIN CUT 3D STUDIO — Internal 3D animation production module of BEGIN CUT."""

from __future__ import annotations

from typing import Any, Dict

from engines.blender import status as blender_status
from engines.godot import status as godot_status
from engines.physics import status as physics_status
from engines.threejs import status as threejs_status
from modules.animation_3d.body_animation import ACTION_NAMES, sample_pose
from modules.animation_3d.character_creator import create_character_profile, list_characters
from modules.animation_3d.director import plan_3d_production
from modules.animation_3d.director.renderer_3d import render_3d_scene_mp4
from modules.animation_3d.environments import LIGHTING_PRESETS_3D, get_environment, list_environments
from modules.animation_3d.lip_sync import amplitude_jaw_fallback, text_to_visemes
from modules.animation_3d.modelling import export_obj, export_stl_ascii, generate_mesh, validate_mesh
from modules.animation_3d.rigging import build_humanoid_rig, validate_rig
from modules.animation_3d.styles_3d import STYLES_3D, get_3d_style, list_3d_styles
from modules.animation_3d.validation import validate_3d_project
from modules.scene_director.renderer import _draw_iso_box as draw_iso_box


def studio_3d_status() -> Dict[str, Any]:
    return {
        "module": "BEGIN CUT 3D STUDIO",
        "primary_engine": "blender" if blender_status()["available"] else "python_software_3d",
        "engines": {
            "blender": blender_status(),
            "threejs": threejs_status(),
            "godot": godot_status(),
            "physics": physics_status(),
            "python_software_3d": {"engine": "python_software_3d", "available": True},
        },
        "styles_count": len(STYLES_3D),
        "characters_count": len(list_characters()),
        "environments_count": len(list_environments()),
        "lighting_presets_count": len(LIGHTING_PRESETS_3D),
        "actions_count": len(ACTION_NAMES),
    }


__all__ = [
    "ACTION_NAMES", "LIGHTING_PRESETS_3D", "STYLES_3D",
    "amplitude_jaw_fallback", "build_humanoid_rig", "create_character_profile",
    "draw_iso_box", "export_obj", "export_stl_ascii", "generate_mesh",
    "get_3d_style", "get_environment", "list_3d_styles", "list_characters",
    "list_environments", "plan_3d_production", "render_3d_scene_mp4",
    "sample_pose", "studio_3d_status", "text_to_visemes", "validate_3d_project",
    "validate_mesh", "validate_rig",
]
