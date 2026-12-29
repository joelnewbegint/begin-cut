"""Adapter for MIT-licensed doorlessai/explainer-video metadata & bridge."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List


def discover_local_doorless(search_roots: List[str] | None = None) -> Dict[str, Any]:
    candidates = search_roots or [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "explainer-video")),
    ]
    for path in candidates:
        styles_dir = os.path.join(path, "styles")
        if os.path.isdir(styles_dir) and os.path.exists(os.path.join(path, "LICENSE")):
            slugs = sorted(
                d for d in os.listdir(styles_dir)
                if os.path.isdir(os.path.join(styles_dir, d)) and os.path.exists(os.path.join(styles_dir, d, "style.json"))
            )
            return {"available": True, "path": path, "license": "MIT", "style_count": len(slugs), "styles": slugs}
    return {"available": False, "path": None, "license": "MIT", "style_count": 0, "styles": []}


def index_doorless_metadata(out_json: str, repo_path: str | None = None) -> Dict[str, Any]:
    info = discover_local_doorless([repo_path] if repo_path else None)
    entries: List[Dict[str, Any]] = []
    if info["available"]:
        styles_dir = os.path.join(info["path"], "styles")
        for slug in info["styles"]:
            sj = os.path.join(styles_dir, slug, "style.json")
            try:
                with open(sj, "r", encoding="utf-8") as fh:
                    meta = json.load(fh)
                entries.append({
                    "id": meta.get("id", slug),
                    "title": meta.get("titleEn", slug),
                    "station": meta.get("station", "general"),
                    "palette": meta.get("palette", []),
                    "bgm": meta.get("bgm", ""),
                    "duration": meta.get("duration", 15),
                    "supports": meta.get("supports", ["16:9"]),
                    "source": "doorlessai/explainer-video (MIT)",
                })
            except Exception:
                pass
    payload = {"source": "doorlessai/explainer-video", "license": "MIT", "count": len(entries), "styles": entries}
    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
    return payload
