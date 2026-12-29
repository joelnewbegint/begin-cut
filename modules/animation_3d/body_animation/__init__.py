"""Reusable 3D human body action pose solver (idle, walk, run, wave, dance, talk, romantic, suspense)."""

from __future__ import annotations

import math
from typing import Any, Dict, List

ACTION_NAMES: List[str] = [
    "idle", "breathing", "walk", "run", "jump", "sit", "wave", "talk", "dance",
    "happy", "sad", "surprise", "romantic", "suspense", "thinking",
]


def sample_pose(action: str, t: float, height: float = 1.76) -> Dict[str, List[float]]:
    """Return 3D world positions of key skeletal joints for time t (with arcs, breathing & anti-slide)."""
    act = (action or "idle").lower()
    sc = height / 1.76
    breathe = math.sin(t * 2.1) * 0.025 * sc
    phase = t * (7.2 if act == "run" else (4.6 if act == "walk" else 3.2))

    hip_y = (0.94 + abs(math.sin(phase)) * (0.04 if act in ("walk", "run") else 0.0)) * sc
    if act == "jump":
        hip_y += max(0.0, math.sin(t * 4.0)) * 0.55 * sc
    elif act == "sit":
        hip_y = 0.56 * sc

    swing = math.sin(phase) * (0.42 if act == "run" else (0.28 if act == "walk" else 0.04)) * sc
    foot_lift_l = max(0.0, math.cos(phase)) * (0.18 if act in ("walk", "run") else 0.0) * sc
    foot_lift_r = max(0.0, -math.cos(phase)) * (0.18 if act in ("walk", "run") else 0.0) * sc

    arm_l_y = (1.02 + breathe) * sc
    arm_r_y = (1.02 + breathe) * sc
    hand_l_z = -swing * 0.8
    hand_r_z = swing * 0.8

    if act == "wave":
        arm_r_y = (1.68 + math.sin(t * 8.0) * 0.08) * sc
        hand_r_z = math.sin(t * 8.0) * 0.16 * sc
    elif act in ("happy", "dance"):
        arm_l_y = (1.42 + math.sin(t * 6.5) * 0.24) * sc
        arm_r_y = (1.42 - math.sin(t * 6.5) * 0.24) * sc
        hip_y += abs(math.sin(t * 6.5)) * 0.05 * sc
    elif act == "talk":
        arm_l_y = (1.16 + math.sin(t * 4.2) * 0.08) * sc
        arm_r_y = (1.18 + math.cos(t * 3.8) * 0.09) * sc

    return {
        "pelvis": [0.0, hip_y, 0.0],
        "chest": [0.0, hip_y + 0.50 * sc + breathe, 0.0],
        "head": [math.sin(t * 1.4) * 0.03 * sc, hip_y + 0.82 * sc + breathe, 0.0],
        "shoulder_L": [-0.22 * sc, hip_y + 0.48 * sc + breathe, 0.0],
        "shoulder_R": [0.22 * sc, hip_y + 0.48 * sc + breathe, 0.0],
        "hand_L": [-0.46 * sc, arm_l_y, hand_l_z],
        "hand_R": [0.46 * sc, arm_r_y, hand_r_z],
        "hip_L": [-0.12 * sc, hip_y - 0.02 * sc, 0.0],
        "hip_R": [0.12 * sc, hip_y - 0.02 * sc, 0.0],
        "knee_L": [-0.12 * sc, max(0.28 * sc, 0.48 * sc + foot_lift_l * 0.5), swing * 0.5],
        "knee_R": [0.12 * sc, max(0.28 * sc, 0.48 * sc + foot_lift_r * 0.5), -swing * 0.5],
        "foot_L": [-0.12 * sc, foot_lift_l, swing if act != "sit" else 0.35 * sc],
        "foot_R": [0.12 * sc, foot_lift_r, -swing if act != "sit" else 0.35 * sc],
    }
