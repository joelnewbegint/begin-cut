"""Unified VoiceEngineRouter with priority fallback, caching, and budget guard."""

from __future__ import annotations

import json
import os
import shutil
from typing import Any, Dict, List, Optional

from .base import VoiceEngine, VoiceInfo, VoiceRequest, VoiceResult
from .edge_tts_engine import EdgeTTSEngine
from .elevenlabs_engine import ElevenLabsEngine
from .indic_parler_engine import IndicParlerTTSEngine
from .indic_tts_engine import IndicTTSEngine

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DEFAULT_CACHE_DIR = os.path.join(ROOT, "output", "narration", ".voice_cache")


class VoiceEngineRouter:
    """Routes TTS requests across Edge TTS -> Indic Parler -> Indic TTS -> ElevenLabs (opt-in)."""

    def __init__(self, cache_dir: str = DEFAULT_CACHE_DIR) -> None:
        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)
        self.engines: Dict[str, VoiceEngine] = {
            "edge_tts": EdgeTTSEngine(),
            "indic_parler_tts": IndicParlerTTSEngine(),
            "indic_tts": IndicTTSEngine(),
            "elevenlabs": ElevenLabsEngine(),
        }
        self.priority_order = ["edge_tts", "indic_parler_tts", "indic_tts", "elevenlabs"]

    def status_report(self) -> Dict[str, Any]:
        return {name: self.engines[name].availability_details() for name in self.priority_order}

    def list_voices(self, language: Optional[str] = None, gender: Optional[str] = None, engine: Optional[str] = None) -> List[VoiceInfo]:
        out: List[VoiceInfo] = []
        targets = [engine] if engine and engine in self.engines else self.priority_order
        for name in targets:
            eng = self.engines[name]
            if name == "elevenlabs" and not eng.is_available():
                continue
            out.extend(eng.list_voices(language=language, gender=gender))
        return out

    def check_language_support(self, language: str) -> Dict[str, Any]:
        lang = (language or "").lower().split("-")[0]
        supporting = []
        for name in self.priority_order:
            eng = self.engines[name]
            if lang in eng.supported_languages():
                supporting.append({"engine": name, "available": eng.is_available(), "is_paid": eng.is_paid, "is_local": eng.is_local})
        alternatives = ["ta", "te", "ml", "kn", "hi", "bn", "mr", "gu", "ur", "ne", "en"]
        return {
            "language": lang,
            "supported_right_now": any(s["available"] and not s["is_paid"] for s in supporting),
            "engines": supporting,
            "suggested_alternatives": [] if any(s["available"] for s in supporting) else alternatives,
        }

    def select_engine(self, req: VoiceRequest, preferred: Optional[str] = None) -> VoiceEngine:
        lang = (req.language or "en").lower().split("-")[0]
        if preferred:
            if preferred not in self.engines:
                raise ValueError(f"Unknown voice engine: {preferred}")
            eng = self.engines[preferred]
            if eng.is_paid and not req.allow_paid:
                raise PermissionError(f"Engine '{preferred}' is paid and requires allow_paid=True.")
            if not eng.is_available():
                raise RuntimeError(f"Requested engine '{preferred}' is not available on this system.")
            return eng

        # Auto priority: Edge TTS -> Indic Parler -> Indic TTS -> ElevenLabs (only if allow_paid)
        for name in self.priority_order:
            eng = self.engines[name]
            if eng.is_paid and not req.allow_paid:
                continue
            if eng.is_available() and lang in eng.supported_languages():
                return eng

        # Never silently replace an unsupported language! Raise explicit helpful alternatives.
        sup = self.check_language_support(lang)
        raise ValueError(
            f"Language '{lang}' is not available on any currently active free voice engine. "
            f"Engines listing '{lang}': {sup['engines']}. "
            f"Active alternatives: {sup['suggested_alternatives']}."
        )

    def synthesize(self, req: VoiceRequest, preferred_engine: Optional[str] = None) -> VoiceResult:
        eng = self.select_engine(req, preferred=preferred_engine)
        ck = req.cache_key(eng.name)
        meta_p = os.path.join(self.cache_dir, f"{ck}.json")
        audio_p = os.path.join(self.cache_dir, f"{ck}.{req.output_format}")

        if req.use_cache and os.path.exists(meta_p) and os.path.exists(audio_p) and os.path.getsize(audio_p) > 256:
            with open(meta_p, "r", encoding="utf-8") as fh:
                meta = json.load(fh)
            dest = req.output_path or audio_p
            if os.path.abspath(dest) != os.path.abspath(audio_p):
                os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
                shutil.copy2(audio_p, dest)
            meta["audio_path"] = os.path.abspath(dest)
            meta["cached"] = True
            return VoiceResult(**meta)

        res = eng.synthesize(req)
        # Save into cache cleanly
        if req.use_cache:
            shutil.copy2(res.audio_path, audio_p)
            with open(meta_p, "w", encoding="utf-8") as fh:
                json.dump(res.to_dict(), fh, indent=2, ensure_ascii=False)
        return res

    def unload_all(self) -> None:
        for eng in self.engines.values():
            eng.unload()
