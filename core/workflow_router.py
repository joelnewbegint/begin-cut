"""Intelligent workflow router and capability registry for BEGIN CUT.

Loads only the internal modules and rendering engines required for a job so
AI hosts never have to ingest unrelated third-party instructions.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional

from core.dependency_manager import check_all_dependencies
from core.hardware_detector import detect_hardware, resolve_render_profile
from core.intent_detector import DetectedIntent


@dataclass
class WorkflowPlan:
    workflow_id: str
    intent: Dict[str, Any]
    selected_modules: List[str]
    primary_engine: str
    fallback_engine: str
    adapters: List[str]
    color_preset: str
    bgm_style: str
    transitions: List[str]
    camera_moves: List[str]
    subtitle_mode: str
    render_profile: Dict[str, Any]
    hardware_summary: Dict[str, Any]
    notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _select_color_preset(intent: DetectedIntent) -> str:
    style = intent.style_id
    genre = intent.genre
    if genre in ("thriller", "crime_investigation"):
        return "dark_crime" if genre == "crime_investigation" else "cool_thriller"
    if genre == "horror":
        return "dark_crime"
    if style in ("vintage-documentary", "torn-newspaper", "historical-storytelling"):
        return "vintage_film"
    if style in ("traditional-tamil-artwork", "indian-folk-art-animation"):
        return "traditional_indian_cinema"
    if style in ("golden-kinetic-typography", "product-commercial"):
        return "golden_hour"
    if style in ("cyberpunk", "neon-typography"):
        return "teal_and_orange"
    if genre == "documentary":
        return "muted_documentary"
    if genre in ("children_story", "comedy"):
        return "natural_daylight"
    return "cinematic_warm"


def _select_bgm(intent: DetectedIntent) -> str:
    if intent.genre in ("thriller", "crime_investigation", "horror"):
        return "suspense_pulse"
    if intent.genre in ("historical_documentary", "documentary"):
        return "docu_ambient"
    if intent.genre in ("comedy", "children_story"):
        return "playful_bounce"
    if intent.style_id in ("cyberpunk", "neon-typography", "technology-explainer"):
        return "tech_minimal"
    if intent.genre in ("poetic_story", "cultural"):
        return "warm_drone"
    return "editorial_pulse"


def _select_transitions(intent: DetectedIntent) -> List[str]:
    if intent.style_id in ("paper-collage", "torn-newspaper"):
        return ["paper_tear", "page_turn", "cross_dissolve"]
    if intent.genre in ("thriller", "crime_investigation"):
        return ["fade", "glitch", "film_burn", "cross_dissolve"]
    if intent.genre == "comedy":
        return ["whip_pan", "slide", "zoom_in"]
    if intent.genre in ("historical_documentary", "documentary"):
        return ["cross_dissolve", "ink_spread", "circular_reveal"]
    if intent.style_id in ("3d-isometric-animation", "low-poly-3d"):
        return ["zoom_in", "parallax_reveal", "cross_dissolve"]
    return ["fade", "cross_dissolve", "slide"]


def _select_cameras(intent: DetectedIntent) -> List[str]:
    if intent.genre in ("thriller", "crime_investigation", "horror"):
        return ["push_in", "dutch_angle", "handheld", "dramatic_reveal"]
    if intent.style_id in ("3d-isometric-animation", "low-poly-3d"):
        return ["orbit", "crane_shot", "dolly_in", "aerial_reveal"]
    if intent.genre in ("historical_documentary", "documentary"):
        return ["pan", "parallax_movement", "dolly_out", "tracking_shot"]
    if intent.genre in ("comedy", "children_story"):
        return ["wide_establishing", "push_in", "pan"]
    return ["dolly_in", "pan", "parallax_movement", "pull_out"]


def route_workflow(
    intent: DetectedIntent,
    mode: Optional[str] = None,
    overrides: Optional[Dict[str, Any]] = None,
    deps: Optional[Dict[str, Any]] = None,
) -> WorkflowPlan:
    ov = dict(overrides or {})
    dep_report = deps or check_all_dependencies()
    hw = detect_hardware()
    engines = dep_report.get("engines", {})

    modules: List[str] = ["scriptwriter", "storyboard", "scene_director", "export"]
    adapters: List[str] = []
    notes: List[str] = []

    if intent.intent == "edit_video":
        workflow_id = "video_editing_pipeline"
        modules.extend(["video_editor", "audio_editor", "color_grading", "subtitles", "transitions", "sound_design"])
    elif intent.intent == "add_subtitles":
        workflow_id = "subtitle_and_audio_pipeline"
        modules.extend(["subtitles", "typography", "audio_editor"])
    elif intent.genre in ("thriller", "crime_investigation", "horror"):
        workflow_id = "cinematic_thriller_pipeline"
        modules.extend([
            "documentary", "collage_animation", "transitions", "color_grading",
            "sound_design", "audio_editor", "typography", "subtitles", "thumbnails",
        ])
        adapters.extend(["vox_collage", "doorless"])
        if intent.language in ("ta", "tanglish"):
            adapters.append("tamil_collage")
    elif intent.style_id in ("stickman-animation",):
        workflow_id = "stickman_animation_pipeline"
        modules.extend(["character_animation", "stickman", "sound_design", "typography", "subtitles", "transitions"])
        adapters.append("omni_animate")
    elif intent.style_id in ("3d-isometric-animation", "low-poly-3d", "architectural-visualization"):
        workflow_id = "3d_isometric_pipeline"
        modules.extend(["animation_3d", "motion_graphics", "color_grading", "sound_design", "typography", "subtitles"])
        adapters.extend(["doorless", "omni_animate"])
    elif intent.style_id in ("paper-collage", "torn-newspaper", "mixed-media-animation"):
        workflow_id = "paper_collage_pipeline"
        modules.extend(["collage_animation", "documentary", "transitions", "sound_design", "typography", "subtitles"])
        adapters.extend(["tamil_collage", "vox_collage"])
    elif intent.genre in ("documentary", "historical_documentary"):
        workflow_id = "documentary_pipeline"
        modules.extend(["documentary", "motion_graphics", "transitions", "color_grading", "sound_design", "typography", "subtitles"])
        adapters.extend(["doorless", "vox_collage"])
    else:
        workflow_id = "universal_animation_pipeline"
        modules.extend(["motion_graphics", "character_animation", "transitions", "color_grading", "sound_design", "typography", "subtitles"])
        adapters.append("doorless")

    # Language-specific modules
    if intent.language in ("ta", "tanglish", "hi", "te", "ml", "kn"):
        if "typography" not in modules:
            modules.append("typography")
        if "subtitles" not in modules:
            modules.append("subtitles")
        if "tamil_collage" not in adapters and intent.language in ("ta", "tanglish"):
            adapters.append("tamil_collage")

    # Engine selection with strict fallback
    wants_3d = intent.style_id in ("3d-isometric-animation", "low-poly-3d", "architectural-visualization", "scientific-visualization")
    if ov.get("engine"):
        primary_engine = str(ov["engine"])
        fallback_engine = "python_procedural"
    elif wants_3d and engines.get("threejs"):
        primary_engine = "threejs"
        fallback_engine = "python_procedural"
    elif engines.get("python_procedural"):
        primary_engine = "python_procedural"
        fallback_engine = "ffmpeg"
    elif engines.get("canvas"):
        primary_engine = "canvas"
        fallback_engine = "ffmpeg"
    else:
        primary_engine = "ffmpeg"
        fallback_engine = "ffmpeg"

    if wants_3d and not engines.get("blender"):
        notes.append("Blender not installed; using Three.js / Python procedural isometric 3D engine.")
    if "vox_collage" in adapters and not engines.get("unsora_mcp_optional"):
        notes.append("Using BEGIN CUT local FFmpeg+Python+Canvas+SVG collage engine (Unsora MCP is optional).")

    chosen_mode = (mode or ov.get("mode") or ("ECO" if intent.resolution == "720p" else hw.recommended_mode)).upper()
    custom_render: Dict[str, Any] = {}
    if intent.resolution == "4k":
        custom_render = {"width": 3840, "height": 2160}
    render_profile = resolve_render_profile(mode=chosen_mode, aspect=intent.aspect, custom=custom_render or None, hw=hw)

    subtitle_mode = "bilingual" if intent.language == "tanglish" else ("karaoke" if "subtitles" in intent.requested_features else "srt_burn")
    if ov.get("color_preset"):
        color_preset = str(ov["color_preset"])
    else:
        color_preset = _select_color_preset(intent)

    return WorkflowPlan(
        workflow_id=workflow_id,
        intent=intent.to_dict(),
        selected_modules=sorted(set(modules)),
        primary_engine=primary_engine,
        fallback_engine=fallback_engine,
        adapters=sorted(set(adapters)),
        color_preset=color_preset,
        bgm_style=str(ov.get("bgm_style") or _select_bgm(intent)),
        transitions=_select_transitions(intent),
        camera_moves=_select_cameras(intent),
        subtitle_mode=subtitle_mode,
        render_profile=render_profile,
        hardware_summary={
            "os": hw.os_name,
            "cpus": hw.cpu_count,
            "ram_mb": hw.ram_total_mb,
            "gpus": [g.name for g in hw.gpus],
            "recommended_encoder": hw.recommended_encoder,
        },
        notes=notes,
    )
