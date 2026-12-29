#!/usr/bin/env python3
"""Cross-platform installer for BEGIN CUT (project-local by default).

Detects Antigravity, Claude Code, OpenAI Codex, Cursor, and standalone CLI
environments without overwriting existing user skills or settings.
"""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import sys

BC_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _copy_skill_manifest(target_dir: str, force: bool = False) -> str:
    os.makedirs(target_dir, exist_ok=True)
    skill_dst = os.path.join(target_dir, "SKILL.md")
    if os.path.exists(skill_dst) and not force:
        return f"SKIPPED (already exists — use --force to update): {skill_dst}"
    shutil.copy2(os.path.join(BC_ROOT, "SKILL.md"), skill_dst)
    # Create lightweight pointer file back to BEGIN CUT root
    with open(os.path.join(target_dir, "BEGIN_CUT_HOME"), "w", encoding="utf-8") as fh:
        fh.write(BC_ROOT + "\n")
    return f"INSTALLED: {skill_dst}"


def _install_cli_wrapper(bin_dir: str) -> str:
    os.makedirs(bin_dir, exist_ok=True)
    py_exe = os.path.join(BC_ROOT, ".venv", "bin", "python")
    if not os.path.exists(py_exe):
        py_exe = sys.executable
    if os.name == "nt":
        wrapper = os.path.join(bin_dir, "begin-cut.bat")
        with open(wrapper, "w", encoding="utf-8") as fh:
            fh.write(f'@echo off\r\n"{py_exe}" "{os.path.join(BC_ROOT, "begin_cut.py")}" %*\r\n')
    else:
        wrapper = os.path.join(bin_dir, "begin-cut")
        with open(wrapper, "w", encoding="utf-8") as fh:
            fh.write(f'#!/usr/bin/env bash\nexec "{py_exe}" "{os.path.join(BC_ROOT, "begin_cut.py")}" "$@"\n')
        os.chmod(wrapper, os.stat(wrapper).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return wrapper


def main() -> int:
    ap = argparse.ArgumentParser(description="Install BEGIN CUT master skill.")
    ap.add_argument("--scope", choices=["project", "global"], default="project")
    ap.add_argument("--host", choices=["auto", "antigravity", "claude", "codex", "cursor", "cli"], default="auto")
    ap.add_argument("--project-dir", default=os.getcwd())
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    print(f"Installing BEGIN CUT from: {BC_ROOT}")
    results = []

    if args.scope == "project":
        targets = {
            "antigravity": os.path.join(args.project_dir, ".agents", "skills", "begin-cut"),
            "claude": os.path.join(args.project_dir, ".claude", "skills", "begin-cut"),
            "cursor": os.path.join(args.project_dir, ".cursor", "skills", "begin-cut"),
            "codex": os.path.join(args.project_dir, ".codex", "skills", "begin-cut"),
        }
    else:
        home = os.path.expanduser("~")
        targets = {
            "antigravity": os.path.join(home, ".gemini", "config", "skills", "begin-cut"),
            "claude": os.path.join(home, ".claude", "skills", "begin-cut"),
            "cursor": os.path.join(home, ".cursor", "skills", "begin-cut"),
            "codex": os.path.join(home, ".codex", "skills", "begin-cut"),
        }

    chosen = list(targets.keys()) if args.host == "auto" else ([args.host] if args.host in targets else [])
    for h in chosen:
        if args.host == "auto" and args.scope == "project" and h != "antigravity":
            parent_marker = os.path.dirname(os.path.dirname(targets[h]))
            if not os.path.isdir(parent_marker):
                continue
        results.append(f"[{h}] {_copy_skill_manifest(targets[h], force=args.force)}")

    bin_dir = os.path.expanduser("~/.local/bin") if os.name != "nt" else os.path.join(BC_ROOT, "bin")
    if args.host in ("auto", "cli"):
        wrapper = _install_cli_wrapper(bin_dir)
        results.append(f"[cli] INSTALLED wrapper -> {wrapper}")

    for line in results:
        print(" ", line)
    print("\nRun `begin-cut doctor` (or `python3 begin_cut.py doctor`) to verify your environment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
