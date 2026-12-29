#!/usr/bin/env python3
"""Generate BEGIN CUT AI Cinematic Lyric Video Studio demo library:
- 12 original lyric video demos (with original procedural music beds — zero copyrighted songs!)
- 9:16 Full HD (1080x1920) YouTube Shorts / Reels render test
- Individual 10-engine demos & runnable script scaffolds
- Combined MoviePy 2.x multi-clip showcase video
- Local-MP4 Reference Analyzer & Librosa/PySceneDetect/OpenCV verification
- Before/After slowed+reverb audio FX demo
"""

from __future__ import annotations

import importlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "skills"))

from modules.sound_design.engine import synth_bgm, write_wav_stereo

OUT_DIR = os.path.join(ROOT, "examples", "lyric-demos")
SCAFFOLDS_DIR = os.path.join(OUT_DIR, "engine-scaffolds")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SCAFFOLDS_DIR, exist_ok=True)

# 12 original lyric video demos (100% original Tamil & English lines!)
LYRIC_DEMOS: List[Dict[str, Any]] = [
    {"id": "01-tamil-romantic", "lines": ["மழை நின்ற பின்னும் உன் நினைவு நனைகிறது.", "பொன் விளக்கொளியில் என் மனம் சிரிக்கிறது."], "preset": "golden-cinematic-lyrics", "hw": False, "colour": "golden_romantic", "aspect": "16:9", "dur": 10.0, "bgm": "warm_drone", "gif": True},
    {"id": "02-emotional-heartbreak", "lines": ["பிரிவின் நிழலில் காலம் நின்றது.", "கண்ணீர் துளிகளில் பழைய கனவுகள்."], "preset": "smoke-dissolve-text", "hw": False, "colour": "heartbreak_desaturation", "aspect": "16:9", "dur": 10.0, "bgm": "suspense_pulse"},
    {"id": "03-golden-handwriting", "lines": ["மழை நின்ற பின்னும் உன் நினைவு நனைகிறது.", "காலம் கடந்தாலும் அன்பு என்றும் நிலைக்கும்."], "preset": "floating-tamil-calligraphy", "hw": True, "colour": "moonlight_romance", "aspect": "16:9", "dur": 11.0, "bgm": "warm_drone", "gif": True},
    {"id": "04-slowed-reverb", "lines": ["Soft lights echo through the midnight rain.", "Time slows down inside this quiet frame."], "preset": "dreamy-floating-text", "hw": False, "colour": "moody_blue", "aspect": "16:9", "dur": 10.0, "bgm": "docu_ambient", "audio_fx": "slowed_reverb"},
    {"id": "05-watercolour-animation", "lines": ["Every memory blooms in gentle colour.", "Watercolour skies drift into tomorrow."], "preset": "flower-petal-reveal", "hw": False, "colour": "soft_pastel", "aspect": "16:9", "dur": 10.0, "bgm": "warm_drone", "motif": "watercolor", "fx": ["flower_petals"]},
    {"id": "06-cinema-photo-montage", "lines": ["Torn paper frames hold golden evenings.", "Every photograph whispers yesterday."], "preset": "vintage-film-typography", "hw": False, "colour": "warm_film_photography", "aspect": "16:9", "dur": 10.0, "bgm": "editorial_pulse", "motif": "collage", "fx": ["dust", "film_scratches"]},
    {"id": "07-rain-and-moonlight", "lines": ["நிலவின் ஒளியில் மழைத்துளிகள் மின்னுகின்றன.", "ஜன்னல் ஓரம் உன் குரல் கேட்கிறது."], "preset": "water-reflection-lyrics", "hw": False, "colour": "rainy_night", "aspect": "16:9", "dur": 10.0, "bgm": "docu_ambient", "fx": ["rain", "water_reflection", "animated_stars"]},
    {"id": "08-3d-parallax-lyric", "lines": ["Depth awakens every floating verse.", "Moving smoothly through light and shadow."], "preset": "text-following-camera", "hw": False, "colour": "rich_cinematic_teal_and_orange", "aspect": "16:9", "dur": 10.0, "bgm": "tech_minimal", "motif": "isometric_3d"},
    {"id": "09-bilingual-tamil-english", "lines": ["வானம் முழுவதும் பொன்னிற நினைவுகள்.", "உன் புன்னகை என் புதிய விடியல்."], "trans": ["Golden memories fill the entire sky.", "Your smile is my new dawn."], "preset": "golden-cinematic-lyrics", "hw": True, "colour": "golden_hour", "aspect": "16:9", "dur": 10.0, "bgm": "warm_drone"},
    {"id": "10-wedding-lyrical", "lines": ["இரு மனங்கள் இணையும் இனிய தருணம்.", "மங்கள ஒளியில் தொடங்கும் புதிய பயணம்."], "preset": "traditional-tamil-poetic", "hw": True, "colour": "traditional_south_indian_wedding", "aspect": "16:9", "dur": 10.0, "bgm": "warm_drone", "fx": ["golden_particles", "bokeh"]},
    {"id": "11-minimal-aesthetic", "lines": ["quiet coffee. soft morning light.", "just stay right here for a moment."], "preset": "minimal-lowercase-english", "hw": False, "colour": "soft_pastel", "aspect": "16:9", "dur": 9.0, "bgm": "editorial_pulse"},
    {"id": "12-animated-storytelling", "lines": ["ஒரு சிறிய நண்பன் பெரிய கனவு கண்டான்.", "நம்பிக்கை ஒளியில் பயணம் தொடர்ந்தது."], "preset": "word-by-word-reveal", "hw": False, "colour": "warm_sunset", "aspect": "16:9", "dur": 10.0, "bgm": "playful_bounce", "motif": "stickman", "fx": ["fireflies"]},
]


