"""Emotion-aware transitions wrapper reusing modules/transitions/engine.py."""
from modules.transitions.engine import TRANSITION_NAMES, apply_transition

EMOTION_TRANSITION_MAP = {
    "rain": "cross_dissolve",
    "love": "light_leak",
    "memories": "paper_tear",
    "separation": "fade",
    "heartbreak": "ink_spread",
    "hope": "film_burn",
    "moonlight": "lens_blur",
    "reunion": "watercolor_reveal",
}


def pick_transition_for_concept(concept: str) -> str:
    return EMOTION_TRANSITION_MAP.get((concept or "").lower(), "cross_dissolve")


__all__ = ["TRANSITION_NAMES", "apply_transition", "pick_transition_for_concept"]
