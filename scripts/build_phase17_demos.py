#!/usr/bin/env python3
"""Generate & QA-validate the 6 flagship Phase 17 demonstration videos."""

from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.orchestrator import BeginCutOrchestrator
from core.quality_checker import validate_video
from modules.video_editor.engine import make_before_after_comparison

DEMOS = [
    ("demo-01-tamil-mystery-doc", "கடந்த இரவின் மர்மம்: மழையில் மறைந்த உண்மை. பழைய ரயில் நிலையத்தில் ஒரு தடயம். காலைக்குள் தீர்க்கப்பட்ட ரகசியம்.", "vintage-documentary", "ta", 15.0, "ECO"),
    ("demo-02-paper-collage", "How paper collage turns facts into vivid stories. Cutout layers glide across textured grids. Every torn edge reveals the next clue.", "paper-collage", "en", 15.0, "ECO"),
    ("demo-03-stickman-comedy", "Monday morning: zero energy, hundred emails. Stickman stares at the ticking clock. Coffee saves the entire galaxy!", "stickman-animation", "en", 15.0, "ECO"),
    ("demo-04-3d-iso-investigation", "Room B spatial reconstruction initialized. Isometric grid traces every footstep. Orbiting scanner locks on the hidden exit.", "3d-isometric-animation", "en", 15.0, "ECO"),
    ("demo-05-tamil-typography", "கனவுகளுக்கு உருவம் கொடுப்போம். ஒவ்வொரு சொல்லும் ஒரு சினிமா காட்சி. பிகின் கட் — எல்லையில்லா படைப்பு.", "golden-kinetic-typography", "ta", 15.0, "ECO"),
]


def _run_demo(item):
    did, prompt, style, lang, dur, mode = item
    out_dir = os.path.join(ROOT, "examples", "demos")
    os.makedirs(out_dir, exist_ok=True)
    out_mp4 = os.path.join(out_dir, f"{did}.mp4")
    orch = BeginCutOrchestrator(os.path.join(ROOT, "projects"))
    if os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 8192:
        qa = validate_video(out_mp4, expected_aspect="16:9")
        return {"id": did, "video": out_mp4, "qa_passed": qa["passed"], "skipped": True}
    res = orch.create_video(
        prompt=prompt,
        mode=mode,
        overrides={"style_id": style, "language": lang, "duration": dur},
        out_mp4=out_mp4,
    )
    return {"id": did, "video": res["video_path"], "qa_passed": res["qa"]["passed"], "elapsed_s": res["render"]["elapsed_s"], "size_bytes": os.path.getsize(res["video_path"])}


def main() -> int:
    t0 = time.time()
    out_dir = os.path.join(ROOT, "examples", "demos")
    os.makedirs(out_dir, exist_ok=True)
    results = []

    with ProcessPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(_run_demo, d) for d in DEMOS]
        for f in as_completed(futs):
            r = f.result()
            results.append(r)
            print(f"[DEMO] {r['id']} -> QA={r['qa_passed']} ({r.get('size_bytes', 'cached')})")

    # Demo 6: Existing footage non-destructive editing demo (uses Demo 2 as sample raw footage!)
    sample_src = os.path.join(out_dir, "demo-02-paper-collage.mp4")
    edited_out = os.path.join(out_dir, "demo-06-edited-footage.mp4")
    compare_out = os.path.join(out_dir, "demo-06-before-after.mp4")
    orch = BeginCutOrchestrator(os.path.join(ROOT, "projects"))
    edit_res = orch.edit_video(
        input_video=sample_src,
        out_mp4=edited_out,
        color_preset="teal_and_orange",
        target_aspect="9:16",
        stabilize=False,
    )
    make_before_after_comparison(sample_src, edited_out, compare_out, width=1280, height=720)
    results.append({
        "id": "demo-06-editing",
        "source_preserved": os.path.exists(sample_src),
        "edited_vertical": edit_res["video_path"],
        "compare_video": compare_out,
        "qa_passed": edit_res["qa"]["passed"],
    })
    print(f"[DEMO] demo-06-editing -> QA={edit_res['qa']['passed']} (source preserved={os.path.exists(sample_src)})")

    results.sort(key=lambda x: x["id"])
    with open(os.path.join(out_dir, "demos_report.json"), "w", encoding="utf-8") as fh:
        json.dump({"elapsed_s": round(time.time() - t0, 1), "demos": results}, fh, indent=2)
    print(f"[DONE] All 6 Phase 17 demos completed in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