def _build_one_demo(spec: Dict[str, Any]) -> Dict[str, Any]:
    studio = importlib.import_module("lyric-video-studio")
    d_id = spec["id"]
    work_dir = os.path.join(OUT_DIR, d_id)
    os.makedirs(work_dir, exist_ok=True)
    audio_wav = os.path.join(work_dir, "original_music.wav")
    if not os.path.exists(audio_wav):
        write_wav_stereo(audio_wav, synth_bgm(spec.get("bgm", "warm_drone"), float(spec["dur"])))
    out_mp4 = os.path.join(work_dir, f"{d_id}.mp4")
    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 8192:
        return {"id": d_id, "video": os.path.relpath(out_mp4, ROOT), "cached": True}
    res = studio.render_lyric_video(
        lyrics=spec["lines"],
        out_mp4=out_mp4,
        audio_path=audio_wav,
        title=d_id,
        typography_preset=spec["preset"],
        handwriting=spec.get("hw", False),
        colour_preset=spec["colour"],
        aspect=spec["aspect"],
        fps=20,
        duration_s=float(spec["dur"]),
        translations=spec.get("trans"),
        audio_fx_preset=spec.get("audio_fx"),
        export_gif=spec.get("gif", False),
        effects_override=spec.get("fx"),
        bg_motif_override=spec.get("motif"),
        work_dir=work_dir,
    )
    return {
        "id": d_id,
        "video": os.path.relpath(res["video_path"], ROOT),
        "gif": os.path.relpath(res["gif"], ROOT) if res.get("gif") else None,
        "duration_s": res["duration_s"],
        "bpm": res["bpm"],
        "resolution": res["resolution"],
        "lrc": os.path.relpath(res["lrc"], ROOT),
        "qa_passed": res["qa"]["passed"],
    }


