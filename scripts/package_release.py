#!/usr/bin/env python3
"""Package BEGIN CUT v1.0.0 distributable release archives and SHA-256 checksums.

Keeps the core skill lightweight by excluding `.venv`, `projects/`, caches, and
temporary files. Does NOT publish anything to GitHub or external services.
"""

from __future__ import annotations

import hashlib
import os
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST = os.path.join(ROOT, "dist")

EXCLUDE_DIRS = {".venv", "__pycache__", ".pytest_cache", ".git", "dist", "projects", "cache", "node_modules", "output", ".voice_cache"}
EXCLUDE_EXTS = {".pyc", ".db", ".tmp"}


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _should_skip(rel_path: str) -> bool:
    parts = set(rel_path.split(os.sep))
    if parts & EXCLUDE_DIRS:
        return True
    if os.path.splitext(rel_path)[1].lower() in EXCLUDE_EXTS:
        return True
    return False


def _zip_dir(out_zip: str, include_examples: bool = False, extra_filter=None) -> str:
    os.makedirs(DIST, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDE_DIRS]
            for fn in sorted(filenames):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                if _should_skip(rel):
                    continue
                if not include_examples and rel.startswith(("examples" + os.sep, "gallery" + os.sep)):
                    # Keep gallery JSON metadata lightweight even in core zip
                    if not (rel.startswith("gallery" + os.sep) and rel.endswith(".json")):
                        continue
                if extra_filter and not extra_filter(rel):
                    continue
                zf.write(full, arcname=os.path.join("begin-cut", rel))
    return out_zip


def main() -> int:
    os.makedirs(DIST, exist_ok=True)
    artifacts = []

    # 1. Lightweight skill package (.skill)
    skill_pkg = os.path.join(DIST, "begin-cut.skill")
    with zipfile.ZipFile(skill_pkg, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDE_DIRS]
            for fn in sorted(filenames):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                if _should_skip(rel):
                    continue
                if rel.startswith(("examples" + os.sep, "styles" + os.sep + "previews" + os.sep, os.path.join("assets", "voices", "samples") + os.sep)):
                    continue
                zf.write(full, arcname=os.path.join("begin-cut", rel))
    artifacts.append(skill_pkg)

    # 2. Core versioned archive & platform packages
    artifacts.append(_zip_dir(os.path.join(DIST, "begin-cut-v1.0.0.zip"), include_examples=False))
    artifacts.append(_zip_dir(os.path.join(DIST, "begin-cut-linux.zip"), include_examples=False, extra_filter=lambda r: not r.endswith(".ps1")))
    artifacts.append(_zip_dir(os.path.join(DIST, "begin-cut-windows.zip"), include_examples=False, extra_filter=lambda r: not r.endswith(".sh")))
    artifacts.append(_zip_dir(os.path.join(DIST, "begin-cut-macos.zip"), include_examples=False, extra_filter=lambda r: not r.endswith(".ps1")))

    # Write SHA256SUMS.txt
    sums_path = os.path.join(DIST, "SHA256SUMS.txt")
    lines = []
    for p in artifacts:
        sz_mb = os.path.getsize(p) / (1024 * 1024)
        digest = _sha256(p)
        lines.append(f"{digest}  {os.path.basename(p)}")
        print(f"[PACK] {os.path.basename(p):<28} {sz_mb:6.2f} MB  sha256={digest[:16]}...")
    with open(sums_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"[OK] Checksums -> {sums_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
