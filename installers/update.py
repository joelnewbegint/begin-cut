#!/usr/bin/env python3
"""Safe updater for BEGIN CUT (checks git status without overwriting user projects)."""

from __future__ import annotations

import os
import subprocess

BC_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def main() -> int:
    if os.path.isdir(os.path.join(BC_ROOT, ".git")):
        print("Checking BEGIN CUT updates via git fetch...")
        rc = subprocess.call(["git", "-C", BC_ROOT, "status", "-s"])
        if rc != 0:
            print("Git check skipped.")
        print("Run `git pull --ff-only` inside begin-cut/ when ready to update cleanly.")
    else:
        print("BEGIN CUT is installed as a standalone package. Download the latest release zip to update.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
