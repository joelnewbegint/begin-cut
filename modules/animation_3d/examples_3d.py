"""30 original 3D example project definitions + flagship MP4 showcase generator."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

from modules.animation_3d.director import plan_3d_production
from modules.animation_3d.director.renderer_3d import render_3d_scene_mp4

EXAMPLES_3D: List[Dict[str, str]] = [
    {"id": "3d-01", "slug": "tamil-village-morning", "title": "Tamil Village Morning", "preset": "tamil_village", "style": "traditional-tamil-3d"},
    {"id": "3d-02", "slug": "traditional-tamil-couple", "title": "Traditional Tamil Couple Conversation", "preset": "tamil_village", "style": "romantic-storytelling-3d"},
    {"id": "3d-03", "slug": "meera-arin-emotional-short", "title": "Meera and Arin Emotional Short", "preset": "character_action", "style": "stylized-cinematic-3d"},
    {"id": "3d-04", "slug": "rainy-railway-mystery", "title": "Rainy Railway Station Mystery", "preset": "crime_isometric", "style": "dark-mystery-3d"},
    {"id": "3d-05", "slug": "historical-south-indian-street", "title": "Historical South Indian Street", "preset": "tamil_village", "style": "historical-reconstruction-3d"},
    {"id": "3d-06", "slug": "isometric-crime-investigation", "title": "3D Isometric Crime Investigation", "preset": "crime_isometric", "style": "crime-scene-reconstruction-3d"},
    {"id": "3d-07", "slug": "cinematic-detective-scene", "title": "Cinematic Detective Scene", "preset": "crime_isometric", "style": "dark-mystery-3d"},
    {"id": "3d-08", "slug": "character-walk-run", "title": "Character Walking and Running", "preset": "character_action", "style": "stylized-cinematic-3d"},
    {"id": "3d-09", "slug": "facial-expression-demo", "title": "Facial Expression Demonstration", "preset": "character_action", "style": "semi-realistic-3d"},
    {"id": "3d-10", "slug": "tamil-lip-sync", "title": "Tamil Lip Synchronization", "preset": "character_action", "style": "traditional-tamil-3d"},
    {"id": "3d-11", "slug": "traditional-clothing-sim", "title": "Traditional Clothing Simulation", "preset": "tamil_village", "style": "traditional-tamil-3d"},
    {"id": "3d-12", "slug": "hair-wind-sim", "title": "Hair and Wind Simulation", "preset": "character_action", "style": "stylized-cinematic-3d"},
    {"id": "3d-13", "slug": "waterfall-sim", "title": "Waterfall Simulation", "preset": "tamil_village", "style": "nature-documentary-3d"},
    {"id": "3d-14", "slug": "ocean-wave-animation", "title": "Ocean Wave Animation", "preset": "tamil_village", "style": "realistic-cinematic-3d"},
    {"id": "3d-15", "slug": "fire-smoke-animation", "title": "Fire and Smoke Animation", "preset": "crime_isometric", "style": "fantasy-animation-3d"},
    {"id": "3d-16", "slug": "rigid-body-domino", "title": "Rigid-Body Domino Animation", "preset": "physics_domino", "style": "low-poly-3d"},
    {"id": "3d-17", "slug": "glass-breaking-sim", "title": "Glass Breaking Simulation", "preset": "physics_domino", "style": "realistic-cinematic-3d"},
    {"id": "3d-18", "slug": "forest-environment", "title": "Forest Environment", "preset": "tamil_village", "style": "nature-documentary-3d"},
    {"id": "3d-19", "slug": "vehicle-tracking", "title": "Vehicle Tracking Animation", "preset": "product_turntable", "style": "automobile-commercial-3d"},
    {"id": "3d-20", "slug": "crowd-simulation", "title": "Crowd Simulation", "preset": "tamil_village", "style": "miniature-diorama-3d"},
    {"id": "3d-21", "slug": "luxury-perfume-ad", "title": "Luxury Perfume Advertisement", "preset": "product_turntable", "style": "luxury-product-3d"},
    {"id": "3d-22", "slug": "smartphone-product", "title": "Smartphone Product Animation", "preset": "product_turntable", "style": "luxury-product-3d"},
    {"id": "3d-23", "slug": "mechanical-exploded", "title": "Mechanical Exploded View", "preset": "product_turntable", "style": "mechanical-exploded-view-3d"},
    {"id": "3d-24", "slug": "architectural-walkthrough", "title": "Architectural Walkthrough", "preset": "tamil_village", "style": "architectural-visualization-3d"},
    {"id": "3d-25", "slug": "golden-tamil-3d-lyrics", "title": "Golden Tamil 3D Lyrics", "preset": "tamil_lyrics_3d", "style": "cinematic-lyric-3d"},
    {"id": "3d-26", "slug": "cinematic-3d-logo-reveal", "title": "Cinematic 3D Logo Reveal", "preset": "product_turntable", "style": "abstract-procedural-3d"},
    {"id": "3d-27", "slug": "animated-geo-map-3d", "title": "Animated Geographical Map 3D", "preset": "crime_isometric", "style": "geographical-maps-3d"},
    {"id": "3d-28", "slug": "procedural-abstract-3d", "title": "Procedural Abstract Animation", "preset": "physics_domino", "style": "abstract-procedural-3d"},
    {"id": "3d-29", "slug": "miniature-diorama-3d", "title": "Miniature Diorama", "preset": "tamil_village", "style": "miniature-diorama-3d"},
    {"id": "3d-30", "slug": "original-3d-short-film", "title": "Original 3D Animated Short Film", "preset": "character_action", "style": "stylized-cinematic-3d"},
]

# 6 flagship demos rendered directly to real MP4 previews (all 30 get full editable source projects!)
FLAGSHIP_IDS = {"3d-01", "3d-06", "3d-08", "3d-16", "3d-21", "3d-25"}


def build_3d_example_library(root_dir: str, render_flagships: bool = True) -> Dict[str, Any]:
    out_root = os.path.join(root_dir, "examples", "3d-animation")
    os.makedirs(out_root, exist_ok=True)
    items: List[Dict[str, Any]] = []
    rendered_count = 0
    for ex in EXAMPLES_3D:
        ex_dir = os.path.join(out_root, f"{ex['id']}_{ex['slug']}")
        plan = plan_3d_production(ex["title"], ex_dir, render_mode="ECO", duration_s=4.0)
        entry: Dict[str, Any] = {**ex, "dir": ex_dir, "blender_script": plan["blender_script"], "threejs_preview": plan["threejs_preview"], "obj_mesh": plan["obj_mesh"], "mp4": None, "thumbnail": None}
        if render_flagships and ex["id"] in FLAGSHIP_IDS:
            mp4 = os.path.join(ex_dir, "preview.mp4")
            th = os.path.join(ex_dir, "thumbnail.webp")
            t3d = "தங்கமே" if ex["id"] == "3d-25" else ""
            res = render_3d_scene_mp4(ex["preset"], mp4, width=854, height=480, fps=20, duration_s=4.0, style_id=ex["style"], title_text=ex["title"], tamil_3d_text=t3d, out_thumbnail=th)
            entry["mp4"] = mp4
            entry["thumbnail"] = th
            entry["render_elapsed_s"] = res["elapsed_s"]
            rendered_count += 1
        items.append(entry)

    index_path = os.path.join(out_root, "index_3d.json")
    summary = {"total_projects": len(items), "rendered_mp4_flagships": rendered_count, "source_only_projects": len(items) - rendered_count, "examples": items}
    with open(index_path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    return summary
