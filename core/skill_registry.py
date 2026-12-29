"""Schema-validated dynamic Universal Skill Registry for BEGIN CUT AI.

Discovers internal and future drop-in `skill.json` manifests WITHOUT executing
arbitrary code in discovered folders. Covers all 13 skill families (A-M).
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional, Tuple

REQUIRED_MANIFEST_KEYS = ("id", "name", "category", "version", "capabilities", "inputs", "outputs")

SKILL_FAMILIES: List[str] = [
    "story_creative", "video_editing", "animation_2d", "animation_2_5d",
    "animation_3d", "documentary_collage", "motion_graphics", "voice_language",
    "music_audio", "lyrics", "visual_effects", "asset_generation", "social_export",
]

# Built-in validated manifests covering all 13 skill families + optional external BEGIN 3D AI adapter
BUILTIN_SKILL_MANIFESTS: List[Dict[str, Any]] = [
    {"id": "creative-director", "name": "Universal Creative Director", "category": "story_creative", "version": "1.0.0", "capabilities": ["story_generation", "scriptwriting", "storyboard", "shot_planning", "emotional_analysis"], "inputs": ["prompt", "script"], "outputs": ["storyboard", "script", "timeline"], "dependencies": [], "supported_languages": ["ta", "en", "tanglish", "hi", "te", "ml", "kn"], "execution_mode": "local", "requires_gpu": False, "priority": 95, "fallback": None, "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "raw-video-editor", "name": "Non-Destructive Video Editor", "category": "video_editing", "version": "1.0.0", "capabilities": ["video_editing", "smart_trim", "scene_detection", "color_grading", "aspect_reframe", "stabilization", "transitions", "footage_edit"], "inputs": ["video"], "outputs": ["mp4", "timeline"], "dependencies": ["ffmpeg"], "supported_languages": ["*"], "execution_mode": "local", "requires_gpu": False, "priority": 92, "fallback": "ffmpeg", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "stickman-2d-animation", "name": "2D Stickman & Cartoon Animation", "category": "animation_2d", "version": "1.0.0", "capabilities": ["stickman", "cartoon", "2d_animation", "character_animation", "comedy"], "inputs": ["prompt", "script"], "outputs": ["mp4", "frames"], "dependencies": ["ffmpeg"], "supported_languages": ["ta", "en", "tanglish", "hi"], "execution_mode": "local", "requires_gpu": False, "priority": 86, "fallback": "creative-director", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "parallax-2-5d", "name": "2.5D Parallax & Watercolour Animation", "category": "animation_2_5d", "version": "1.0.0", "capabilities": ["parallax_2_5d", "watercolor", "depth_layers", "camera_motion", "romantic_animation"], "inputs": ["images", "prompt"], "outputs": ["mp4"], "dependencies": ["ffmpeg"], "supported_languages": ["*"], "execution_mode": "local", "requires_gpu": False, "priority": 88, "fallback": "creative-director", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "begin-cut-3d-studio", "name": "BEGIN CUT 3D Studio", "category": "animation_3d", "version": "1.0.0", "capabilities": ["3d_animation", "isometric_3d", "procedural_3d", "character_rigging", "physics_simulation", "3d_product", "3d_environment", "3d_typography", "blender_export", "threejs_preview"], "inputs": ["prompt", "mesh", "reference"], "outputs": ["mp4", "obj", "blend_script", "threejs_html"], "dependencies": ["ffmpeg"], "supported_languages": ["ta", "en", "tanglish"], "execution_mode": "local", "requires_gpu": False, "priority": 90, "fallback": "parallax-2-5d", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "begin-3d-ai-optional", "name": "BEGIN 3D AI (Optional External Adapter)", "category": "animation_3d", "version": "0.1.0", "capabilities": ["external_3d_ai", "ai_3d_generation"], "inputs": ["prompt", "images"], "outputs": ["glb", "mp4"], "dependencies": [], "supported_languages": ["*"], "execution_mode": "optional_external", "requires_gpu": True, "priority": 40, "fallback": "begin-cut-3d-studio", "status": "optional_not_installed", "cost_inr": 0, "license": "external"},
    {"id": "documentary-collage", "name": "Documentary, Paper Collage & Vox Engine", "category": "documentary_collage", "version": "1.0.0", "capabilities": ["documentary", "paper_collage", "newspaper_collage", "crime_investigation", "historical", "animated_maps", "evidence_board"], "inputs": ["prompt", "script", "images"], "outputs": ["mp4", "timeline"], "dependencies": ["ffmpeg"], "supported_languages": ["ta", "en", "tanglish", "hi"], "execution_mode": "local", "requires_gpu": False, "priority": 91, "fallback": "creative-director", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "motion-graphics-studio", "name": "Motion Graphics & Explainer Studio", "category": "motion_graphics", "version": "1.0.0", "capabilities": ["kinetic_typography", "infographics", "data_visualization", "educational_explainer", "product_ad", "ui_demo", "logo_reveal"], "inputs": ["prompt", "script"], "outputs": ["mp4"], "dependencies": ["ffmpeg"], "supported_languages": ["ta", "en", "hi"], "execution_mode": "local", "requires_gpu": False, "priority": 87, "fallback": "creative-director", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "ai-voice-over", "name": "Multilingual AI Voice Over Studio", "category": "voice_language", "version": "1.0.0", "capabilities": ["voice_over", "tamil_tts", "multilingual_tts", "tanglish_conversion", "voice_director", "dialogue", "dubbing", "lip_sync", "subtitles"], "inputs": ["script", "text"], "outputs": ["wav", "mp3", "srt", "ass"], "dependencies": [], "supported_languages": ["ta", "en", "tanglish", "hi", "te", "ml", "kn"], "execution_mode": "hybrid_free_online_or_local", "requires_gpu": False, "priority": 93, "fallback": "unicode-text-animation", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "music-beat-sync", "name": "Music Analysis & Audio Engineering", "category": "music_audio", "version": "1.0.0", "capabilities": ["beat_detection", "bpm_analysis", "audio_sync", "audio_fx", "audio_normalization", "sound_design", "stem_fallback"], "inputs": ["audio"], "outputs": ["wav", "beat_map"], "dependencies": ["ffmpeg"], "supported_languages": ["*"], "execution_mode": "local", "requires_gpu": False, "priority": 92, "fallback": "ffmpeg", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "tamil-lyric-animation", "name": "Cinematic Tamil Lyric Video Studio", "category": "lyrics", "version": "1.0.0", "capabilities": ["tamil_typography", "lyric_synchronization", "golden_text_animation", "handwriting_reveal", "karaoke", "reference_analysis"], "inputs": ["audio", "lyrics", "timeline"], "outputs": ["mp4", "animated_overlay", "subtitle_track", "lrc"], "dependencies": ["ffmpeg"], "supported_languages": ["ta", "en", "tanglish"], "execution_mode": "local", "requires_gpu": False, "priority": 94, "fallback": "unicode-text-animation", "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "visual-effects-suite", "name": "Cinematic VFX & Colour Grading", "category": "visual_effects", "version": "1.0.0", "capabilities": ["particles", "rain", "fog", "light_leak", "bokeh", "film_grain", "color_grading", "compositing"], "inputs": ["video", "images"], "outputs": ["frames", "mp4"], "dependencies": ["ffmpeg"], "supported_languages": ["*"], "execution_mode": "local", "requires_gpu": False, "priority": 85, "fallback": None, "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "procedural-asset-gen", "name": "Procedural Visual & Thumbnail Assets", "category": "asset_generation", "version": "1.0.0", "capabilities": ["procedural_backgrounds", "thumbnail_generation", "character_profiles", "texture_generation"], "inputs": ["prompt"], "outputs": ["png", "webp", "obj"], "dependencies": [], "supported_languages": ["*"], "execution_mode": "local", "requires_gpu": False, "priority": 82, "fallback": None, "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "social-export-qa", "name": "Social Export, Safe Margins & QA", "category": "social_export", "version": "1.0.0", "capabilities": ["instagram_reel", "youtube_shorts", "youtube_landscape", "whatsapp_status", "mp4_export", "qa_validation"], "inputs": ["mp4", "timeline"], "outputs": ["mp4", "qa_report"], "dependencies": ["ffmpeg"], "supported_languages": ["*"], "execution_mode": "local", "requires_gpu": False, "priority": 96, "fallback": None, "status": "active", "cost_inr": 0, "license": "MIT"},
    {"id": "unicode-text-animation", "name": "HarfBuzz Unicode Text Fallback", "category": "motion_graphics", "version": "1.0.0", "capabilities": ["tamil_typography", "subtitles", "unicode_shaping"], "inputs": ["text"], "outputs": ["overlay", "srt"], "dependencies": [], "supported_languages": ["ta", "en", "hi", "te", "ml", "kn"], "execution_mode": "local", "requires_gpu": False, "priority": 70, "fallback": None, "status": "active", "cost_inr": 0, "license": "MIT"},
]


def validate_skill_manifest(manifest: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Strictly validate a skill.json manifest before registration (never executes code!)."""
    errors: List[str] = []
    if not isinstance(manifest, dict):
        return False, ["Manifest must be a JSON object."]
    for key in REQUIRED_MANIFEST_KEYS:
        if key not in manifest or manifest[key] in (None, ""):
            errors.append(f"MISSING_FIELD:{key}")
    for list_key in ("capabilities", "inputs", "outputs"):
        if list_key in manifest and not isinstance(manifest[list_key], list):
            errors.append(f"NOT_A_LIST:{list_key}")
    return len(errors) == 0, errors


