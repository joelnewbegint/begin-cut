"""BEGIN CUT AI — Cinematic Lyric Video Studio orchestrator."""

from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.join(ROOT, "skills") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "skills"))

from core.quality_checker import validate_video
from core.render_manager import encode_frames_to_mp4, extract_thumbnail_webp
from modules.scene_director.camera import apply_camera_2d, camera_params
from modules.scene_director.renderer import render_motif_frame
from modules.subtitles.engine import export_caption_bundle
from modules.transitions.engine import apply_transition
from styles.registry import get_style


def ten_engine_status() -> Dict[str, Any]:
    import importlib.util
    import shutil

    out: Dict[str, Any] = {}
    engines_root = os.path.join(ROOT, "engines")
    for name in ("remotion", "manim", "motion_canvas", "librosa", "whisperx", "demucs", "scenedetect", "moviepy", "opencv"):
        init_p = os.path.join(engines_root, name, "__init__.py")
        spec = importlib.util.spec_from_file_location(f"begincut_engines_{name}", init_p)
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            out[name] = mod.status()
    out["ffmpeg"] = {"engine": "ffmpeg", "repo": "https://github.com/FFmpeg/FFmpeg.git", "license": "LGPL/GPL (CLI binary)", "installed": shutil.which("ffmpeg") is not None}
    return out


