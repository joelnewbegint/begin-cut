"""Universal Prompt Understanding, File Detection, 17-Engine Router & DAG Execution Planner."""

from __future__ import annotations

import importlib
import json
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional

from core.hardware_detector import detect_hardware
from core.intent_detector import detect_intent, detect_language
from core.skill_registry import UniversalSkillRegistry

EXT_CATEGORIES = {
    "video": {".mp4", ".mov", ".mkv", ".avi", ".webm"},
    "audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "image": {".png", ".jpg", ".jpeg", ".webp", ".svg", ".tiff"},
    "text": {".txt", ".md", ".json", ".pdf", ".docx"},
    "subtitle": {".srt", ".vtt", ".ass", ".lrc"},
    "model_3d": {".blend", ".glb", ".gltf", ".fbx", ".obj", ".usd", ".usda", ".usdc"},
}


def inspect_input_files(paths: Optional[List[str]]) -> List[Dict[str, Any]]:
    """Non-destructively inspect supplied files using FFprobe / extension detection."""
    results: List[Dict[str, Any]] = []
    for p in paths or []:
        if not p:
            continue
        ext = os.path.splitext(p)[1].lower()
        cat = next((c for c, exts in EXT_CATEGORIES.items() if ext in exts), "other")
        info: Dict[str, Any] = {"path": os.path.abspath(p), "name": os.path.basename(p), "category": cat, "exists": os.path.exists(p), "ext": ext}
        if info["exists"]:
            info["size_bytes"] = os.path.getsize(p)
            if cat in ("video", "audio") and shutil.which("ffprobe"):
                try:
                    raw = subprocess.check_output(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", p], text=True, timeout=10)
                    pdata = json.loads(raw)
                    info["duration_s"] = round(float(pdata.get("format", {}).get("duration") or 0.0), 3)
                    vs = next((s for s in pdata.get("streams", []) if s.get("codec_type") == "video"), None)
                    as_ = next((s for s in pdata.get("streams", []) if s.get("codec_type") == "audio"), None)
                    if vs:
                        info["resolution"] = [int(vs.get("width", 0)), int(vs.get("height", 0))]
                    info["has_audio"] = as_ is not None
                except Exception:
                    pass
        results.append(info)
    return results


def probe_17_engines() -> Dict[str, Dict[str, Any]]:
    """Honest live availability probe across all 17 referenced engines."""
    def _has_pkg(name: str) -> bool:
        try:
            importlib.import_module(name)
            return True
        except Exception:
            return False

    return {
        "ffmpeg": {"available": bool(shutil.which("ffmpeg")), "role": "Encoding/decoding/audio/compositing"},
        "ffprobe": {"available": bool(shutil.which("ffprobe")), "role": "Media QA & inspection"},
        "opencv": {"available": _has_pkg("cv2"), "role": "Tracking/image processing/video analysis"},
        "moviepy": {"available": _has_pkg("moviepy"), "role": "Python clip editing & compositing"},
        "pyscenedetect": {"available": _has_pkg("scenedetect"), "role": "Automatic shot boundary detection"},
        "librosa": {"available": _has_pkg("librosa"), "role": "Beat/BPM/onset music analysis"},
        "edge_tts": {"available": _has_pkg("edge_tts"), "role": "Free online multilingual neural TTS"},
        "threejs": {"available": bool(shutil.which("node")), "role": "Interactive WebGL HTML 3D previews"},
        "remotion": {"available": bool(shutil.which("node")), "role": "Scaffold generator (React deps optional)"},
        "motion_canvas": {"available": bool(shutil.which("node")), "role": "Scaffold generator (TS deps optional)"},
        "manim": {"available": _has_pkg("manim") or bool(shutil.which("manim")), "role": "Mathematical/educational vector animation"},
        "blender": {"available": bool(shutil.which("blender")), "role": "Primary offline 3D engine (optional install)"},
        "whisperx": {"available": _has_pkg("whisperx") or _has_pkg("whisper"), "role": "Neural transcription & forced alignment"},
        "demucs": {"available": _has_pkg("demucs"), "role": "Neural vocal/instrumental separation"},
        "indic_parler": {"available": _has_pkg("parler_tts"), "role": "Local Indian-language neural TTS"},
        "comfyui": {"available": False, "role": "Optional external local diffusion server"},
        "ollama": {"available": bool(shutil.which("ollama")), "role": "Optional local LLM planner"},
        "kdenlive": {"available": bool(shutil.which("kdenlive")), "role": "Optional desktop timeline editor"},
    }


def _infer_routing_case(prompt: str, files: List[Dict[str, Any]], project_path: Optional[str]) -> Tuple[str, List[str]]:
    low = (prompt or "").lower()
    cats = {f["category"] for f in files}
    caps: List[str] = ["story_generation", "mp4_export", "qa_validation"]

    if project_path or any(k in low for k in ("modify", "improve my existing", "replace scene", "make the ending", "make this more cinematic")):
        return "case_13_existing_project_modification", ["video_editing", "storyboard", "qa_validation", "mp4_export"]

    if any(k in low for k in ("reference", "same style as")) and ("video" in cats or "http" in low):
        caps.extend(["reference_analysis", "color_grading", "transitions"])
        return "case_14_reference_video", caps

    is_lyric_video = ("audio" in cats or "song" in low or "lyric" in low) and ("lyric" in low or "lyrics" in low or "subtitle" in cats or "kavithai" in low or "paatu" in low)
    if is_lyric_video and not ("audio" in cats and "video" in cats):
        caps.extend(["beat_detection", "lyric_synchronization", "tamil_typography", "golden_text_animation", "parallax_2_5d"])
        return "case_5_song_and_lyrics", caps

    has_song_and_video = ("audio" in cats and "video" in cats) or ("song" in low and "video" in low)
    if has_song_and_video:
        caps.extend(["video_editing", "beat_detection", "audio_sync", "color_grading", "transitions"])
        return "case_4_song_and_video", caps

    # Multi-category combination check!
    has_3d = any(k in low for k in ("3d", "isometric", "blender", "domino"))
    has_doc = any(k in low for k in ("collage", "documentary", "newspaper", "map", "historical"))
    has_crime = any(k in low for k in ("crime", "thriller", "mystery", "detective", "investigation"))
    has_lyric = any(k in low for k in ("lyric", "song"))
    multi = sum([has_3d, has_doc, has_crime, has_lyric])
    # Crime/thriller + documentary maps cleanly to case_7_crime_thriller; reserve case_15 for cross-engine combos.
    if (multi >= 3) or (multi >= 2 and (has_3d or has_lyric)):
        if has_3d:
            caps.extend(["3d_animation", "isometric_3d"])
        if has_doc:
            caps.extend(["documentary", "paper_collage", "animated_maps"])
        if has_crime:
            caps.extend(["crime_investigation", "color_grading", "sound_design"])
        if has_lyric:
            caps.extend(["lyric_synchronization", "golden_text_animation"])
        caps.extend(["voice_over", "tamil_typography"])
        return "case_15_multi_category", caps

    if any(k in low for k in ("3d", "isometric", "blender", "domino", "perfume 3d", "product 3d")):
        caps.extend(["3d_animation", "isometric_3d", "procedural_3d", "threejs_preview"])
        return "case_9_3d_animation", caps

    if any(k in low for k in ("crime", "thriller", "detective", "mystery", "suspense", "கொலை", "மர்ம")):
        caps.extend(["crime_investigation", "paper_collage", "voice_over", "sound_design", "color_grading", "tamil_typography"])
        return "case_7_crime_thriller", caps

    if any(k in low for k in ("documentary", "history", "historical", "collage", "newspaper", "vox", "ஆவண", "வரலாறு")):
        caps.extend(["documentary", "paper_collage", "animated_maps", "voice_over", "tamil_typography"])
        return "case_6_documentary", caps

    if any(k in low for k in ("stickman", "cartoon", "comedy", "funny", "காமெடி")):
        caps.extend(["stickman", "cartoon", "2d_animation", "voice_over"])
        return "case_8_cartoon_stickman", caps

    if any(k in low for k in ("explain", "educational", "tutorial", "cloud computing", "lesson", "stat", "chart", "infographic")):
        caps.extend(["educational_explainer", "infographics", "data_visualization", "voice_over"])
        return "case_10_educational_explainer", caps

    if any(k in low for k in ("product", "advert", "ad ", "commercial", "brand", "website", "app demo", "perfume")):
        caps.extend(["product_ad", "kinetic_typography", "3d_product"])
        return "case_11_product_ad", caps

    if "video" in cats or any(k in low for k in ("edit my", "indha video", "trim", "raw footage", "cut my")):
        caps.extend(["video_editing", "scene_detection", "color_grading", "transitions"])
        return "case_3_raw_video_clips", caps

    if any(k in low for k in ("reel", "short", "status", "tiktok", "instagram")):
        caps.extend(["instagram_reel", "kinetic_typography", "particles"])
        return "case_12_social_reel", caps

    if any(k in low for k in ("script", "screenplay")) or "text" in cats:
        caps.extend(["scriptwriting", "voice_over", "tamil_typography", "kinetic_typography"])
        return "case_2_script_provided", caps

    caps.extend(["storyboard", "kinetic_typography", "sound_design"])
    return "case_1_idea_only", caps


def build_autonomous_plan(
    prompt: str,
    root_dir: str,
    inputs: Optional[List[str]] = None,
    project_path: Optional[str] = None,
    overrides: Optional[Dict[str, Any]] = None,
    extra_skill_dirs: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Understand prompt -> inspect inputs -> discover skills -> build validated DAG plan."""
    registry = UniversalSkillRegistry(root_dir, extra_dirs=extra_skill_dirs)
    files = inspect_input_files(inputs)
    intent = detect_intent(prompt, input_media=[f["path"] for f in files], overrides=overrides)
    lang = (overrides or {}).get("language") or detect_language(prompt)
    routing_case, required_caps = _infer_routing_case(prompt, files, project_path)

    # Check if user's prompt matches any custom dynamically-registered skill capability/id!
    low_prompt = (prompt or "").lower()
    for sk in registry.list_skills(active_only=True):
        if sk["id"] not in [s["id"] for s in []]:
            for cap in sk.get("capabilities", []):
                tok = cap.replace("_", " ").lower()
                if len(tok) >= 4 and tok in low_prompt and cap not in required_caps:
                    required_caps.append(cap)

    selected_skills: List[Dict[str, Any]] = []
    seen_ids = set()
    for cap in required_caps:
        hits = registry.find_by_capability(cap, active_only=True)
        if hits:
            best = hits[0]
            if best["id"] not in seen_ids:
                seen_ids.add(best["id"])
                selected_skills.append({"id": best["id"], "name": best["name"], "category": best["category"], "matched_capability": cap, "execution_mode": best.get("execution_mode", "local"), "fallback": best.get("fallback")})

    engines = probe_17_engines()
    hw = detect_hardware(root_dir)
    ov = dict(overrides or {})

    # Automatic creative defaults
    is_vertical = intent.aspect == "9:16" or any(k in low_prompt for k in ("reel", "short", "status", "vertical"))
    res = ov.get("resolution") or ("1080x1920" if is_vertical else "1920x1080")
    if isinstance(res, str) and "x" in res:
        rw, rh = [int(x) for x in res.lower().split("x", 1)]
    elif res == "720p":
        rw, rh = (720, 1280) if is_vertical else (1280, 720)
    else:
        rw, rh = (1080, 1920) if is_vertical else (1920, 1080)
    fps = int(ov.get("fps") or (24 if "cinematic" in low_prompt or "animation" in low_prompt else 30))
    duration_s = float(ov.get("duration") or intent.duration_seconds)

    # Choose optimal primary engine honestly
    if "3d_animation" in required_caps:
        primary_engine = "blender" if engines["blender"]["available"] else "python_software_3d"
    elif "lyric_synchronization" in required_caps:
        primary_engine = "lyric_video_studio_ffmpeg"
    elif "video_editing" in required_caps:
        primary_engine = "ffmpeg"
    else:
        primary_engine = "python_procedural"

    # Build strict dependency-aware execution DAG
    tasks = [
        {"id": "t1_understand", "capability": "prompt_understanding", "skill": "creative-director", "engine": "local_parser", "depends_on": [], "status": "pending", "retries": 0, "max_retries": 1},
        {"id": "t2_inspect_inputs", "capability": "input_detection", "skill": "social-export-qa", "engine": "ffprobe", "depends_on": ["t1_understand"], "status": "pending", "retries": 0, "max_retries": 1},
        {"id": "t3_plan_and_script", "capability": "storyboard", "skill": "creative-director", "engine": "python_procedural", "depends_on": ["t2_inspect_inputs"], "status": "pending", "retries": 0, "max_retries": 2},
        {"id": "t4_produce", "capability": required_caps[0], "skill": selected_skills[0]["id"] if selected_skills else "creative-director", "engine": primary_engine, "depends_on": ["t3_plan_and_script"], "status": "pending", "retries": 0, "max_retries": 2},
        {"id": "t5_qa_validate", "capability": "qa_validation", "skill": "social-export-qa", "engine": "ffprobe", "depends_on": ["t4_produce"], "status": "pending", "retries": 0, "max_retries": 1},
    ]

    return {
        "schema_version": "22.0.0",
        "prompt": prompt,
        "language": lang,
        "routing_case": routing_case,
        "intent": intent.to_dict(),
        "input_files": files,
        "required_capabilities": sorted(set(required_caps)),
        "selected_skills": selected_skills,
        "primary_engine": primary_engine,
        "engines_snapshot": {k: v["available"] for k, v in engines.items()},
        "render_settings": {"resolution": [rw, rh], "aspect": "9:16" if rh > rw else "16:9", "fps": fps, "duration_s": duration_s, "quality": ov.get("quality", "Automatic"), "offline": bool(ov.get("offline", False)), "cost_budget_inr": 0},
        "hardware": hw.to_dict(),
        "execution_graph": {"tasks": tasks},
    }
