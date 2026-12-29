"""Reference Style Mixer combining ONLY verified analyzed reference profiles.

Refuses to fabricate or blend properties from `pending_local_import` references.
"""

from __future__ import annotations

import importlib
import sys
import os
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if os.path.join(ROOT, "skills") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "skills"))


def mix_reference_styles(
    typography_ref: str | None = None,
    colour_ref: str | None = None,
    motion_ref: str | None = None,
    transition_ref: str | None = None,
    weights: Dict[str, float] | None = None,
) -> Dict[str, Any]:
    ref_mod = importlib.import_module("reference-analyzer")
    selected = {"typography": typography_ref, "colour": colour_ref, "motion": motion_ref, "transition": transition_ref}
    blocked: List[str] = []
    mixed: Dict[str, Any] = {
        "weights": weights or {"typography": 0.8, "colour": 0.8, "motion": 0.7, "transition": 0.7, "animation_intensity": 0.7, "visual_complexity": 0.6, "emotional_intensity": 0.8},
        "sources": {},
        "blocked_pending_refs": blocked,
        "ready": False,
    }
    for slot, rid in selected.items():
        if not rid:
            continue
        prof = ref_mod.load_reference(rid)
        if prof.get("status") != "analyzed_local_mp4":
            blocked.append(f"{slot}:{rid} ({prof.get('status')})")
            continue
        ep = prof.get("editable_profile", {})
        if slot == "colour":
            mixed["sources"]["colour"] = {"ref": rid, "palette": ep.get("colour_palette", []), "lighting": ep.get("lighting_treatment")}
        elif slot == "motion":
            mixed["sources"]["motion"] = {"ref": rid, "camera": ep.get("camera_movements", []), "motion_intensity": ep.get("motion_intensity")}
        elif slot == "transition":
            mixed["sources"]["transition"] = {"ref": rid, "transition_duration_s": ep.get("transition_duration_s"), "avg_scene_duration_s": ep.get("avg_scene_duration_s")}
        elif slot == "typography":
            mixed["sources"]["typography"] = {"ref": rid, "styles": ep.get("typography_styles", []), "placement": ep.get("text_placement")}
    mixed["ready"] = bool(mixed["sources"]) and not blocked
    return mixed
