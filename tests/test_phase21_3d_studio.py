"""Tests for Phase 21 — BEGIN CUT 3D STUDIO."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import modules.animation_3d as a3d
from engines.blender import generate_blender_scene_script, status as blender_status
from engines.physics import simulate_cloth_wave, simulate_destruction_shards, simulate_domino_chain, simulate_rigid_bodies
from engines.threejs import generate_threejs_preview_html


def test_3d_catalog_and_styles():
    st = a3d.studio_3d_status()
    assert st["styles_count"] == 40
    assert st["lighting_presets_count"] >= 19
    assert st["characters_count"] >= 4
    cat = json.loads((ROOT / "modules/animation_3d/engine_catalog.json").read_text(encoding="utf-8"))
    assert len(cat["repositories"]) >= 25


def test_mesh_generation_validation_and_export(tmp_path: Path):
    for kind in ("cube", "cylinder", "sphere", "house_tiled_tamil", "temple_gopuram", "perfume_bottle", "smartphone", "domino", "terrain"):
        m = a3d.generate_mesh(kind)
        chk = a3d.validate_mesh(m)
        assert chk["valid"], f"{kind} invalid: {chk}"
        assert chk["face_count"] > 0
    obj_p = a3d.export_obj(a3d.generate_mesh("house_tiled_tamil"), str(tmp_path / "house.obj"))
    stl_p = a3d.export_stl_ascii(a3d.generate_mesh("perfume_bottle"), str(tmp_path / "perfume.stl"))
    assert os.path.getsize(obj_p) > 200
    assert os.path.getsize(stl_p) > 200


def test_rig_validation_and_body_actions():
    rig = a3d.build_humanoid_rig("meera")
    chk = a3d.validate_rig(rig)
    assert chk["valid"] and chk["feet_grounded"] and chk["symmetry_ok"]
    for act in ("idle", "walk", "run", "wave", "dance", "sit", "talk"):
        pose = a3d.sample_pose(act, 0.75)
        assert "head" in pose and "foot_L" in pose and "hand_R" in pose


def test_tamil_lip_sync_and_fallback():
    res = a3d.text_to_visemes("தங்கமே வணக்கம்", duration_s=2.5, language="ta")
    assert res["method"] == "heuristic_grapheme_viseme"
    assert len(res["cues"]) >= 4
    # Ensure Tamil vowel signs are never split into orphan combining marks
    for c in res["cues"]:
        assert not (0x0BBE <= ord(c["char"][0]) <= 0x0BCD)
    fb = a3d.amplitude_jaw_fallback([0.1, 0.5, 0.9, 0.2], fps=24)
    assert fb["method"] == "amplitude_fallback"
    assert len(fb["frames"]) == 4


def test_physics_simulations():
    rb = simulate_rigid_bodies([{"id": "b1", "pos": [0, 3, 0]}], duration_s=1.5, fps=20)
    assert rb["steps"] == 30 and rb["bodies"][0]["frames"][-1]["pos"][1] < 3.0
    dm = simulate_domino_chain(count=8, duration_s=2.5, fps=20)
    assert len(dm["tiles"]) == 8 and dm["tiles"][0]["frames"][-1]["tilt_deg"] > 60.0
    cl = simulate_cloth_wave(rows=5, cols=6, t=1.2)
    assert cl.shape == (5, 6, 3)
    sh = simulate_destruction_shards(count=12, duration_s=1.0, fps=20)
    assert len(sh["bodies"]) == 12


def test_blender_and_threejs_generators(tmp_path: Path):
    spec = {"title": "Test 3D", "preset": "product_turntable", "objects": [{"kind": "cylinder", "location": [0, 0, 1]}]}
    bpy_p = generate_blender_scene_script(spec, str(tmp_path / "scene.py"))
    html_p = generate_threejs_preview_html(spec, str(tmp_path / "preview.html"))
    assert "import bpy" in Path(bpy_p).read_text(encoding="utf-8")
    assert "OrbitControls" in Path(html_p).read_text(encoding="utf-8")
    assert "available" in blender_status()


def test_3d_director_plan_and_real_mp4_render(tmp_path: Path):
    plan = a3d.plan_3d_production("Create a golden 3D Tamil lyric scene", str(tmp_path / "proj"), render_mode="ECO", duration_s=2.0)
    for fn in ("characters.json", "environments.json", "assets.json", "animation.json", "cameras.json", "lighting.json", "physics.json", "timeline.json", "render_settings.json", "continuity.json"):
        assert (tmp_path / "proj" / fn).exists(), f"Missing {fn}"
    out_mp4 = str(tmp_path / "demo_3d.mp4")
    ren = a3d.render_3d_scene_mp4("tamil_lyrics_3d", out_mp4, width=640, height=360, fps=15, duration_s=2.0, style_id="cinematic-lyric-3d", title_text="3D Lyric Test", tamil_3d_text="தங்கமே")
    assert ren["frames"] == 30
    qa = a3d.validate_3d_project(out_mp4, plan["mesh_validation"], plan["rig_validation"], expected_duration=2.0)
    assert qa["passed"], qa
