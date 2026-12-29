#!/usr/bin/env python3
"""Standalone doctor entry point delegating to core diagnostics."""

from __future__ import annotations

import os
import sys

BC_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BC_ROOT not in sys.path:
    sys.path.insert(0, BC_ROOT)

from begin_cut import main

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "doctor", *sys.argv[1:]]
    raise SystemExit(main())
