"""Project lifecycle manager for BEGIN CUT.

Creates structured project folders, saves checkpoints for resume, duplicates
examples safely for remixing, and never mutates original source assets.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import time
import uuid
from typing import Any, Dict, List, Optional

from core.timeline_engine import Timeline


def slugify(text: str, max_len: int = 40) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "project").lower()).strip("-")
    return (cleaned or "project")[:max_len]


class ProjectManager:
    """Manages local BEGIN CUT project workspaces and remix clones."""

    def __init__(self, root_dir: str = "projects") -> None:
        self.root_dir = os.path.abspath(root_dir)
        os.makedirs(self.root_dir, exist_ok=True)

    def create_project(
        self,
        title: str,
        prompt: str = "",
        plan: Optional[Dict[str, Any]] = None,
        timeline: Optional[Timeline] = None,
        project_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        pid = project_id or f"{slugify(title)}-{uuid.uuid4().hex[:6]}"
        proj_dir = os.path.join(self.root_dir, pid)
        for sub in ("assets", "audio", "subtitles", "cache", "previews", "renders", "source", "LICENSES"):
            os.makedirs(os.path.join(proj_dir, sub), exist_ok=True)

        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        meta = {
            "id": pid,
            "title": title,
            "prompt": prompt,
            "created_at": now,
            "updated_at": now,
            "status": "initialized",
            "completed_steps": [],
            "plan": plan or {},
            "outputs": {},
        }
        self._write_json(os.path.join(proj_dir, "project.json"), meta)
        settings = {
            "performance_mode": (plan or {}).get("render_profile", {}).get("mode", "BALANCED"),
            "aspect": (plan or {}).get("render_profile", {}).get("aspect", "16:9"),
            "color_preset": (plan or {}).get("color_preset", "cinematic_warm"),
            "non_destructive": True,
            "burn_subtitles": True,
        }
        self._write_json(os.path.join(proj_dir, "settings.json"), settings)
        if prompt:
            with open(os.path.join(proj_dir, "original-prompt.txt"), "w", encoding="utf-8") as fh:
                fh.write(prompt + "\n")
        if timeline is not None:
            timeline.save(os.path.join(proj_dir, "timeline.json"))
        return {"id": pid, "path": proj_dir, "meta": meta, "settings": settings}

    def load_project(self, project_dir_or_id: str) -> Dict[str, Any]:
        pdir = project_dir_or_id if os.path.isdir(project_dir_or_id) else os.path.join(self.root_dir, project_dir_or_id)
        if not os.path.isdir(pdir):
            raise FileNotFoundError(f"Project not found: {project_dir_or_id}")
        meta = self._read_json(os.path.join(pdir, "project.json"), {})
        settings = self._read_json(os.path.join(pdir, "settings.json"), {})
        tl_path = os.path.join(pdir, "timeline.json")
        timeline = Timeline.load(tl_path) if os.path.exists(tl_path) else None
        return {"path": os.path.abspath(pdir), "meta": meta, "settings": settings, "timeline": timeline}

    def mark_step(self, proj_dir: str, step: str, status: str = "in_progress", outputs: Optional[Dict[str, Any]] = None) -> None:
        meta_path = os.path.join(proj_dir, "project.json")
        meta = self._read_json(meta_path, {})
        steps: List[str] = list(meta.get("completed_steps", []))
        if step not in steps:
            steps.append(step)
        meta["completed_steps"] = steps
        meta["status"] = status
        meta["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if outputs:
            meta.setdefault("outputs", {}).update(outputs)
        self._write_json(meta_path, meta)

    def duplicate_for_remix(self, source_dir: str, new_title: Optional[str] = None, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        src = os.path.abspath(source_dir)
        if not os.path.isdir(src):
            raise FileNotFoundError(f"Source example/project not found: {source_dir}")
        base_name = os.path.basename(src.rstrip(os.sep))
        pid = f"{slugify(new_title or (base_name + '-remix'))}-{uuid.uuid4().hex[:6]}"
        dst = os.path.join(self.root_dir, pid)
        shutil.copytree(src, dst)

        meta_path = os.path.join(dst, "project.json")
        meta = self._read_json(meta_path, {})
        meta["id"] = pid
        meta["title"] = new_title or f"{meta.get('title', base_name)} (Remix)"
        meta["remixed_from"] = src
        meta["created_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        meta["updated_at"] = meta["created_at"]
        meta["status"] = "remixed"
        if overrides:
            meta["remix_overrides"] = overrides
        self._write_json(meta_path, meta)

        tl_path = os.path.join(dst, "timeline.json")
        if os.path.exists(tl_path) and overrides:
            tl = Timeline.load(tl_path)
            if overrides.get("title"):
                tl.title = str(overrides["title"])
            if overrides.get("language"):
                tl.language = str(overrides["language"])
            if overrides.get("color_preset"):
                tl.color_preset = str(overrides["color_preset"])
            if overrides.get("aspect"):
                tl.aspect = str(overrides["aspect"])
            if overrides.get("replace_sources"):
                tl.replace_source_refs(dict(overrides["replace_sources"]))
            tl.recalculate_timing()
            tl.save(tl_path)

        return {"id": pid, "path": dst, "meta": meta, "preserved_source": src}

    def list_projects(self) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        if not os.path.isdir(self.root_dir):
            return results
        for entry in sorted(os.listdir(self.root_dir)):
            pdir = os.path.join(self.root_dir, entry)
            meta_file = os.path.join(pdir, "project.json")
            if os.path.isdir(pdir) and os.path.exists(meta_file):
                meta = self._read_json(meta_file, {})
                results.append({
                    "id": meta.get("id", entry),
                    "title": meta.get("title", entry),
                    "status": meta.get("status", "unknown"),
                    "updated_at": meta.get("updated_at", ""),
                    "path": pdir,
                })
        return results

    @staticmethod
    def _write_json(path: str, data: Any) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)

    @staticmethod
    def _read_json(path: str, default: Any) -> Any:
        if not os.path.exists(path):
            return default
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return default
