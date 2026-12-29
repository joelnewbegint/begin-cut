"""3D Quality Assurance validator (distinguishes automatic checks vs visual review)."""

from __future__ import annotations

from typing import Any, Dict, List

from core.quality_checker import validate_video


def validate_3d_project(
    video_path: str,
    mesh_validation: Dict[str, Any] | None = None,
    rig_validation: Dict[str, Any] | None = None,
    expected_duration: float | None = None,
) -> Dict[str, Any]:
    vid_qa = validate_video(video_path, expected_duration=expected_duration, require_audio=False)
    auto_ok = bool(vid_qa["passed"])
    issues: List[str] = [i["code"] for i in vid_qa.get("issues", [])]
    if mesh_validation and not mesh_validation.get("valid", True):
        auto_ok = False
        issues.extend(mesh_validation.get("issues", []))
    if rig_validation and not rig_validation.get("valid", True):
        auto_ok = False
        issues.extend(rig_validation.get("issues", []))
    return {
        "passed": auto_ok,
        "automatic_checks": {
            "video": vid_qa,
            "mesh": mesh_validation,
            "rig": rig_validation,
        },
        "issues": issues,
        "visual_review_required": [
            "character_identity_consistency",
            "cloth_hair_penetration",
            "hand_object_contact",
            "eyeline_and_expression_appeal",
            "lighting_art_direction",
            "lip_sync_naturalness",
        ],
    }
