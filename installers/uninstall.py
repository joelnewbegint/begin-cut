#!/usr/bin/env python3
"""Safe uninstaller for BEGIN CUT skill pointers & CLI wrapper."""

from __future__ import annotations

import os
import shutil


def main() -> int:
    home = os.path.expanduser("~")
    targets = [
        os.path.join(home, ".local", "bin", "begin-cut"),
        os.path.join(os.getcwd(), ".agents", "skills", "begin-cut"),
    ]
    removed = 0
    for t in targets:
        if os.path.islink(t) or os.path.isfile(t):
            os.unlink(t)
            print(f"REMOVED: {t}")
            removed += 1
        elif os.path.isdir(t) and os.path.exists(os.path.join(t, "BEGIN_CUT_HOME")):
            shutil.rmtree(t)
            print(f"REMOVED: {t}")
            removed += 1
    if not removed:
        print("No BEGIN CUT installed pointers found in default locations. Project files were untouched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
