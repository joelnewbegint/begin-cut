"""Articulated humanoid 3D skeleton, Rigify metadata hook, and automatic rig validator."""

from __future__ import annotations

from typing import Any, Dict, List

DEFAULT_HUMANOID_BONES: List[Dict[str, Any]] = [
    {"name": "root", "parent": None, "rest": [0.0, 0.0, 0.0], "limit_deg": [-180, 180]},
    {"name": "pelvis", "parent": "root", "rest": [0.0, 0.94, 0.0], "limit_deg": [-45, 45]},
    {"name": "spine", "parent": "pelvis", "rest": [0.0, 1.24, 0.0], "limit_deg": [-40, 40]},
    {"name": "chest", "parent": "spine", "rest": [0.0, 1.48, 0.0], "limit_deg": [-35, 35]},
    {"name": "neck", "parent": "chest", "rest": [0.0, 1.62, 0.0], "limit_deg": [-40, 40]},
    {"name": "head", "parent": "neck", "rest": [0.0, 1.76, 0.0], "limit_deg": [-65, 65]},
    {"name": "shoulder_L", "parent": "chest", "rest": [-0.22, 1.46, 0.0], "limit_deg": [-120, 150]},
    {"name": "elbow_L", "parent": "shoulder_L", "rest": [-0.46, 1.20, 0.0], "limit_deg": [0, 145]},
    {"name": "hand_L", "parent": "elbow_L", "rest": [-0.60, 0.96, 0.0], "limit_deg": [-70, 70]},
    {"name": "shoulder_R", "parent": "chest", "rest": [0.22, 1.46, 0.0], "limit_deg": [-120, 150]},
    {"name": "elbow_R", "parent": "shoulder_R", "rest": [0.46, 1.20, 0.0], "limit_deg": [0, 145]},
    {"name": "hand_R", "parent": "elbow_R", "rest": [0.60, 0.96, 0.0], "limit_deg": [-70, 70]},
    {"name": "hip_L", "parent": "pelvis", "rest": [-0.12, 0.92, 0.0], "limit_deg": [-115, 45]},
    {"name": "knee_L", "parent": "hip_L", "rest": [-0.12, 0.48, 0.0], "limit_deg": [0, 145]},
    {"name": "foot_L", "parent": "knee_L", "rest": [-0.12, 0.0, 0.0], "limit_deg": [-35, 55]},
    {"name": "hip_R", "parent": "pelvis", "rest": [0.12, 0.92, 0.0], "limit_deg": [-115, 45]},
    {"name": "knee_R", "parent": "hip_R", "rest": [0.12, 0.48, 0.0], "limit_deg": [0, 145]},
    {"name": "foot_R", "parent": "knee_R", "rest": [0.12, 0.0, 0.0], "limit_deg": [-35, 55]},
]


def build_humanoid_rig(character_id: str = "meera", rig_type: str = "humanoid_ik_fk") -> Dict[str, Any]:
    return {
        "character_id": character_id,
        "rig_type": rig_type,
        "rigify_compatible": True,
        "ik_fk_chains": ["arm_L", "arm_R", "leg_L", "leg_R"],
        "facial_controls": ["jaw", "blink_L", "blink_R", "brow_L", "brow_R", "smile", "gaze_x", "gaze_y"],
        "bones": [dict(b) for b in DEFAULT_HUMANOID_BONES],
    }


def validate_rig(rig: Dict[str, Any]) -> Dict[str, Any]:
    bones = rig.get("bones", [])
    names = {b["name"] for b in bones}
    issues: List[str] = []
    for b in bones:
        par = b.get("parent")
        if par is not None and par not in names:
            issues.append(f"ORPHAN_BONE:{b['name']}->{par}")
        lo, hi = b.get("limit_deg", [-180, 180])
        if lo >= hi:
            issues.append(f"BAD_JOINT_LIMIT:{b['name']}")
    foot_ys = [b["rest"][1] for b in bones if b["name"].startswith("foot_")]
    grounded = all(abs(y) < 0.05 for y in foot_ys) if foot_ys else False
    if not grounded:
        issues.append("FEET_NOT_GROUNDED")
    return {
        "valid": len(issues) == 0,
        "bone_count": len(bones),
        "feet_grounded": grounded,
        "symmetry_ok": ("shoulder_L" in names and "shoulder_R" in names and "foot_L" in names and "foot_R" in names),
        "issues": issues,
        "visual_review_required": ["weight_painting_deformation", "cloth_interpenetration", "facial_micro_expressions"],
    }
