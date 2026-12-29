"""API smoke tests for Begin Cut Studio backend."""

from __future__ import annotations

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from studio.backend.server import api_chat_plan, api_gallery, api_info, api_styles, ChatPlanRequest


def test_studio_api_endpoints():
    info = api_info()
    assert info["brand"] == "BEGIN CUT"
    assert len(info["color_presets"]) == 10
    assert len(info["transition_names"]) == 25
    assert len(info["effect_names"]) == 20
    assert len(info["camera_movements"]) == 19

    styles = api_styles()
    assert styles["count"] >= 40

    plan = api_chat_plan(ChatPlanRequest(message="Create a Tamil mystery documentary with paper collage"))
    assert plan["intent"]["language"] == "ta"
    assert "workflow_id" in plan["workflow"]

    gal = api_gallery()
    assert isinstance(gal["examples"], list)
    assert isinstance(gal["favorites"], list)