def write_builtin_manifests(root_dir: str) -> List[str]:
    """Persist machine-readable `skill.json` files for all built-in skills."""
    mdir = os.path.join(root_dir, "skills", "registry_manifests")
    os.makedirs(mdir, exist_ok=True)
    written: List[str] = []
    for m in BUILTIN_SKILL_MANIFESTS:
        p = os.path.join(mdir, f"{m['id']}.skill.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(m, fh, indent=2, ensure_ascii=False)
        written.append(p)
    return written


class UniversalSkillRegistry:
    """Dynamic capability registry auto-discovering all valid skill.json manifests."""

    def __init__(self, root_dir: str, extra_dirs: Optional[List[str]] = None) -> None:
        self.root_dir = os.path.abspath(root_dir)
        self.extra_dirs = list(extra_dirs or [])
        self.skills: Dict[str, Dict[str, Any]] = {}
        self.invalid_manifests: List[Dict[str, Any]] = []
        self.discover()

    def discover(self) -> Dict[str, Dict[str, Any]]:
        self.skills.clear()
        self.invalid_manifests.clear()
        # 1. Seed validated built-in manifests
        for m in BUILTIN_SKILL_MANIFESTS:
            ok, _ = validate_skill_manifest(m)
            if ok:
                self.skills[m["id"]] = dict(m)

        # 2. Scan skills/ & extra_dirs for drop-in skill.json or *.skill.json (read-only JSON parse!)
        scan_roots = [os.path.join(self.root_dir, "skills")] + self.extra_dirs
        for sr in scan_roots:
            if not os.path.isdir(sr):
                continue
            for dirpath, _dirs, files in os.walk(sr):
                for fn in sorted(files):
                    if fn == "skill.json" or fn.endswith(".skill.json"):
                        full_p = os.path.join(dirpath, fn)
                        try:
                            with open(full_p, "r", encoding="utf-8") as fh:
                                data = json.load(fh)
                            ok, errs = validate_skill_manifest(data)
                            if ok:
                                entry = dict(data)
                                entry["manifest_path"] = full_p
                                entry.setdefault("status", "active")
                                entry.setdefault("priority", 75)
                                self.skills[entry["id"]] = entry
                            else:
                                self.invalid_manifests.append({"path": full_p, "errors": errs})
                        except Exception as exc:
                            self.invalid_manifests.append({"path": full_p, "errors": [str(exc)]})
        return self.skills

    def list_skills(self, category: Optional[str] = None, active_only: bool = False) -> List[Dict[str, Any]]:
        items = list(self.skills.values())
        if category:
            items = [s for s in items if s.get("category") == category]
        if active_only:
            items = [s for s in items if s.get("status", "active") == "active"]
        return sorted(items, key=lambda x: (-int(x.get("priority", 50)), x["id"]))

    def find_by_capability(self, capability: str, active_only: bool = True) -> List[Dict[str, Any]]:
        hits = [
            s for s in self.skills.values()
            if capability in s.get("capabilities", [])
            and (not active_only or s.get("status", "active") == "active")
        ]
        return sorted(hits, key=lambda x: (-int(x.get("priority", 50)), x["id"]))

    def capability_matrix(self) -> Dict[str, Any]:
        cap_map: Dict[str, List[str]] = {}
        for s in self.skills.values():
            for c in s.get("capabilities", []):
                cap_map.setdefault(c, []).append(s["id"])
        return {
            "total_skills": len(self.skills),
            "active_skills": sum(1 for s in self.skills.values() if s.get("status") == "active"),
            "families": SKILL_FAMILIES,
            "capabilities": {k: sorted(v) for k, v in sorted(cap_map.items())},
            "invalid_manifests": self.invalid_manifests,
        }
