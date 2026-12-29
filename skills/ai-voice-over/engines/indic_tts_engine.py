"""Priority 3 Engine: AI4Bharat Indic-TTS local fallback adapter (MIT License)."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from .base import VoiceEngine, VoiceInfo, VoiceRequest, VoiceResult

INDIC_TTS_LANGS = ["as", "bn", "brx", "en", "gu", "hi", "kn", "ml", "mni", "mr", "or", "pa", "raj", "ta", "te"]


class IndicTTSEngine(VoiceEngine):
    name = "indic_tts"
    priority = 3
    is_paid = False
    is_local = True
    supports_native_emotion = False

    def __init__(self, models_dir: Optional[str] = None) -> None:
        self.models_dir = models_dir or os.environ.get("INDIC_TTS_MODELS_DIR", "")

    def is_available(self) -> bool:
        return bool(self.models_dir and os.path.isdir(self.models_dir))

    def availability_details(self) -> Dict[str, Any]:
        return {
            "engine": self.name,
            "available": self.is_available(),
            "models_dir": self.models_dir or "(not configured — set INDIC_TTS_MODELS_DIR)",
            "is_paid": False,
            "is_local": True,
            "supports_native_emotion": False,
            "license": "MIT (AI4Bharat/Indic-TTS)",
            "supported_languages": INDIC_TTS_LANGS,
            "install_hint": "Optional local fallback. Set INDIC_TTS_MODELS_DIR to downloaded FastPitch/HiFi-GAN checkpoints.",
        }

    def supported_languages(self) -> List[str]:
        return list(INDIC_TTS_LANGS)

    def list_voices(self, language: Optional[str] = None, gender: Optional[str] = None) -> List[VoiceInfo]:
        lq = (language or "").lower().split("-")[0]
        gq = (gender or "").lower()
        out: List[VoiceInfo] = []
        for lang in INDIC_TTS_LANGS:
            if lq and lang != lq:
                continue
            for g in ("Male", "Female"):
                if gq and not g.lower().startswith(gq[:1]):
                    continue
                out.append(VoiceInfo(f"indictts-{lang}-{g.lower()}", f"Indic-TTS {lang} ({g})", self.name, f"{lang}-IN", lang, g, is_paid=False, is_local=True))
        return out

    def synthesize(self, req: VoiceRequest) -> VoiceResult:
        if not self.is_available():
            raise RuntimeError(
                "Indic-TTS local checkpoints are not configured (set INDIC_TTS_MODELS_DIR). "
                "Edge TTS is active as the free primary engine."
            )
        raise NotImplementedError("Local checkpoint invocation requires AI4Bharat FastPitch/HiFi-GAN runtime.")
