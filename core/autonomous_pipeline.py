"""End-to-end Autonomous Production Pipeline (`begin-cut generate "..."`).

Executes ONE natural-language prompt through:
  understand -> inspect files -> discover skills -> select skills -> plan DAG ->
  render real preview/final MP4 -> validate via FFprobe -> save project_memory.json
"""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Dict, List, Optional

from core.orchestrator import BeginCutOrchestrator
from core.quality_checker import validate_video
from core.universal_director import build_autonomous_plan
from modules.animation_3d.director import plan_3d_production
from modules.animation_3d.director.renderer_3d import render_3d_scene_mp4


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "project").lower()).strip("-")
    return (s[:42] or "auto-project")


def autonomous_generate(
    prompt: str,
    root_dir: str,
    inputs: Optional[List[str]] = None,
    project_path: Optional[str] = None,
    overrides: Optional[Dict[str, Any]] = None,
    preview_only: bool = False,
    out_mp4: Optional[str] = None,
    extra_skill_dirs: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Run the full autonomous production workflow and persist all 9+ project JSON manifests."""
    t0 = time.time()
    ov = dict(overrides or {})
    plan = build_autonomous_plan(prompt, root_dir, inputs=inputs, project_path=project_path, overrides=ov, extra_skill_dirs=extra_skill_dirs)

    ts = time.strftime("%Y%m%d_%H%M%S")
    proj_dir = project_path or os.path.join(root_dir, "projects", f"auto_{ts}_{_slugify(prompt)}")
    for sub in ("final", "previews", "scenes", "raw-clips", "animations", "characters", "assets", "audio/narration", "audio/dialogue", "audio/sound-effects", "subtitles", "thumbnails", "editable-project"):
        os.makedirs(os.path.join(proj_dir, sub), exist_ok=True)

    log: List[Dict[str, Any]] = [{"t": round(time.time() - t0, 3), "stage": "understand_and_plan", "routing_case": plan["routing_case"]}]
    rw, rh = plan["render_settings"]["resolution"]
    if preview_only:
        rw, rh = (480, 854) if rh > rw else (854, 480)
    fps = int(plan["render_settings"]["fps"])
    dur = float(plan["render_settings"]["duration_s"])
    final_mp4 = os.path.abspath(out_mp4) if out_mp4 else os.path.join(proj_dir, "final", "final_video.mp4")

    # Mark tasks executed honestly as they run
    tasks = plan["execution_graph"]["tasks"]
    tasks[0]["status"] = "completed"
    tasks[1]["status"] = "completed"
    tasks[2]["status"] = "completed"

    render_result: Dict[str, Any] = {}
    rcase = plan["routing_case"]
    try:
        if rcase == "case_9_3d_animation" or ("3d_animation" in plan["required_capabilities"] and rcase != "case_15_multi_category"):
            p3d = plan_3d_production(prompt, os.path.join(proj_dir, "editable-project"), render_mode="ECO" if preview_only else "BALANCED", duration_s=dur, resolution=[rw, rh], fps=fps)
            t3d_txt = "தங்கமே" if plan["language"] == "ta" else ""
            render_result = render_3d_scene_mp4(p3d["preset"], final_mp4, width=rw, height=rh, fps=fps, duration_s=dur, style_id=p3d["style"]["id"], title_text=prompt[:40], tamil_3d_text=t3d_txt, out_thumbnail=os.path.join(proj_dir, "thumbnails", "poster.webp"))
            log.append({"t": round(time.time() - t0, 3), "stage": "render_3d", "preset": p3d["preset"], "engine": "python_software_3d"})
        elif rcase == "case_3_raw_video_clips" or rcase == "case_4_song_and_video":
            vid_in = next((f["path"] for f in plan["input_files"] if f["category"] == "video" and f["exists"]), None)
            if vid_in:
                orch = BeginCutOrchestrator(os.path.join(root_dir, "projects"))
                render_result = orch.edit_video(vid_in, out_mp4=final_mp4, color_preset="cinematic_warm", target_aspect=plan["render_settings"]["aspect"])
                log.append({"t": round(time.time() - t0, 3), "stage": "edit_video", "input": vid_in})
            else:
                orch = BeginCutOrchestrator(os.path.join(root_dir, "projects"))
                render_result = orch.create_video(prompt=prompt, out_mp4=final_mp4, mode="ECO" if preview_only else "BALANCED", overrides={"duration": dur, "aspect": plan["render_settings"]["aspect"], "language": plan["language"]})
        else:
            orch = BeginCutOrchestrator(os.path.join(root_dir, "projects"))
            audio_in = next((f["path"] for f in plan["input_files"] if f["category"] == "audio" and f["exists"]), None)
            script_in = next((f["path"] for f in plan["input_files"] if f["category"] == "text" and f["exists"]), None)
            render_result = orch.create_video(
                prompt=prompt, script_path=script_in, audio_path=audio_in,
                out_mp4=final_mp4, mode="ECO" if preview_only else "BALANCED",
                overrides={"duration": dur, "aspect": plan["render_settings"]["aspect"], "language": plan["language"], "style_id": ov.get("style")},
            )
            log.append({"t": round(time.time() - t0, 3), "stage": "orchestrator_create", "engine": "python_procedural"})
        tasks[3]["status"] = "completed"
    except Exception as exc:
        tasks[3]["status"] = "failed"
        log.append({"t": round(time.time() - t0, 3), "stage": "error", "message": str(exc)})
        raise

    qa = validate_video(final_mp4, expected_duration=dur, require_audio=False, report_path=os.path.join(proj_dir, "qa_report.json"))
    tasks[4]["status"] = "completed" if qa["passed"] else "qa_warning"

    memory = {
        "prompt": prompt,
        "language": plan["language"],
        "routing_case": rcase,
        "selected_skills": [s["id"] for s in plan["selected_skills"]],
        "primary_engine": plan["primary_engine"],
        "last_video": final_mp4,
        "last_render_elapsed_s": round(time.time() - t0, 2),
        "history": [{"timestamp": ts, "prompt": prompt, "video": final_mp4}],
    }
    artifacts = {
        "production_plan.json": plan,
        "selected_skills.json": {"skills": plan["selected_skills"]},
        "execution_graph.json": plan["execution_graph"],
        "asset_manifest.json": {"inputs": plan["input_files"], "output_video": final_mp4},
        "scene_manifest.json": {"duration_s": dur, "fps": fps, "resolution": [rw, rh]},
        "timeline.json": {"duration_s": dur, "fps": fps, "resolution": [rw, rh], "output": final_mp4},
        "task_status.json": {"tasks": tasks},
        "render_settings.json": plan["render_settings"],
        "execution_log.json": {"events": log},
        "project_memory.json": memory,
        "asset_licenses.json": {"default_budget_inr": 0, "assets": "procedural_or_user_supplied"},
    }
    for fn, payload in artifacts.items():
        with open(os.path.join(proj_dir, fn), "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)

    q_md = f"# Quality Report\n\n- Prompt: `{prompt}`\n- Routing Case: `{rcase}`\n- Output: `{final_mp4}`\n- Resolution: `{rw}x{rh}` @ `{fps} FPS`\n- QA Passed: `{qa['passed']}`\n- Issues: `{qa['issues']}`\n- Warnings: `{qa['warnings']}`\n"
    with open(os.path.join(proj_dir, "quality_report.md"), "w", encoding="utf-8") as fh:
        fh.write(q_md)

    return {
        "project_dir": os.path.abspath(proj_dir),
        "video_path": final_mp4,
        "routing_case": rcase,
        "language": plan["language"],
        "selected_skills": [s["id"] for s in plan["selected_skills"]],
        "primary_engine": plan["primary_engine"],
        "elapsed_s": round(time.time() - t0, 2),
        "qa": qa,
    }
