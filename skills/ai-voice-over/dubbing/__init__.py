"""Multilingual video dubbing pipeline preserving visuals, style, and BGM."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from ..synchronization import generate_narration_first_video
from ..translation import translate_text


def dub_project(
    source_lines: List[str],
    source_lang: str,
    target_languages: List[str],
    out_root: str,
    title: str = "Multilingual Dubbed Story",
    style_id: str = "dark-psychological-thriller",
    gender: str = "male",
    width: int = 1280,
    height: int = 720,
    render_video: bool = True,
) -> Dict[str, Any]:
    """Produce independent language versions preserving style, sequence, and audio quality."""
    os.makedirs(out_root, exist_ok=True)
    joined = " ".join(source_lines)
    results: Dict[str, Any] = {}

    for tgt in target_languages:
        t_res = translate_text(joined, source_lang=source_lang, target_lang=tgt)
        if not t_res["translated"]:
            results[tgt] = {"status": "translation_unavailable", "detail": t_res}
            continue
        dub_lines = [s.strip() + "." for s in str(t_res["text"]).replace("।", ".").split(".") if s.strip()]
        lang_dir = os.path.join(out_root, tgt)
        out_mp4 = os.path.join(lang_dir, f"dub_{tgt}.mp4")
        if render_video:
            sync_res = generate_narration_first_video(
                lines=dub_lines,
                out_mp4=out_mp4,
                work_dir=lang_dir,
                title=f"{title} ({tgt.upper()})",
                style_id=style_id,
                language=tgt,
                gender=gender,
                width=width, height=height, fps=20,
            )
            results[tgt] = {"status": "completed", "translation_method": t_res["method"], "video_path": out_mp4, "duration_s": sync_res["total_duration_s"], "voice_id": sync_res["voice_id"], "qa_passed": sync_res["qa"]["passed"]}
        else:
            results[tgt] = {"status": "translated_only", "text": t_res["text"], "method": t_res["method"]}
    return {"source_lang": source_lang, "targets": target_languages, "results": results}