def render_lyric_video(
    lyrics: List[str],
    out_mp4: str,
    audio_path: Optional[str] = None,
    title: str = "BEGIN CUT Lyric Video",
    typography_preset: str = "golden-cinematic-lyrics",
    handwriting: bool = False,
    colour_preset: Optional[str] = None,
    aspect: str = "16:9",
    fps: int = 24,
    duration_s: float = 12.0,
    translations: Optional[List[str]] = None,
    audio_fx_preset: Optional[str] = None,
    export_gif: bool = False,
    export_lrc_path: Optional[str] = None,
    effects_override: Optional[List[str]] = None,
    bg_motif_override: Optional[str] = None,
    work_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Complete end-to-end Cinematic Lyric Video Studio pipeline."""
    beat_mod = importlib.import_module("beat-sync")
    story_mod = importlib.import_module("visual-storytelling")
    anim_mod = importlib.import_module("lyric-animation")
    hw_mod = importlib.import_module("tamil-handwriting")
    col_mod = importlib.import_module("colour-grading")
    fx_mod = importlib.import_module("visual-effects")
    audio_fx = importlib.import_module("audio-processing")

    clean_lines = [ln.strip() for ln in lyrics if ln.strip()]
    if not clean_lines:
        raise ValueError("Lyrics list cannot be empty.")

    wd = work_dir or os.path.splitext(out_mp4)[0] + "_project"
    os.makedirs(wd, exist_ok=True)

    # 1. Optional audio processing preset (preserves original!)
    master_audio = audio_path
    audio_fx_info = None
    if audio_path and os.path.exists(audio_path) and audio_fx_preset:
        proc_wav = os.path.join(wd, f"audio_{audio_fx_preset}.wav")
        audio_fx_info = audio_fx.apply_audio_preset(audio_path, proc_wav, audio_fx_preset)
        master_audio = proc_wav

    # 2. Beat & duration analysis (real Librosa if audio exists!)
    beats_s: List[float] = []
    bpm = None
    if master_audio and os.path.exists(master_audio):
        music_info = beat_mod.analyze_music(master_audio)
        total_dur = float(music_info["duration_s"])
        beats_s = music_info["beats_s"]
        bpm = music_info["bpm"]
    else:
        music_info = {"audio_path": None, "duration_s": duration_s, "bpm": None, "beats_s": []}
        total_dur = float(duration_s)

    # 3. Honest line-level alignment (beat-snapped when audio supplied)
    aligned = beat_mod.align_lyrics_line_level(clean_lines, total_dur, beats_s=beats_s)
    lines_sched = aligned["lines"]

    # 4. Lyric-to-visual storytelling storyboard
    storyboard = story_mod.build_lyric_storyboard(clean_lines)

    # 5. Output resolution (YouTube 16:9, Shorts/Reels 9:16, Square 1:1, Portrait 4:5)
    dim_map = {
        "16:9": (1280, 720), "16:9-fhd": (1920, 1080),
        "9:16": (720, 1280), "9:16-fhd": (1080, 1920),
        "1:1": (1080, 1080), "4:5": (1080, 1350),
    }
    w, h = dim_map.get(aspect, (1280, 720))
    total_frames = max(1, int(round(total_dur * fps)))

    def _render_scene(idx: int, global_t: float) -> Image.Image:
        sc = lines_sched[idx]
        sb = storyboard[idx]
        st0, st1 = float(sc["start_s"]), float(sc["end_s"])
        loc_t = max(0.0, global_t - st0)
        sdur = max(0.2, st1 - st0)
        p = max(0.0, min(1.0, loc_t / sdur))
        pulse = beat_mod.beat_pulse_at(global_t, beats_s)

        motif = bg_motif_override or sb["motif"]
        pal = ["#0B101A", "#F5C842", "#38BDF8", "#FDE68A"] if motif in ("railway_mystery", "map") else (
            ["#1A1026", "#FDECE8", "#F5C842", "#FB7185"] if motif in ("dream", "watercolor") else get_style("paper-collage")["palette"]
        )
        bg = render_motif_frame(motif, w, h, global_t, loc_t, sdur, pal, title="", scene_idx=idx)
        bg = apply_camera_2d(bg, camera_params(sb["camera"], p, intensity=0.72 + pulse * 0.15))

        for ef in (effects_override if effects_override is not None else sb["effects"]):
            bg = fx_mod.apply_lyric_overlay(bg, ef, global_t, intensity=0.65, seed=21 + idx)

        chosen_grade = colour_preset or sb["color_preset"]
        graded = col_mod.apply_lyric_grade(np.asarray(bg), preset=chosen_grade, seed=idx)
        frame = Image.fromarray(graded, mode="RGB")

        tr_txt = translations[idx] if (translations and idx < len(translations)) else ""
        if handwriting:
            frame = hw_mod.render_handwriting_frame(frame, sc["text"], p, show_pen=True, show_underline=True, sheen=True)
            if tr_txt:
                frame = anim_mod.render_lyric_overlay(frame, tr_txt, p, preset_id="minimal-lowercase-english", overrides={"position_y": 0.66, "font_size_ratio": 0.036, "background_contrast": False})
        else:
            frame = anim_mod.render_lyric_overlay(frame, sc["text"], p, preset_id=typography_preset, translation=tr_txt, beat_pulse=pulse)
        return frame

    trans_dur = 0.45

    def _frames():
        for fi in range(total_frames):
            gt = fi / float(fps)
            si = len(lines_sched) - 1
            for i, sc in enumerate(lines_sched):
                if float(sc["start_s"]) <= gt < float(sc["end_s"]):
                    si = i
                    break
            fr = _render_scene(si, gt)
            if si > 0 and (gt - float(lines_sched[si]["start_s"])) < trans_dur:
                prev_fr = _render_scene(si - 1, float(lines_sched[si]["start_s"]) - 0.01)
                tp = (gt - float(lines_sched[si]["start_s"])) / trans_dur
                fr = apply_transition(prev_fr, fr, tp, transition="cross_dissolve")
            yield fr.tobytes()

    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    enc = encode_frames_to_mp4(
        _frames(), width=w, height=h, fps=fps, out_mp4=out_mp4,
        preset="veryfast", crf=22, audio_path=master_audio, total_frames=total_frames,
    )
    thumb_p = os.path.join(wd, "thumbnail.webp")
    extract_thumbnail_webp(out_mp4, thumb_p, at_seconds=min(2.2, total_dur * 0.35), width=640)

    # Export LRC + SRT + ASS + VTT + timeline JSON
    lrc_p = export_lrc_path or os.path.join(wd, "lyrics.lrc")
    beat_mod.export_lrc(lines_sched, lrc_p)
    cues_sub = [{"index": l["index"], "start": l["start_s"], "end": l["end_s"], "text": l["text"], "lang": "ta"} for l in lines_sched]
    sub_bundle = export_caption_bundle(cues_sub, wd, stem="lyrics", width=w, height=h)

    gif_p = None
    if export_gif:
        gif_p = os.path.splitext(out_mp4)[0] + ".gif"
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", out_mp4, "-t", "5", "-vf", "fps=10,scale=420:-1:flags=lanczos", gif_p],
            check=True,
        )

    project = {
        "title": title, "aspect": aspect, "resolution": f"{w}x{h}", "fps": fps,
        "duration_s": round(total_dur, 3), "bpm": bpm, "beats_detected": len(beats_s),
        "typography_preset": typography_preset, "handwriting": handwriting,
        "colour_preset": colour_preset, "audio_fx_preset": audio_fx_preset,
        "audio_fx_info": audio_fx_info, "timing_precision": aligned["timing_precision"],
        "storyboard": storyboard, "timeline": lines_sched, "subtitles": sub_bundle,
        "lrc": os.path.abspath(lrc_p), "thumbnail": os.path.abspath(thumb_p),
        "gif": os.path.abspath(gif_p) if gif_p else None, "video_path": os.path.abspath(out_mp4),
    }
    with open(os.path.join(wd, "lyric_project.json"), "w", encoding="utf-8") as fh:
        json.dump(project, fh, indent=2, ensure_ascii=False)

    qa = validate_video(out_mp4, require_audio=bool(master_audio), expected_duration=total_dur)
    project["qa"] = qa
    return project
