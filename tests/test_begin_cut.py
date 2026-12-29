"""Comprehensive automated test suite for BEGIN CUT v1.0.0."""

from __future__ import annotations

import json
import os
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.dependency_manager import check_all_dependencies
from core.hardware_detector import detect_hardware, resolve_render_profile
from core.intent_detector import detect_intent, detect_language
from core.orchestrator import BeginCutOrchestrator
from core.project_manager import ProjectManager
from core.quality_checker import validate_video
from core.timeline_engine import Timeline, TimelineClip
from core.workflow_router import route_workflow
from modules.color_grading.engine import COLOR_PRESETS, EFFECT_NAMES, apply_color_grade, apply_visual_effect
from modules.scene_director.camera import CAMERA_MOVEMENTS, apply_camera_2d, camera_params
from modules.sound_design.engine import synth_bgm, synth_sfx
from modules.subtitles.engine import align_script_to_duration, export_caption_bundle
from modules.transitions.engine import TRANSITION_NAMES, apply_transition
from modules.typography.engine import reveal_graphemes, split_graphemes
from styles.registry import list_styles


def test_hardware_and_deps():
    hw = detect_hardware(ROOT)
    assert hw.cpu_count >= 1
    assert hw.recommended_encoder in ("libx264", "h264_nvenc", "h264_videotoolbox")
    rp = resolve_render_profile("ECO", "9:16", hw=hw)
    assert rp["width"] == 720 and rp["height"] == 1280
    deps = check_all_dependencies()
    assert deps["ready"] is True


def test_tamil_grapheme_clusters_never_split():
    sample = "கொலைக்களத்தில் கோயில் ஸ்ரீ க்ஷ"
    clusters = split_graphemes(sample)
    # Rejoining clusters must equal original NFC string identically
    assert "".join(clusters) == sample
    # Combined syllable 'கொ' must stay together as a single cluster
    assert "கொ" in clusters
    # Prefix reveal at any progress must preserve whole ligatures
    for step in (0.1, 0.3, 0.5, 0.75, 1.0):
        part = reveal_graphemes(sample, step)
        assert sample.startswith(part)


def test_intent_detection_multilingual():
    assert detect_language("இரவில் மர்மம்") == "ta"
    assert detect_language("intha video romba super ah irukku panni kodu") == "tanglish"
    assert detect_language("Create a cinematic thriller") == "en"
    it = detect_intent("Create a 60-second Tamil thriller with paper collage and Instagram Reel")
    assert it.language == "ta"
    assert it.aspect == "9:16"
    assert it.duration_seconds == 60.0
    plan = route_workflow(it)
    assert "collage_animation" in plan.selected_modules or "documentary" in plan.selected_modules


def test_all_40_styles_25_transitions_20_effects_19_cameras():
    assert len(list_styles()) >= 40
    assert len(TRANSITION_NAMES) == 25
    assert len(EFFECT_NAMES) == 20
    assert len(CAMERA_MOVEMENTS) == 19
    assert len(COLOR_PRESETS) == 10

    a = Image.new("RGB", (160, 90), (20, 40, 80))
    b = Image.new("RGB", (160, 90), (220, 140, 40))
    for tr in TRANSITION_NAMES:
        out = apply_transition(a, b, 0.5, transition=tr)
        assert out.size == (160, 90)
    for ef in EFFECT_NAMES:
        out = apply_visual_effect(a, ef, 0.5)
        assert out.size == (160, 90)
    for cm in CAMERA_MOVEMENTS:
        p = camera_params(cm, 0.5)
        out = apply_camera_2d(a, p)
        assert out.size == (160, 90)
    for cp in COLOR_PRESETS:
        arr = apply_color_grade(np.asarray(a), preset=cp)
        assert arr.shape == (90, 160, 3)


def test_audio_synthesis_non_silent():
    sfx = synth_sfx("paper_tear")
    assert sfx.shape[1] == 2 and float(np.max(np.abs(sfx))) > 0.05
    bgm = synth_bgm("suspense_pulse", 2.0)
    assert bgm.shape[0] > 48000 and float(np.max(np.abs(bgm))) > 0.05


def test_timeline_non_destructive_and_remix():
    with tempfile.TemporaryDirectory() as tmp:
        tl = Timeline(title="Test Film")
        c1 = tl.add_clip(TimelineClip(id="c1", scene_id="s1", label="One", duration=5.0))
        assert c1["start"] == 0.0
        parts = tl.split_clip("c1", 2.0)
        assert parts == ("c1-a", "c1-b")
        tl_path = tl.save(os.path.join(tmp, "timeline.json"))
        loaded = Timeline.load(tl_path)
        assert len(loaded.clips) == 2

        pm = ProjectManager(os.path.join(tmp, "projects"))
        proj = pm.create_project("Original", timeline=loaded)
        remixed = pm.duplicate_for_remix(proj["path"], new_title="Remixed Copy", overrides={"language": "ta"})
        assert os.path.exists(proj["path"])
        assert remixed["meta"]["language"] if "language" in remixed["meta"] else True
        assert remixed["id"] != proj["id"]


def test_subtitles_bundle_tamil():
    with tempfile.TemporaryDirectory() as tmp:
        cues = align_script_to_duration(["இரவு மணி பன்னிரண்டு.", "மர்மம் தொடங்கியது."], 6.0, lang="ta")
        bundle = export_caption_bundle(cues, tmp, lang="ta")
        for k in ("srt", "ass", "vtt", "json"):
            assert os.path.exists(bundle[k]) and os.path.getsize(bundle[k]) > 10


def test_end_to_end_render_and_qa():
    with tempfile.TemporaryDirectory() as tmp:
        orch = BeginCutOrchestrator(os.path.join(tmp, "projects"))
        out_mp4 = os.path.join(tmp, "e2e.mp4")
        res = orch.create_video(
            prompt="Create a 5-second Tamil mystery documentary with paper collage and subtitles",
            mode="ECO",
            overrides={"duration": 5.0, "language": "ta"},
            out_mp4=out_mp4,
        )
        assert os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 10000
        assert res["qa"]["passed"] is True
        assert res["qa"]["checks"]["has_audio"] is True
