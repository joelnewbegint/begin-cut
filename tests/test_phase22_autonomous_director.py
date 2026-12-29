"""Tests for Phase 22 — Universal Autonomous Skill Orchestration (20 workflow checks)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.autonomous_pipeline import autonomous_generate
from core.skill_registry import SKILL_FAMILIES, UniversalSkillRegistry, validate_skill_manifest
from core.universal_director import build_autonomous_plan, probe_17_engines


def test_skill_registry_families_and_manifest_validation():
    reg = UniversalSkillRegistry(str(ROOT))
    matrix = reg.capability_matrix()
    assert matrix["active_skills"] >= 13
    assert set(SKILL_FAMILIES) == set(matrix["families"])
    ok, errs = validate_skill_manifest({"id": "bad"})
    assert not ok and len(errs) >= 3
    # External BEGIN 3D AI stays honestly optional
    b3 = reg.skills.get("begin-3d-ai-optional")
    assert b3 and b3["status"] == "optional_not_installed"


def test_20_autonomous_routing_workflows(tmp_path: Path):
    """Verify intent recognition, skill selection & engine routing across all major scenarios."""
    cases = [
        ("Create a Tamil psychological thriller documentary", "case_7_crime_thriller"),
        ("Make a stickman comedy animation", "case_8_cartoon_stickman"),
        ("Create a 3D isometric crime investigation scene", "case_15_multi_category"),
        ("Make a romantic Tamil lyric video with supplied song and lyrics", "case_5_song_and_lyrics"),
        ("Indha video va cinematic ah edit panni song ku sync pannu", "case_4_song_and_video"),
        ("Create a luxury product advertisement", "case_11_product_ad"),
        ("Explain cloud computing in an educational video", "case_10_educational_explainer"),
        ("Create a historical paper collage documentary", "case_6_documentary"),
        ("Generate an Instagram Reel about rain", "case_12_social_reel"),
        ("Replace scene three and make the ending more emotional", "case_13_existing_project_modification"),
        ("Create a 3D perfume commercial turntable", "case_9_3d_animation"),
        ("Edit my uploaded raw footage cleanly", "case_3_raw_video_clips"),
        ("Create a Tamil historical crime documentary with 3D investigation scenes and paper collage", "case_15_multi_category"),
        ("An inspiring idea about dreams", "case_1_idea_only"),
    ]
    for prompt, expected_case in cases:
        plan = build_autonomous_plan(prompt, str(ROOT))
        assert plan["routing_case"] == expected_case, f"{prompt!r} -> {plan['routing_case']} != {expected_case}"
        assert len(plan["selected_skills"]) >= 1
        assert len(plan["execution_graph"]["tasks"]) == 5

    # Check Tanglish detection explicitly!
    tp = build_autonomous_plan("Indha video va cinematic ah edit panni song ku sync pannu", str(ROOT))
    assert tp["language"] == "tanglish"

    # TEST 20: Drop a brand-new skill.json dynamically and verify automatic discovery & selection!
    dyn_dir = tmp_path / "custom_skills" / "astro_explainer"
    dyn_dir.mkdir(parents=True)
    custom = {
        "id": "astrophysics-sim",
        "name": "Astrophysics Black Hole Visualizer",
        "category": "motion_graphics",
        "version": "1.0.0",
        "capabilities": ["black_hole_simulation"],
        "inputs": ["prompt"],
        "outputs": ["mp4"],
        "priority": 99,
        "status": "active",
    }
    (dyn_dir / "skill.json").write_text(json.dumps(custom), encoding="utf-8")
    p_dyn = build_autonomous_plan("Explain gravity with black hole simulation", str(ROOT), extra_skill_dirs=[str(tmp_path / "custom_skills")])
    assert any(s["id"] == "astrophysics-sim" for s in p_dyn["selected_skills"]), p_dyn["selected_skills"]


def test_17_engines_honest_probe():
    eng = probe_17_engines()
    assert eng["ffmpeg"]["available"] is True
    assert eng["ffprobe"]["available"] is True
    assert eng["librosa"]["available"] is True
    assert eng["opencv"]["available"] is True
    assert "blender" in eng and "whisperx" in eng and "demucs" in eng


def test_end_to_end_autonomous_generate_3d_preview(tmp_path: Path):
    res = autonomous_generate(
        prompt="Create a 3D isometric crime investigation preview",
        root_dir=str(ROOT),
        project_path=str(tmp_path / "auto_3d"),
        overrides={"duration": 2.0, "fps": 15},
        preview_only=True,
    )
    assert res["qa"]["passed"], res["qa"]
    for fn in ("production_plan.json", "selected_skills.json", "execution_graph.json", "asset_manifest.json", "timeline.json", "task_status.json", "project_memory.json", "quality_report.md"):
        assert (tmp_path / "auto_3d" / fn).exists(), f"Missing {fn}"
