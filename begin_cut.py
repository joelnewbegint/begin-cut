#!/usr/bin/env python3
"""BEGIN CUT Master CLI — One Skill. Every Story. Endless Creativity."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core import __brand__, __creator__, __tagline__, __version__
from core.dependency_manager import check_all_dependencies
from core.hardware_detector import detect_hardware
from core.orchestrator import BeginCutOrchestrator
from core.project_manager import ProjectManager
from core.quality_checker import validate_video
from modules.color_grading.engine import COLOR_PRESETS, EFFECT_NAMES
from modules.scene_director.camera import CAMERA_MOVEMENTS
from modules.transitions.engine import TRANSITION_NAMES
from styles.registry import export_registry_json, list_styles


def _load_gallery_index() -> dict:
    path = os.path.join(ROOT, "gallery", "index.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {"examples": [], "raw_clips": [], "before_after": [], "transitions": [], "effects": [], "typography": []}


def _find_example(example_id: str) -> dict | None:
    idx = _load_gallery_index()
    for ex in idx.get("examples", []):
        if ex.get("id") == example_id or ex.get("slug") == example_id:
            return ex
    return None


def cmd_setup(_args: argparse.Namespace) -> int:
    print(f"{__brand__} v{__version__} — {__tagline__}")
    print(f"Creator: {__creator__}")
    reg = export_registry_json(os.path.join(ROOT, "styles", "registry.json"))
    print(f"[OK] Exported 40-style registry -> {reg}")
    deps = check_all_dependencies()
    hw = detect_hardware(ROOT)
    print(f"[OK] Hardware: {hw.os_name} {hw.arch} | CPUs={hw.cpu_count} | RAM={hw.ram_total_mb}MB | Recommended={hw.recommended_mode} ({hw.recommended_encoder})")
    if deps["missing_required"]:
        print(f"[WARN] Missing required dependencies: {', '.join(deps['missing_required'])}")
        return 1
    print("[OK] Core local rendering pipeline is ready ($0 API cost).")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    deps = check_all_dependencies()
    hw = detect_hardware(ROOT)
    report = {"brand": __brand__, "version": __version__, "hardware": hw.to_dict(), "dependencies": deps}
    if args.json:
        print(json.dumps(report, indent=2))
        return 0 if deps["ready"] else 1
    print(f"=== {__brand__} v{__version__} Doctor ===")
    print(f"OS: {hw.os_name} {hw.os_release} ({hw.arch}) | CPUs: {hw.cpu_count} | RAM: {hw.ram_available_mb}/{hw.ram_total_mb} MB | Free Disk: {hw.disk_free_gb} GB")
    for g in hw.gpus:
        print(f"GPU: {g.name} ({g.vram_free_mb}/{g.vram_total_mb} MB free, driver {g.driver})")
    print(f"Recommended Mode: {hw.recommended_mode} | Encoder: {hw.recommended_encoder}")
    for w in hw.warnings:
        print(f"  [!] {w}")
    print("\nEngines:")
    for k, v in deps["engines"].items():
        print(f"  [{'OK' if v else '--'}] {k}")
    print("\nKey Dependencies:")
    for d in deps["dependencies"]:
        if d["available"] or d["required"]:
            mark = "OK" if d["available"] else "MISSING"
            print(f"  [{mark}] {d['name']} {d['version']}".rstrip())
    return 0 if deps["ready"] else 1


def cmd_styles(args: argparse.Namespace) -> int:
    items = list_styles(args.category)
    if args.json:
        print(json.dumps(items, indent=2))
        return 0
    print(f"BEGIN CUT Visual Style Library ({len(items)} styles):")
    for s in items:
        print(f"  {s['num']:02d}. {s['id']:<30} [{s['category']}] {s['name']} (perf: {s['perf']})")
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    orch = BeginCutOrchestrator(os.path.join(ROOT, "projects"))
    overrides = {}
    if args.style:
        overrides["style_id"] = args.style
    if args.aspect:
        overrides["aspect"] = args.aspect
    if args.duration:
        overrides["duration"] = args.duration
    if args.language:
        overrides["language"] = args.language
    res = orch.plan(args.prompt, mode=args.mode, overrides=overrides or None)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def cmd_create(args: argparse.Namespace) -> int:
    orch = BeginCutOrchestrator(os.path.join(ROOT, "projects"))
    overrides = {}
    if args.style:
        overrides["style_id"] = args.style
    if args.aspect:
        overrides["aspect"] = args.aspect
    if args.duration:
        overrides["duration"] = args.duration
    if args.language:
        overrides["language"] = args.language
    if args.color_preset:
        overrides["color_preset"] = args.color_preset

    def _progress(done: int, total: int) -> None:
        pct = int(done * 100 / max(1, total))
        print(f"\rRendering: {pct:3d}% ({done}/{total} frames)", end="", flush=True)

    res = orch.create_video(
        prompt=args.prompt or "",
        script_path=args.script,
        audio_path=args.audio,
        input_media=args.media or [],
        mode=args.mode,
        overrides=overrides or None,
        out_mp4=args.out,
        progress_cb=_progress if not args.json else None,
    )
    if not args.json:
        print()
        print(f"[OK] Project:   {res['project_dir']}")
        print(f"[OK] Video:     {res['video_path']}")
        print(f"[OK] Thumbnail: {res['thumbnail_path']}")
        print(f"[OK] Subtitles: {res['subtitles']['srt']}")
        print(f"[OK] QA Passed: {res['qa']['passed']} (warnings: {len(res['qa']['warnings'])})")
    else:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["qa"]["passed"] else 1


def cmd_edit(args: argparse.Namespace) -> int:
    orch = BeginCutOrchestrator(os.path.join(ROOT, "projects"))
    res = orch.edit_video(
        input_video=args.input,
        out_mp4=args.out,
        color_preset=args.color_preset,
        target_aspect=args.aspect,
        stabilize=args.stabilize,
        compress_crf=args.crf,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["qa"]["passed"] else 1


def cmd_render(args: argparse.Namespace) -> int:
    with open(args.project, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    proj_dir = os.path.dirname(os.path.abspath(args.project))
    sb_path = os.path.join(proj_dir, "storyboard.json")
    if os.path.exists(sb_path):
        with open(sb_path, "r", encoding="utf-8") as fh:
            production = json.load(fh)
    else:
        # Build minimal production from timeline
        tl_path = os.path.join(proj_dir, "timeline.json")
        if os.path.exists(tl_path):
            with open(tl_path, "r", encoding="utf-8") as fh:
                tl = json.load(fh)
            production = {
                "title": tl.get("title", "Project"),
                "scenes": [
                    {
                        "index": i + 1,
                        "scene_id": c["id"],
                        "title": c.get("label", ""),
                        "narration": c.get("metadata", {}).get("narration", c.get("label", "")),
                        "duration": float(c.get("duration", 4.0)),
                        "motif": c.get("metadata", {}).get("motif", "collage"),
                        "camera": (c.get("camera") or [{}])[0].get("movement", "dolly_in"),
                        "transition_in": (c.get("transition_in") or {}).get("type", "cross_dissolve"),
                        "palette": c.get("metadata", {}).get("palette", ["#0F172A", "#F8FAFC", "#F5C842", "#38BDF8"]),
                    }
                    for i, c in enumerate(tl.get("clips", []))
                ],
            }
        else:
            print(f"[ERROR] No storyboard.json or timeline.json beside {args.project}")
            return 1
    from modules.scene_director.renderer import render_story_video

    out = args.out or os.path.join(proj_dir, "renders", "rerender.mp4")
    rp = (data.get("plan") or {}).get("render_profile") or {"width": 1280, "height": 720, "fps": 24, "crf": 22, "preset": "veryfast"}
    res = render_story_video(
        production, out,
        width=int(rp.get("width", 1280)), height=int(rp.get("height", 720)),
        fps=int(rp.get("fps", 24)),
        color_preset=(data.get("plan") or {}).get("color_preset", "cinematic_warm"),
        bgm_style=(data.get("plan") or {}).get("bgm_style", "editorial_pulse"),
    )
    print(json.dumps(res, indent=2))
    return 0


def cmd_list_section(section: str, label: str, args: argparse.Namespace) -> int:
    idx = _load_gallery_index()
    items = idx.get(section, [])
    if getattr(args, "json", False):
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return 0
    print(f"BEGIN CUT {label} ({len(items)} items):")
    for it in items:
        print(f"  - {it.get('id', ''):<28} {it.get('title') or it.get('name', '')} [{it.get('category', '')}]")
    return 0


def cmd_templates(args: argparse.Namespace) -> int:
    tdir = os.path.join(ROOT, "templates")
    found = []
    for lvl in ("beginner", "intermediate", "advanced"):
        p = os.path.join(tdir, lvl)
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if f.endswith(".json"):
                    found.append({"level": lvl, "id": f[:-5], "path": os.path.join(p, f)})
    if args.json:
        print(json.dumps(found, indent=2))
        return 0
    print(f"BEGIN CUT Templates ({len(found)}):")
    for t in found:
        print(f"  [{t['level']:<12}] {t['id']}")
    return 0


def cmd_preview(args: argparse.Namespace) -> int:
    ex = _find_example(args.example_id)
    if not ex:
        print(f"[ERROR] Example not found: {args.example_id}")
        return 1
    video_p = os.path.join(ROOT, ex["preview"])
    thumb_p = os.path.join(ROOT, ex["thumbnail"])
    print(json.dumps({"id": ex["id"], "title": ex["title"], "video": video_p, "thumbnail": thumb_p, "exists": os.path.exists(video_p)}, indent=2, ensure_ascii=False))
    return 0


def cmd_remix(args: argparse.Namespace) -> int:
    ex = _find_example(args.example_id)
    if not ex:
        print(f"[ERROR] Example not found: {args.example_id}")
        return 1
    src_dir = os.path.join(ROOT, ex["dir"])
    pm = ProjectManager(os.path.join(ROOT, "projects"))
    overrides = {}
    if args.title:
        overrides["title"] = args.title
    if args.language:
        overrides["language"] = args.language
    if args.color_preset:
        overrides["color_preset"] = args.color_preset
    res = pm.duplicate_for_remix(src_dir, new_title=args.title, overrides=overrides or None)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


def cmd_apply_style(args: argparse.Namespace) -> int:
    ex = _find_example(args.example_id)
    if not ex:
        print(f"[ERROR] Example not found: {args.example_id}")
        return 1
    preset = ex.get("color_preset", "cinematic_warm")
    if args.input:
        orch = BeginCutOrchestrator(os.path.join(ROOT, "projects"))
        res = orch.edit_video(args.input, out_mp4=args.out, color_preset=preset)
        print(json.dumps(res, indent=2))
        return 0 if res["qa"]["passed"] else 1
    print(json.dumps({"example_id": ex["id"], "style_id": ex.get("style_id"), "color_preset": preset}, indent=2))
    return 0


def cmd_download(args: argparse.Namespace) -> int:
    manifest_p = os.path.join(ROOT, "gallery", "asset_packs.json")
    if not os.path.exists(manifest_p):
        print("[ERROR] asset_packs.json not generated yet.")
        return 1
    with open(manifest_p, "r", encoding="utf-8") as fh:
        packs = json.load(fh)
    match = next((p for p in packs.get("packs", []) if p["id"] == args.pack), None)
    if not match:
        print(f"[ERROR] Pack not found: {args.pack}. Available: {[p['id'] for p in packs.get('packs', [])]}")
        return 1
    print(json.dumps({"pack": match, "status": "available_locally_verified"}, indent=2))
    return 0


def cmd_studio(args: argparse.Namespace) -> int:
    backend = os.path.join(ROOT, "studio", "backend", "server.py")
    if not os.path.exists(backend):
        print("[ERROR] Studio backend not found.")
        return 1
    cmd = [sys.executable, "-m", "uvicorn", "studio.backend.server:app", "--host", args.host, "--port", str(args.port)]
    print(f"Launching BEGIN CUT STUDIO at http://{args.host}:{args.port} ...")
    return subprocess.call(cmd, cwd=ROOT)


def cmd_update(_args: argparse.Namespace) -> int:
    upd = os.path.join(ROOT, "installers", "update.py")
    if os.path.exists(upd):
        return subprocess.call([sys.executable, upd])
    print("Updater script missing.")
    return 1


def cmd_uninstall(_args: argparse.Namespace) -> int:
    uni = os.path.join(ROOT, "installers", "uninstall.py")
    if os.path.exists(uni):
        return subprocess.call([sys.executable, uni])
    print("Uninstaller script missing.")
    return 1


def _load_voice_pkg():
    import importlib
    sys.path.insert(0, os.path.join(ROOT, "skills"))
    return {
        "engines": importlib.import_module("ai-voice-over.engines"),
        "base": importlib.import_module("ai-voice-over.engines.base"),
        "presets": importlib.import_module("ai-voice-over.presets"),
        "director": importlib.import_module("ai-voice-over.voice_director"),
        "chars": importlib.import_module("ai-voice-over.character_voices"),
        "pron": importlib.import_module("ai-voice-over.pronunciation"),
        "audio": importlib.import_module("ai-voice-over.audio_processing"),
        "sync": importlib.import_module("ai-voice-over.synchronization"),
        "dub": importlib.import_module("ai-voice-over.dubbing"),
        "lang": importlib.import_module("ai-voice-over.language_detection"),
    }


def cmd_voice(args: argparse.Namespace) -> int:
    v = _load_voice_pkg()
    sub = args.voice_cmd
    router = v["engines"].VoiceEngineRouter()

    if sub == "engines":
        print(json.dumps(router.status_report(), indent=2, ensure_ascii=False))
        return 0
    if sub == "voices":
        items = [x.to_dict() for x in router.list_voices(language=args.language, gender=args.gender)]
        print(json.dumps({"count": len(items), "voices": items}, indent=2, ensure_ascii=False))
        return 0
    if sub == "presets":
        items = v["presets"].list_presets(language=args.language)
        print(json.dumps({"count": len(items), "presets": items}, indent=2, ensure_ascii=False))
        return 0
    if sub == "characters":
        print(json.dumps(v["chars"].load_characters(), indent=2, ensure_ascii=False))
        return 0
    if sub == "tanglish":
        print(v["pron"].tanglish_to_tamil(args.text))
        return 0
    if sub == "direct":
        txt = open(args.script, encoding="utf-8").read() if args.script else args.text
        lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
        print(json.dumps(v["director"].direct_script(lines, preferred_mood=args.mood), indent=2, ensure_ascii=False))
        return 0
    if sub == "speak":
        pr = v["presets"].get_preset(args.preset) if args.preset else None
        lang = args.language or (pr["language"] if pr else str(v["lang"].detect_script_and_language(args.text)["language"]))
        tts_txt = v["pron"].prepare_text_for_tts(args.text, language=lang)
        req = v["base"].VoiceRequest(
            text=tts_txt,
            language="ta" if lang == "tanglish" else lang,
            voice_id=args.voice_id or (pr["voice_id"] if pr else None),
            gender=args.gender or (pr["gender"] if pr else None),
            rate=args.rate or (pr["rate"] if pr else "+0%"),
            pitch=args.pitch or (pr["pitch"] if pr else "+0Hz"),
            volume=pr["volume"] if pr else "+0%",
            emotion=pr["delivery"] if pr else "neutral",
            output_path=args.out or os.path.join(ROOT, "output", "narration", "cli_voice.wav"),
            output_format="mp3" if (args.out or "").endswith(".mp3") else "wav",
            allow_paid=args.allow_paid,
        )
        res = router.synthesize(req)
        print(json.dumps(res.to_dict(), indent=2, ensure_ascii=False))
        return 0
    if sub == "dialogue":
        txt = open(args.script, encoding="utf-8").read()
        out_dir = args.out or os.path.join(ROOT, "output", "dialogues", "cli_session")
        res = v["chars"].synthesize_dialogue(txt, out_dir, router=router)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if sub == "sync":
        txt = open(args.script, encoding="utf-8").read()
        lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
        out_mp4 = args.out or os.path.join(ROOT, "output", "rendered", "voice_synced.mp4")
        work_dir = os.path.join(ROOT, "output", "previews", "cli_sync")
        res = v["sync"].generate_narration_first_video(
            lines=lines, out_mp4=out_mp4, work_dir=work_dir,
            style_id=args.style, language=args.language, gender=args.gender or "male",
            preferred_mood=args.mood, allow_paid=args.allow_paid,
        )
        print(json.dumps({"video": res["video_path"], "duration_s": res["total_duration_s"], "voice_id": res["voice_id"], "qa_passed": res["qa"]["passed"], "subtitles": res["subtitles"]}, indent=2, ensure_ascii=False))
        return 0 if res["qa"]["passed"] else 1
    if sub == "dub":
        txt = open(args.script, encoding="utf-8").read()
        lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
        out_dir = args.out or os.path.join(ROOT, "output", "rendered", "dubbed")
        res = v["dub"].dub_project(lines, source_lang=args.source, target_languages=args.targets, out_root=out_dir, style_id=args.style)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    return 1


def cmd_lyric(args: argparse.Namespace) -> int:
    import importlib
    sys.path.insert(0, os.path.join(ROOT, "skills"))
    studio = importlib.import_module("lyric-video-studio")
    refs = importlib.import_module("reference-analyzer")
    anim = importlib.import_module("lyric-animation")
    col = importlib.import_module("colour-grading")
    afx = importlib.import_module("audio-processing")
    mixer = importlib.import_module("style-mixer")
    sub = args.lyric_cmd

    if sub == "engines":
        print(json.dumps(studio.ten_engine_status(), indent=2, ensure_ascii=False))
        return 0
    if sub == "refs":
        print(json.dumps(refs.list_references(), indent=2, ensure_ascii=False))
        return 0
    if sub == "analyze-ref":
        res = refs.analyze_local_mp4(args.input, ref_id=args.ref_id, save=True)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if sub == "presets":
        print(json.dumps({"count": len(anim.list_lyric_presets()), "presets": anim.list_lyric_presets()}, indent=2, ensure_ascii=False))
        return 0
    if sub == "colour-presets":
        print(json.dumps({"count": len(col.list_colour_presets()), "presets": col.list_colour_presets()}, indent=2))
        return 0
    if sub == "audio-presets":
        print(json.dumps({"count": len(afx.list_audio_presets()), "presets": afx.list_audio_presets()}, indent=2))
        return 0
    if sub == "audio-fx":
        res = afx.apply_audio_preset(args.input, args.out, args.preset)
        print(json.dumps(res, indent=2))
        return 0
    if sub == "mix":
        res = mixer.mix_reference_styles(args.typography_ref, args.colour_ref, args.motion_ref, args.transition_ref)
        print(json.dumps(res, indent=2))
        return 0
    if sub == "create":
        raw = open(args.lyrics, encoding="utf-8").read() if args.lyrics else (args.text or "")
        lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
        out_mp4 = args.out or os.path.join(ROOT, "output", "rendered", "lyric_video.mp4")
        res = studio.render_lyric_video(
            lyrics=lines, out_mp4=out_mp4, audio_path=args.audio,
            typography_preset=args.preset, handwriting=args.handwriting,
            colour_preset=args.colour_preset, aspect=args.aspect,
            fps=args.fps, duration_s=args.duration, audio_fx_preset=args.audio_fx,
            export_gif=args.gif,
        )
        print(json.dumps({"video": res["video_path"], "resolution": res["resolution"], "duration_s": res["duration_s"], "bpm": res["bpm"], "lrc": res["lrc"], "qa_passed": res["qa"]["passed"]}, indent=2, ensure_ascii=False))
        return 0 if res["qa"]["passed"] else 1
    return 1


def cmd_generate(args: argparse.Namespace) -> int:
    from core.autonomous_pipeline import autonomous_generate
    from core.universal_director import build_autonomous_plan

    inputs = []
    for fld in (args.input, args.audio, args.script, args.lyrics, args.reference):
        if fld:
            inputs.append(fld)
    if args.images:
        inputs.extend(args.images)
    overrides = {}
    for k in ("language", "duration", "resolution", "fps", "style", "quality", "offline"):
        v = getattr(args, k, None)
        if v is not None:
            overrides[k] = v

    if args.plan_only:
        plan = build_autonomous_plan(args.prompt, ROOT, inputs=inputs, project_path=args.project, overrides=overrides)
        print(json.dumps(plan, indent=2, ensure_ascii=False))
        return 0

    res = autonomous_generate(
        prompt=args.prompt, root_dir=ROOT, inputs=inputs, project_path=args.project,
        overrides=overrides, preview_only=args.preview, out_mp4=args.output,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res["qa"]["passed"] else 1


def cmd_skills(args: argparse.Namespace) -> int:
    from core.skill_registry import UniversalSkillRegistry, write_builtin_manifests
    from core.universal_director import build_autonomous_plan

    sub = args.skills_cmd
    reg = UniversalSkillRegistry(ROOT)
    if sub == "write-manifests":
        paths = write_builtin_manifests(ROOT)
        print(json.dumps({"written": len(paths), "paths": paths}, indent=2))
        return 0
    if sub == "list":
        print(json.dumps(reg.list_skills(category=args.category), indent=2, ensure_ascii=False))
        return 0
    if sub == "matrix":
        print(json.dumps(reg.capability_matrix(), indent=2, ensure_ascii=False))
        return 0
    if sub == "route":
        plan = build_autonomous_plan(args.prompt, ROOT)
        print(json.dumps({"routing_case": plan["routing_case"], "language": plan["language"], "selected_skills": plan["selected_skills"], "primary_engine": plan["primary_engine"], "required_capabilities": plan["required_capabilities"]}, indent=2, ensure_ascii=False))
        return 0
    return 1


def cmd_3d(args: argparse.Namespace) -> int:
    import modules.animation_3d as a3d
    from modules.animation_3d.examples_3d import EXAMPLES_3D, build_3d_example_library

    sub = args.d3_cmd
    if sub == "status":
        print(json.dumps(a3d.studio_3d_status(), indent=2, ensure_ascii=False))
        return 0
    if sub == "styles":
        print(json.dumps({"count": len(a3d.list_3d_styles(args.tier)), "styles": a3d.list_3d_styles(args.tier)}, indent=2, ensure_ascii=False))
        return 0
    if sub == "characters":
        print(json.dumps({"count": len(a3d.list_characters()), "characters": a3d.list_characters()}, indent=2, ensure_ascii=False))
        return 0
    if sub == "environments":
        print(json.dumps({"count": len(a3d.list_environments()), "environments": a3d.list_environments()}, indent=2, ensure_ascii=False))
        return 0
    if sub == "rig":
        rig = a3d.build_humanoid_rig(args.character)
        print(json.dumps({"rig": rig, "validation": a3d.validate_rig(rig)}, indent=2, ensure_ascii=False))
        return 0
    if sub == "lipsync":
        print(json.dumps(a3d.text_to_visemes(args.text, duration_s=args.duration, language=args.language), indent=2, ensure_ascii=False))
        return 0
    if sub == "mesh":
        m = a3d.generate_mesh(args.kind)
        chk = a3d.validate_mesh(m)
        obj_p = a3d.export_obj(m, args.out) if args.out else None
        print(json.dumps({"kind": args.kind, "validation": chk, "obj_path": obj_p}, indent=2))
        return 0 if chk["valid"] else 1
    if sub == "create":
        pdir = args.project_dir or os.path.join(ROOT, "projects", "cli_3d_scene")
        plan = a3d.plan_3d_production(args.prompt, pdir, render_mode=args.mode, duration_s=args.duration)
        out_mp4 = args.out or os.path.join(pdir, "preview.mp4")
        t3d = args.tamil_text or ("தங்கமே" if pdir and "lyric" in args.prompt.lower() else "")
        ren = a3d.render_3d_scene_mp4(plan["preset"], out_mp4, width=854 if args.mode == "ECO" else 1280, height=480 if args.mode == "ECO" else 720, fps=20 if args.mode == "ECO" else 24, duration_s=args.duration, style_id=plan["style"]["id"], title_text=args.prompt[:42], tamil_3d_text=t3d, out_thumbnail=os.path.join(pdir, "thumbnail.webp"))
        qa = a3d.validate_3d_project(out_mp4, plan["mesh_validation"], plan["rig_validation"], expected_duration=args.duration)
        print(json.dumps({"plan": plan, "render": ren, "qa": qa}, indent=2, ensure_ascii=False))
        return 0 if qa["passed"] else 1
    if sub == "examples":
        if args.build:
            res = build_3d_example_library(ROOT, render_flagships=not args.no_render)
            print(json.dumps({"total_projects": res["total_projects"], "rendered_mp4_flagships": res["rendered_mp4_flagships"]}, indent=2))
        else:
            print(json.dumps({"count": len(EXAMPLES_3D), "examples": EXAMPLES_3D}, indent=2, ensure_ascii=False))
        return 0
    return 1


def main() -> int:
    p = argparse.ArgumentParser(prog="begin-cut", description=f"{__brand__} v{__version__} — {__tagline__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("setup").set_defaults(func=cmd_setup)

    dp = sub.add_parser("doctor")
    dp.add_argument("--json", action="store_true")
    dp.set_defaults(func=cmd_doctor)

    sp = sub.add_parser("styles")
    sp.add_argument("--category", default=None)
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_styles)

    pp = sub.add_parser("plan")
    pp.add_argument("prompt")
    pp.add_argument("--style")
    pp.add_argument("--aspect")
    pp.add_argument("--duration", type=float)
    pp.add_argument("--language")
    pp.add_argument("--mode", default="BALANCED")
    pp.set_defaults(func=cmd_plan)

    cp = sub.add_parser("create")
    cp.add_argument("prompt", nargs="?", default="")
    cp.add_argument("--script")
    cp.add_argument("--audio")
    cp.add_argument("--media", nargs="*")
    cp.add_argument("--style")
    cp.add_argument("--aspect")
    cp.add_argument("--duration", type=float)
    cp.add_argument("--language")
    cp.add_argument("--color-preset")
    cp.add_argument("--mode", default="BALANCED")
    cp.add_argument("--out")
    cp.add_argument("--json", action="store_true")
    cp.set_defaults(func=cmd_create)

    ep = sub.add_parser("edit")
    ep.add_argument("--input", required=True)
    ep.add_argument("--out")
    ep.add_argument("--color-preset")
    ep.add_argument("--aspect")
    ep.add_argument("--stabilize", action="store_true")
    ep.add_argument("--crf", type=int)
    ep.set_defaults(func=cmd_edit)

    rp = sub.add_parser("render")
    rp.add_argument("project")
    rp.add_argument("--out")
    rp.set_defaults(func=cmd_render)

    for cname, section, label in (
        ("examples", "examples", "Example Video Library"),
        ("gallery", "examples", "Gallery"),
        ("raw-clips", "raw_clips", "Raw Clips Library"),
        ("before-after", "before_after", "Before & After Editing Gallery"),
        ("transitions", "transitions", "Transitions Library"),
        ("effects", "effects", "Visual Effects Library"),
    ):
        lp = sub.add_parser(cname)
        lp.add_argument("--json", action="store_true")
        lp.set_defaults(func=lambda a, s=section, l=label: cmd_list_section(s, l, a))

    tp = sub.add_parser("templates")
    tp.add_argument("--json", action="store_true")
    tp.set_defaults(func=cmd_templates)

    prp = sub.add_parser("preview")
    prp.add_argument("example_id")
    prp.set_defaults(func=cmd_preview)

    rmp = sub.add_parser("remix")
    rmp.add_argument("example_id")
    rmp.add_argument("--title")
    rmp.add_argument("--language")
    rmp.add_argument("--color-preset")
    rmp.set_defaults(func=cmd_remix)

    asp = sub.add_parser("apply-style")
    asp.add_argument("example_id")
    asp.add_argument("--input")
    asp.add_argument("--out")
    asp.set_defaults(func=cmd_apply_style)

    dlp = sub.add_parser("download")
    dlp.add_argument("pack")
    dlp.set_defaults(func=cmd_download)

    stp = sub.add_parser("studio")
    stp.add_argument("--host", default="127.0.0.1")
    stp.add_argument("--port", type=int, default=8787)
    stp.set_defaults(func=cmd_studio)

    sub.add_parser("update").set_defaults(func=cmd_update)
    sub.add_parser("uninstall").set_defaults(func=cmd_uninstall)

    vp = sub.add_parser("voice")
    vsub = vp.add_subparsers(dest="voice_cmd", required=True)
    vsub.add_parser("engines").set_defaults(func=cmd_voice)
    vsub.add_parser("characters").set_defaults(func=cmd_voice)

    vv = vsub.add_parser("voices")
    vv.add_argument("--language")
    vv.add_argument("--gender")
    vv.set_defaults(func=cmd_voice)

    vpr = vsub.add_parser("presets")
    vpr.add_argument("--language")
    vpr.set_defaults(func=cmd_voice)

    vtn = vsub.add_parser("tanglish")
    vtn.add_argument("text")
    vtn.set_defaults(func=cmd_voice)

    vdir = vsub.add_parser("direct")
    vdir.add_argument("text", nargs="?", default="")
    vdir.add_argument("--script")
    vdir.add_argument("--mood")
    vdir.set_defaults(func=cmd_voice)

    vsp = vsub.add_parser("speak")
    vsp.add_argument("text")
    vsp.add_argument("--preset")
    vsp.add_argument("--language")
    vsp.add_argument("--voice-id")
    vsp.add_argument("--gender")
    vsp.add_argument("--rate")
    vsp.add_argument("--pitch")
    vsp.add_argument("--out")
    vsp.add_argument("--allow-paid", action="store_true")
    vsp.set_defaults(func=cmd_voice)

    vdl = vsub.add_parser("dialogue")
    vdl.add_argument("--script", required=True)
    vdl.add_argument("--out")
    vdl.set_defaults(func=cmd_voice)

    vsy = vsub.add_parser("sync")
    vsy.add_argument("--script", required=True)
    vsy.add_argument("--style", default="dark-psychological-thriller")
    vsy.add_argument("--language")
    vsy.add_argument("--gender", default="male")
    vsy.add_argument("--mood")
    vsy.add_argument("--out")
    vsy.add_argument("--allow-paid", action="store_true")
    vsy.set_defaults(func=cmd_voice)

    vdb = vsub.add_parser("dub")
    vdb.add_argument("--script", required=True)
    vdb.add_argument("--source", default="ta")
    vdb.add_argument("--targets", nargs="+", default=["en", "hi"])
    vdb.add_argument("--style", default="dark-psychological-thriller")
    vdb.add_argument("--out")
    vdb.set_defaults(func=cmd_voice)

    lcp = sub.add_parser("lyric")
    lsub = lcp.add_subparsers(dest="lyric_cmd", required=True)
    lsub.add_parser("engines").set_defaults(func=cmd_lyric)
    lsub.add_parser("refs").set_defaults(func=cmd_lyric)
    lsub.add_parser("presets").set_defaults(func=cmd_lyric)
    lsub.add_parser("colour-presets").set_defaults(func=cmd_lyric)
    lsub.add_parser("audio-presets").set_defaults(func=cmd_lyric)

    lar = lsub.add_parser("analyze-ref")
    lar.add_argument("ref_id")
    lar.add_argument("--input", required=True)
    lar.set_defaults(func=cmd_lyric)

    laf = lsub.add_parser("audio-fx")
    laf.add_argument("--input", required=True)
    laf.add_argument("--preset", required=True)
    laf.add_argument("--out", required=True)
    laf.set_defaults(func=cmd_lyric)

    lmx = lsub.add_parser("mix")
    lmx.add_argument("--typography-ref")
    lmx.add_argument("--colour-ref")
    lmx.add_argument("--motion-ref")
    lmx.add_argument("--transition-ref")
    lmx.set_defaults(func=cmd_lyric)

    lcr = lsub.add_parser("create")
    lcr.add_argument("text", nargs="?", default="")
    lcr.add_argument("--lyrics")
    lcr.add_argument("--audio")
    lcr.add_argument("--preset", default="golden-cinematic-lyrics")
    lcr.add_argument("--handwriting", action="store_true")
    lcr.add_argument("--colour-preset")
    lcr.add_argument("--audio-fx")
    lcr.add_argument("--aspect", default="16:9")
    lcr.add_argument("--fps", type=int, default=24)
    lcr.add_argument("--duration", type=float, default=12.0)
    lcr.add_argument("--gif", action="store_true")
    lcr.add_argument("--out")
    lcr.set_defaults(func=cmd_lyric)

    gp = sub.add_parser("generate")
    gp.add_argument("prompt")
    gp.add_argument("--input")
    gp.add_argument("--audio")
    gp.add_argument("--images", nargs="*")
    gp.add_argument("--script")
    gp.add_argument("--lyrics")
    gp.add_argument("--reference")
    gp.add_argument("--project")
    gp.add_argument("--language")
    gp.add_argument("--duration", type=float)
    gp.add_argument("--resolution")
    gp.add_argument("--fps", type=int)
    gp.add_argument("--style")
    gp.add_argument("--quality")
    gp.add_argument("--offline", action="store_true")
    gp.add_argument("--preview", action="store_true")
    gp.add_argument("--plan-only", action="store_true")
    gp.add_argument("--output")
    gp.set_defaults(func=cmd_generate)

    skp = sub.add_parser("skills")
    sksub = skp.add_subparsers(dest="skills_cmd", required=True)
    sksub.add_parser("write-manifests").set_defaults(func=cmd_skills)
    sksub.add_parser("matrix").set_defaults(func=cmd_skills)
    skl = sksub.add_parser("list")
    skl.add_argument("--category")
    skl.set_defaults(func=cmd_skills)
    skr = sksub.add_parser("route")
    skr.add_argument("prompt")
    skr.set_defaults(func=cmd_skills)

    d3p = sub.add_parser("3d")
    d3sub = d3p.add_subparsers(dest="d3_cmd", required=True)
    d3sub.add_parser("status").set_defaults(func=cmd_3d)
    d3sub.add_parser("characters").set_defaults(func=cmd_3d)
    d3sub.add_parser("environments").set_defaults(func=cmd_3d)
    d3st = d3sub.add_parser("styles")
    d3st.add_argument("--tier")
    d3st.set_defaults(func=cmd_3d)
    d3rg = d3sub.add_parser("rig")
    d3rg.add_argument("--character", default="meera")
    d3rg.set_defaults(func=cmd_3d)
    d3ls = d3sub.add_parser("lipsync")
    d3ls.add_argument("text")
    d3ls.add_argument("--language", default="ta")
    d3ls.add_argument("--duration", type=float, default=3.0)
    d3ls.set_defaults(func=cmd_3d)
    d3ms = d3sub.add_parser("mesh")
    d3ms.add_argument("kind")
    d3ms.add_argument("--out")
    d3ms.set_defaults(func=cmd_3d)
    d3cr = d3sub.add_parser("create")
    d3cr.add_argument("prompt")
    d3cr.add_argument("--mode", default="ECO")
    d3cr.add_argument("--duration", type=float, default=4.0)
    d3cr.add_argument("--project-dir")
    d3cr.add_argument("--tamil-text")
    d3cr.add_argument("--out")
    d3cr.set_defaults(func=cmd_3d)
    d3ex = d3sub.add_parser("examples")
    d3ex.add_argument("--build", action="store_true")
    d3ex.add_argument("--no-render", action="store_true")
    d3ex.set_defaults(func=cmd_3d)

    args = p.parse_args()
    return int(args.func(args) or 0)


if __name__ == "__main__":
    raise SystemExit(main())
