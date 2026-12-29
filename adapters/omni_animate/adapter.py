"""Read-only environment hook for optional user-installed Omni Animate Studio.

Upstream omnieditxstudio-IT/antigravity-animation-skill carries a Restricted Use
License forbidding redistribution and derivatives. ZERO code or assets from it
are copied or redistributed inside BEGIN CUT.
"""

from __future__ import annotations

import os
from typing import Any, Dict


def status() -> Dict[str, Any]:
    env_path = os.environ.get("OMNI_ANIMATE_PATH", "")
    return {
        "adapter": "omni_animate",
        "upstream_license": "Restricted Use License (All Rights Reserved — zero code copied)",
        "local_implementation": "BEGIN CUT original stickman, 2-bone IK, 2.5D parallax, map, camera & QA engines",
        "external_install_detected": bool(env_path and os.path.isdir(env_path)),
    }
