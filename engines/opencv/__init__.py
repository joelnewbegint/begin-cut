"""09. OpenCV integration adapter (Apache-2.0 — motion analysis, tracking, palette)."""
from __future__ import annotations
import importlib.util
from typing import Any, Dict

import cv2
import numpy as np

LICENSE = "Apache-2.0"
REPO = "https://github.com/opencv/opencv.git"

def status() -> Dict[str, Any]:
    return {"engine": "opencv", "repo": REPO, "license": LICENSE, "installed": importlib.util.find_spec("cv2") is not None, "version": cv2.__version__}

def measure_video_motion(video_path: str, max_samples: int = 16) -> Dict[str, Any]:
    cap = cv2.VideoCapture(video_path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    step = max(1, total // max_samples)
    prev, mags = None, []
    for i in range(0, total, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, fr = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(cv2.resize(fr, (240, 135)), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            flow = cv2.calcOpticalFlowFarneback(prev, gray, None, 0.5, 2, 11, 2, 5, 1.1, 0)
            mags.append(float(np.mean(np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2))))
        prev = gray
    cap.release()
    return {"samples": len(mags), "motion_mean": round(float(np.mean(mags)) if mags else 0.0, 3), "motion_max": round(float(np.max(mags)) if mags else 0.0, 3)}
