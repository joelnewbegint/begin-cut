"""Narration-first video & voice synchronization pipeline integrated with BEGIN CUT."""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List, Optional

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.quality_checker import validate_video
from modules.scene_director.renderer import render_story_video
from modules.sound_design.engine import synth_bgm, write_wav_stereo
from styles.registry import get_style

from ..audio_processing import concat_tracks_with_pauses, master_voice_audio, mix_voice_with_bgm_ducking
from ..engines import VoiceEngineRouter
from ..engines.base import VoiceRequest
from ..language_detection import detect_script_and_language
from ..pronunciation import prepare_text_for_tts
from ..subtitles import export_voice_subtitles
from ..voice_director import direct_script


def generate_narration_first_video(
    lines: List[str],
    out_mp4: str,
    work_dir: str,
    title: str = "BEGIN CUT Voice-Synced Story",
    style_id: str = "dark-psychological-thriller",
    language: Optional[str] = None,
    gender: str = "male",
    voice_id: Optional[str] = None,
    preferred_mood: Optional[str] = None,
    width: int = 1280,
    height: int = 720,
    fps: int = 24,
    effects: Optional[List[str]] = None,
    bgm_style: Optional[str] = None,
    locked_durations: Optional[Dict[int, float]] = None,
    regenerate_scene: Optional[int] = None,
    allow_paid: bool = False,
) -> Dict[str, Any]:
    """Full narration-first workflow:
    Script -> Voice Direction -> TTS -> Audio Duration Analysis -> Scene Timing ->
    BGM Ducking -> -14 LUFS Master -> Subtitle Sync -> MP4 Render -> FFprobe QA.
    """
    os.makedirs(work_dir, exist_ok=True)
    narration_dir = os.path.join(work_dir, "narration")
    os.makedirs(narration_dir, exist_ok=True)

    clean_lines = [ln.strip() for ln in lines if ln.strip()]
    if not clean_lines:
        raise ValueError("Script contains no narration lines.")

    det_lang = language or str(detect_script_and_language(" ".join(clean_lines))["language"])
    style = get_style(style_id)
    directions = direct_script(clean_lines, preferred_mood=preferred_mood, gender=gender)
    router = VoiceEngineRouter()

    scene_tracks: List[Dict[str, Any]] = []
    for i, (line, dir_meta) in enumerate(zip(clean_lines, directions), 1):
        tts_text = prepare_text_for_tts(line, language=det_lang)
        scene_wav = os.path.join(narration_dir, f"scene_{i:02d}.wav")
        req = VoiceRequest(
            text=tts_text,
            language="ta" if det_lang == "tanglish" else det_lang,
            voice_id=voice_id,
            gender=gender,
            rate=dir_meta["rate"],
            pitch=dir_meta["pitch"],
            volume=dir_meta["volume"],
            emotion=dir_meta["mood"],
            description=dir_meta["parler_description"],
            output_path=scene_wav,
            output_format="wav",
            allow_paid=allow_paid,
            use_cache=(regenerate_scene != i),
        )
        vres = router.synthesize(req)
        scene_tracks.append({
            "index": i,
            "text": line,
            "tts_text": tts_text,
            "language": "ta" if det_lang == "tanglish" else det_lang,
            "audio_path": vres.audio_path,
            "duration_s": vres.duration_s,
            "pause_after_ms": dir_meta["pause_after_ms"],
            "voice_id": vres.voice_id,
            "engine": vres.engine,
            "words": vres.words,
            "timestamps_authentic": vres.timestamps_authentic,
            "direction": dir_meta,
            "warnings": vres.warnings,
        })

    # Concatenate with natural pauses & measure ACTUAL narration timing
    assembled = concat_tracks_with_pauses(scene_tracks, os.path.join(work_dir, "narration_raw.wav"))
    mastered_vo = os.path.join(work_dir, "narration_master.wav")
    master_info = master_voice_audio(
        assembled["output"], mastered_vo,
        eq_profile=directions[0]["eq_profile"],
        target_lufs=-14.0, true_peak=-1.0,
    )

    # Synthesize matching BGM & sidechain-duck under voiceover
    total_dur = assembled["total_duration_s"]
    bgm_choice = bgm_style or style["bgm_style"]
    bgm_wav = os.path.join(work_dir, "bgm_bed.wav")
    write_wav_stereo(bgm_wav, synth_bgm(bgm_choice, total_dur + 0.5))
    final_mix_wav = os.path.join(work_dir, "final_mix.wav")
    mix_voice_with_bgm_ducking(mastered_vo, bgm_wav, final_mix_wav, bgm_gain=0.34, target_lufs=-14.0, true_peak=-1.0)

    # Build narration-first scene durations (NEVER cut narration midway; respect locked clips!)
    locked = locked_durations or {}
    scenes: List[Dict[str, Any]] = []
    for i, st in enumerate(assembled["schedule"]):
        actual_span = float(st["duration_s"]) + (float(st["pause_after_ms"]) / 1000.0)
        if i == 0:
            actual_span += 0.25  # lead-in
        if i == len(assembled["schedule"]) - 1:
            actual_span += 0.45  # tail-out
        dur = max(actual_span, float(locked.get(i + 1, 0.0)))
        scenes.append({
            "index": i + 1,
            "scene_id": f"scene-{i+1:02d}",
            "title": st["text"] if len(st["text"]) <= 44 else " ".join(st["text"].split()[:5]),
            "narration": st["text"],
            "duration": round(dur, 3),
            "motif": style["motif"],
            "camera": ["dolly_in", "pan", "push_in", "pull_out"][i % 4],
            "transition_in": style["transition"] if i > 0 else "fade",
            "palette": style["palette"],
            "sfx": "boom" if i == 0 else "whoosh",
        })

    production = {"title": title, "language": "ta" if det_lang == "tanglish" else det_lang, "style": style, "scenes": scenes, "duration_seconds": total_dur}

    # Export authentic SRT/VTT/ASS/JSON subtitles
    sub_res = export_voice_subtitles(assembled["schedule"], work_dir, stem="subtitles", lang=production["language"], width=width, height=height)

    # Render synced MP4 directly using BEGIN CUT's existing renderer
    thumb_p = os.path.splitext(out_mp4)[0] + ".webp"
    render_res = render_story_video(
        production=production,
        out_mp4=out_mp4,
        width=width, height=height, fps=fps,
        color_preset=style["color_preset"],
        bgm_style="none",  # Already sidechain-ducked inside final_mix_wav!
        effects=effects or [],
        subtitles=sub_res["cues"],
        out_thumbnail=thumb_p,
        out_audio_wav=os.path.join(work_dir, "unused_tmp.wav"),
        voice_wav=final_mix_wav,
        preset="veryfast", crf=22,
    )
    if os.path.exists(os.path.join(work_dir, "unused_tmp.wav")):
        os.unlink(os.path.join(work_dir, "unused_tmp.wav"))

    qa = validate_video(out_mp4, expected_duration=total_dur, subtitles_path=sub_res["paths"]["srt"])
    manifest = {
        "title": title,
        "language": det_lang,
        "voice_id": scene_tracks[0]["voice_id"],
        "engine": scene_tracks[0]["engine"],
        "total_duration_s": total_dur,
        "mastering": master_info,
        "subtitles": sub_res["paths"],
        "all_word_timestamps_authentic": sub_res["all_word_timestamps_authentic"],
        "scenes": scene_tracks,
        "video_path": os.path.abspath(out_mp4),
        "thumbnail_path": thumb_p,
        "qa": qa,
    }
    with open(os.path.join(work_dir, "voice_sync_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    return manifest
