"""Automated tests for BEGIN CUT AI Cinematic Lyric Video Studio + 10 engines."""

from __future__ import annotations

import importlib
import os
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.join(ROOT, "skills") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "skills"))

from modules.sound_design.engine import synth_bgm, write_wav_stereo

ref_mod = importlib.import_module("reference-analyzer")
anim_mod = importlib.import_module("lyric-animation")
hw_mod = importlib.import_module("tamil-handwriting")
story_mod = importlib.import_module("visual-storytelling")
beat_mod = importlib.import_module("beat-sync")
afx_mod = importlib.import_module("audio-processing")
col_mod = importlib.import_module("colour-grading")
fx_mod = importlib.import_module("visual-effects")
mix_mod = importlib.import_module("style-mixer")
studio_mod = importlib.import_module("lyric-video-studio")


def test_pending_references_and_style_mixer_honesty():
    refs = ref_mod.list_references()
    assert len(refs) == 4
    for r in refs:
        assert r["status"] == "pending_local_import"
        assert r["confidence"] == 0.0
    mixed = mix_mod.mix_reference_styles(typography_ref="REF-01", colour_ref="REF-02")
    assert mixed["ready"] is False
    assert len(mixed["blocked_pending_refs"]) == 2


def test_30_lyric_presets_16_colour_15_audio_18_fx():
    assert len(anim_mod.list_lyric_presets()) >= 30
    assert len(col_mod.list_colour_presets()) >= 16
    assert len(afx_mod.list_audio_presets()) >= 15
    assert len(fx_mod.ALL_LYRIC_OVERLAYS) >= 18

    bg = Image.new("RGB", (320, 180), (14, 18, 28))
    fr = anim_mod.render_lyric_overlay(bg, "மழை நின்ற பின்னும்", 0.5, preset_id="golden-cinematic-lyrics")
    assert fr.size == (320, 180)
    hw = hw_mod.render_handwriting_frame(bg, "மழை நின்ற பின்னும் உன் நினைவு", 0.65, show_pen=True, show_underline=True)
    assert hw.size == (320, 180)
    assert np.mean(np.abs(np.asarray(hw, dtype=np.float32) - np.asarray(bg, dtype=np.float32))) > 1.0


def test_storytelling_and_real_librosa_beats_and_audio_fx():
    sb = story_mod.build_lyric_storyboard(["மழை நின்ற பின்னும் உன் நினைவு நனைகிறது"])
    assert sb[0]["concept"] in ("rain", "memories")
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "beat.wav")
        write_wav_stereo(wav, synth_bgm("tech_minimal", 4.0))
        info = beat_mod.analyze_music(wav)
        assert info["engine"] == "librosa" and info["duration_s"] > 3.5 and info["bpm"] > 0
        al = beat_mod.align_lyrics_line_level(["Line one", "Line two"], info["duration_s"], beats_s=info["beats_s"])
        assert al["lines"][0]["timestamps_authentic"] is False
        lrc_p = beat_mod.export_lrc(al["lines"], os.path.join(tmp, "out.lrc"))
        assert os.path.exists(lrc_p) and "[" in open(lrc_p).read()

        slow_wav = os.path.join(tmp, "slow.wav")
        fx_res = afx_mod.apply_audio_preset(wav, slow_wav, "slowed_reverb")
        assert os.path.exists(slow_wav) and fx_res["timestamp_scale"] > 1.05
        scaled = afx_mod.recalculate_timestamps(al["lines"], fx_res["timestamp_scale"])
        assert scaled[1]["end_s"] > al["lines"][1]["end_s"]


def test_ten_engines_status_and_active_libs():
    st = studio_mod.ten_engine_status()
    assert len(st) == 10
    for active in ("ffmpeg", "opencv", "librosa", "scenedetect", "moviepy"):
        assert st[active]["installed"] is True