def main() -> int:
    t0 = time.time()
    report: Dict[str, Any] = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "demos": [], "engine_tests": {}}

    # 1. Build all 12 lyric video demos in parallel
    with ProcessPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(_build_one_demo, s) for s in LYRIC_DEMOS]
        for f in as_completed(futs):
            r = f.result()
            report["demos"].append(r)
            print(f"  [LYRIC] {r['id']} -> QA={r.get('qa_passed', 'cached')} bpm={r.get('bpm')}")
    report["demos"].sort(key=lambda x: x["id"])

    # 2. Full HD 9:16 (1080x1920) YouTube Shorts / Reels test!
    studio = importlib.import_module("lyric-video-studio")
    fhd_dir = os.path.join(OUT_DIR, "13-reel-9x16-fullhd")
    os.makedirs(fhd_dir, exist_ok=True)
    fhd_audio = os.path.join(fhd_dir, "reel_music.wav")
    write_wav_stereo(fhd_audio, synth_bgm("editorial_pulse", 8.0))
    fhd_mp4 = os.path.join(fhd_dir, "tamil_lyric_reel_1080x1920.mp4")
    fhd_res = studio.render_lyric_video(
        lyrics=["மழை நின்ற பின்னும் உன் நினைவு.", "பொன் ஒளியில் ஒரு புதிய காட்சி."],
        out_mp4=fhd_mp4, audio_path=fhd_audio, title="9x16 Full HD Lyric Reel",
        handwriting=True, colour_preset="golden_romantic", aspect="9:16-fhd", fps=24, work_dir=fhd_dir,
    )
    report["fullhd_9x16_test"] = {"video": os.path.relpath(fhd_mp4, ROOT), "resolution": fhd_res["resolution"], "duration_s": fhd_res["duration_s"], "qa_passed": fhd_res["qa"]["passed"]}
    print(f"[9:16 FHD] {fhd_res['resolution']} -> QA={fhd_res['qa']['passed']}")

    # 3. Verify ALL 10 integrated engines + generate runnable scaffolds & combined MoviePy showcase!
    from engines import manim, motion_canvas, moviepy, opencv, remotion, scenedetect

    sample_a = os.path.join(OUT_DIR, "01-tamil-romantic", "01-tamil-romantic.mp4")
    sample_b = os.path.join(OUT_DIR, "03-golden-handwriting", "03-golden-handwriting.mp4")
    sample_c = os.path.join(OUT_DIR, "08-3d-parallax-lyric", "08-3d-parallax-lyric.mp4")

    report["engine_tests"]["remotion_scaffold"] = remotion.generate_lyric_template("BEGIN CUT", ["மழை நின்ற பின்னும்", "One Skill. Every Story."], os.path.join(SCAFFOLDS_DIR, "BeginCutLyric.tsx"))
    report["engine_tests"]["manim_scaffold"] = manim.generate_manim_scene("BEGIN CUT", "பிகின் கட்", os.path.join(SCAFFOLDS_DIR, "begin_cut_scene.py"))
    report["engine_tests"]["motion_canvas_scaffold"] = motion_canvas.generate_motion_canvas_scene(["BEGIN CUT Lyric Studio"], os.path.join(SCAFFOLDS_DIR, "beginCutScene.ts"))
    report["engine_tests"]["opencv_motion"] = opencv.measure_video_motion(sample_a)
    report["engine_tests"]["scenedetect_shots"] = scenedetect.detect_shots(sample_a)

    # Combined MoviePy 2.x multi-clip showcase
    combined_mp4 = os.path.join(OUT_DIR, "combined_10_engine_showcase.mp4")
    moviepy.concat_videos([sample_a, sample_b, sample_c], combined_mp4, fps=20)
    report["combined_showcase"] = {"video": os.path.relpath(combined_mp4, ROOT), "size_bytes": os.path.getsize(combined_mp4)}
    print(f"[MOVIEPY] Combined showcase -> {combined_mp4} ({os.path.getsize(combined_mp4)//1024} KB)")

    # 4. Run real local-MP4 reference analyzer on OUR OWN demo (leaves REF-01..04 pending!)
    ref_mod = importlib.import_module("reference-analyzer")
    ref_test = ref_mod.analyze_local_mp4(sample_a, ref_id=None, save=False)
    report["local_ref_analyzer_test"] = {"status": ref_test["status"], "bpm": ref_test["editable_profile"]["bpm"], "palette": ref_test["editable_profile"]["colour_palette"], "motion": ref_test["editable_profile"]["motion_intensity"]}
    print(f"[REF ANALYZER] Real local MP4 measured -> bpm={ref_test['editable_profile']['bpm']}, palette={ref_test['editable_profile']['colour_palette'][:3]}")

    # 5. FFmpeg mid/side stem fallback verification
    beat_mod = importlib.import_module("beat-sync")
    stems = beat_mod.separate_stems_ffmpeg_fallback(fhd_audio, os.path.join(OUT_DIR, "stem_fallback_demo"))
    report["engine_tests"]["demucs_fallback_stems"] = stems

    # 6. Save full engine status & report
    report["ten_engines"] = studio.ten_engine_status()
    report["elapsed_s"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT_DIR, "lyric_library_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    print(f"[DONE] Lyric Video Studio library finished in {report['elapsed_s']}s!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
