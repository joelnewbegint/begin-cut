"""Central orchestration engine for BEGIN CUT.

Turns any user prompt, script, audio, or footage into a planned, rendered,
validated, editable video project using dynamic internal module dispatch.
"""

from __future__ import annotations

import json
import os
from typing import Any, Callable, Dict, List, Optional

from core.intent_detector import detect_intent
from core.project_manager import ProjectManager
from core.quality_checker import validate_video
from core.timeline_engine import AudioTrack, Timeline, TimelineClip
from core.workflow_router import route_workflow
from modules.scene_director.renderer import render_story_video
from modules.scriptwriter.engine import build_production_package
from modules.subtitles.engine import align_script_to_duration, export_caption_bundle
from modules.video_editor.engine import (
    apply_color_preset_video,
    compress_video,
    convert_aspect_ratio,
    stabilize_video,
)


class BeginCutOrchestrator:
    """Single entry point powering the master skill, CLI, and Studio UI."""

    def __init__(self, projects_root: str = "projects") -> None:
        self.projects = ProjectManager(projects_root)

    def plan(
        self,
        prompt: str,
        input_media: Optional[List[str]] = None,
        mode: Optional[str] = None,
        overrides: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        intent = detect_intent(prompt, input_media=input_media, overrides=overrides)
        workflow = route_workflow(intent, mode=mode, overrides=overrides)
        production = build_production_package(
            intent,
            camera_moves=workflow.camera_moves,
            transitions=workflow.transitions,
        )
        return {
            "intent": intent.to_dict(),
            "workflow": workflow.to_dict(),
            "production": production,
        }

    def create_video(
        self,
        prompt: str,
        script_path: Optional[str] = None,
        audio_path: Optional[str] = None,
        input_media: Optional[List[str]] = None,
        mode: str = "BALANCED",
        overrides: Optional[Dict[str, Any]] = None,
        out_mp4: Optional[str] = None,
        progress_cb: Optional[Callable[[int, int], None]] = None,
    ) -> Dict[str, Any]:
        script_text = None
        if script_path and os.path.exists(script_path):
            with open(script_path, "r", encoding="utf-8") as fh:
                script_text = fh.read().strip()

        media = list(input_media or [])
        if audio_path:
            media.append(audio_path)
        intent = detect_intent(prompt or (script_text or "")[:180], input_media=media, overrides=overrides)
        workflow = route_workflow(intent, mode=mode, overrides=overrides)
        production = build_production_package(
            intent, script_text=script_text,
            camera_moves=workflow.camera_moves,
            transitions=workflow.transitions,
        )
        rp = workflow.render_profile
        tl = Timeline(
            title=production["title"],
            width=rp["width"],
            height=rp["height"],
            fps=rp["fps"],
            aspect=rp["aspect"],
            style_id=production["style"]["id"],
            color_preset=workflow.color_preset,
            language=intent.language,
        )
        for sc in production["scenes"]:
            tl.add_clip(
                TimelineClip(
                    id=sc["scene_id"],
                    scene_id=sc["scene_id"],
                    label=sc["title"],
                    duration=sc["duration"],
                    transition_in={"type": sc["transition_in"], "duration": 0.45},
                    camera=[{"movement": sc["camera"], "easing": "ease_in_out"}],
                    metadata={"motif": sc["motif"], "narration": sc["narration"], "palette": sc["palette"]},
                )
            )
        tl.add_audio(AudioTrack(id="bgm-01", kind="music", label=workflow.bgm_style, duration=production["duration_seconds"], volume=0.30))
        if audio_path:
            tl.add_audio(AudioTrack(id="vo-01", kind="voice", label="Narration", source_path=os.path.abspath(audio_path), duration=production["duration_seconds"], ducking=True))

        proj = self.projects.create_project(
            title=production["title"],
            prompt=prompt,
            plan=workflow.to_dict(),
            timeline=tl,
        )
        proj_dir = proj["path"]

        # Persist script & storyboard
        script_out = os.path.join(proj_dir, "script.txt")
        with open(script_out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(sc["narration"] for sc in production["scenes"]) + "\n")
        with open(os.path.join(proj_dir, "storyboard.json"), "w", encoding="utf-8") as fh:
            json.dump(production, fh, indent=2, ensure_ascii=False)

        # Subtitles (SRT + ASS + VTT + JSON)
        cues = align_script_to_duration([sc["narration"] for sc in production["scenes"]], production["duration_seconds"], lang=intent.language)
        sub_bundle = export_caption_bundle(cues, os.path.join(proj_dir, "subtitles"), lang=intent.language, width=rp["width"], height=rp["height"])
        for c in cues:
            tl.subtitles.append(c)
        tl.save(os.path.join(proj_dir, "timeline.json"))
        self.projects.mark_step(proj_dir, "plan_and_storyboard")

        # Effects selected from intent/style
        effects: List[str] = []
        low = (prompt or "").lower()
        for ef in ("rain", "fog", "snow", "dust", "golden_particles", "film_scratches", "bokeh", "light_rays"):
            if ef.replace("_", " ") in low or ef in low:
                effects.append(ef)
        if intent.genre in ("thriller", "crime_investigation") and "cinematic_black_bars" not in effects:
            effects.append("cinematic_black_bars")

        final_mp4 = os.path.abspath(out_mp4) if out_mp4 else os.path.join(proj_dir, "renders", "final.mp4")
        thumb_webp = os.path.join(proj_dir, "previews", "thumbnail.webp")
        audio_wav = os.path.join(proj_dir, "audio", "mix.wav")

        render_res = render_story_video(
            production=production,
            out_mp4=final_mp4,
            width=rp["width"],
            height=rp["height"],
            fps=rp["fps"],
            color_preset=workflow.color_preset,
            bgm_style=workflow.bgm_style,
            effects=effects,
            subtitles=cues,
            out_thumbnail=thumb_webp,
            out_audio_wav=audio_wav,
            encoder=rp.get("encoder", "libx264"),
            preset=rp.get("preset", "medium"),
            crf=int(rp.get("crf", 20)),
            voice_wav=audio_path,
            progress_cb=progress_cb,
        )
        self.projects.mark_step(proj_dir, "render", outputs={"video": final_mp4, "thumbnail": thumb_webp, "subtitles": sub_bundle["srt"]})

        # Automatic QA gate
        qa = validate_video(
            final_mp4,
            expected_aspect=rp["aspect"],
            expected_duration=production["duration_seconds"],
            subtitles_path=sub_bundle["srt"],
            tamil_text="".join(sc["narration"] for sc in production["scenes"]) if intent.language == "ta" else None,
            report_path=os.path.join(proj_dir, "qa_report.json"),
        )
        self.projects.mark_step(proj_dir, "qa", status="completed" if qa["passed"] else "qa_warning", outputs={"qa_report": os.path.join(proj_dir, "qa_report.json")})

        return {
            "project_id": proj["id"],
            "project_dir": proj_dir,
            "video_path": final_mp4,
            "thumbnail_path": thumb_webp,
            "subtitles": sub_bundle,
            "render": render_res,
            "qa": qa,
            "workflow": workflow.to_dict(),
        }

    def edit_video(
        self,
        input_video: str,
        out_mp4: Optional[str] = None,
        color_preset: Optional[str] = None,
        target_aspect: Optional[str] = None,
        stabilize: bool = False,
        compress_crf: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Non-destructive video editing pipeline (never modifies original input)."""
        if not os.path.exists(input_video):
            raise FileNotFoundError(f"Input video not found: {input_video}")
        proj = self.projects.create_project(title=f"Edit {os.path.basename(input_video)}", prompt=f"Edit {input_video}")
        proj_dir = proj["path"]
        cur = os.path.abspath(input_video)
        steps: List[str] = []

        if stabilize:
            nxt = os.path.join(proj_dir, "cache", "step_stabilized.mp4")
            cur = stabilize_video(cur, nxt)
            steps.append("stabilize")
        if color_preset:
            nxt = os.path.join(proj_dir, "cache", "step_graded.mp4")
            cur = apply_color_preset_video(cur, nxt, preset=color_preset)
            steps.append(f"color_grade:{color_preset}")
        if target_aspect:
            nxt = os.path.join(proj_dir, "cache", "step_aspect.mp4")
            cur = convert_aspect_ratio(cur, nxt, target_aspect=target_aspect)
            steps.append(f"aspect:{target_aspect}")

        final_mp4 = os.path.abspath(out_mp4) if out_mp4 else os.path.join(proj_dir, "renders", "edited.mp4")
        if compress_crf is not None:
            cur = compress_video(cur, final_mp4, crf=compress_crf)
            steps.append(f"compress:{compress_crf}")
        else:
            import shutil

            os.makedirs(os.path.dirname(final_mp4), exist_ok=True)
            shutil.copy2(cur, final_mp4)

        qa = validate_video(final_mp4, expected_aspect=target_aspect, report_path=os.path.join(proj_dir, "qa_report.json"))
        self.projects.mark_step(proj_dir, "edit_complete", status="completed" if qa["passed"] else "qa_warning", outputs={"video": final_mp4})
        return {"project_dir": proj_dir, "source_preserved": os.path.abspath(input_video), "video_path": final_mp4, "steps": steps, "qa": qa}
