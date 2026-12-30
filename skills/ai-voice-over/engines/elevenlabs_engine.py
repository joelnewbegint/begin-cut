"""Priority 4 Engine: Optional ElevenLabs Premium REST Adapter.

STRICT POLICY:
- Zero code copied from upstream elevenlabs/plugin (no root LICENSE file).
- NEVER activates unless BOTH `ELEVENLABS_API_KEY` is set AND `allow_paid=True`
  is explicitly passed by the user. Default software budget is ₹0.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
import urllib.request
from typing import Any, Dict, List, Optional

from .base import VoiceEngine, VoiceInfo, VoiceRequest, VoiceResult


class ElevenLabsEngine(VoiceEngine):
    name = "elevenlabs"
    priority = 4
    is_paid = True
    is_local = False
    supports_native_emotion = True

    API_BASE = "https://api.elevenlabs.io/v1"

    def is_available(self) -> bool:
        return bool(os.environ.get("ELEVENLABS_API_KEY"))

    def availability_details(self) -> Dict[str, Any]:
        configured = self.is_available()
        return {
            "engine": self.name,
            "available": configured,
            "configured": configured,
            "is_paid": True,
            "requires_explicit_permission": True,
            "supports_native_emotion": True,
            "note": "Strictly optional paid provider. Blocked unless ELEVENLABS_API_KEY is set AND allow_paid=True.",
        }

    def supported_languages(self) -> List[str]:
        return ["en", "ta", "hi", "te", "ml", "kn", "bn", "fr", "es", "de", "ja", "ko", "zh", "ar", "ru", "it", "pt", "tr", "id"]

    def list_voices(self, language: Optional[str] = None, gender: Optional[str] = None) -> List[VoiceInfo]:
        if not self.is_available():
            return []
        try:
            http_req = urllib.request.Request(
                f"{self.API_BASE}/voices",
                headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
                method="GET",
            )
            with urllib.request.urlopen(http_req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            out = []
            for v in data.get("voices", []):
                out.append(VoiceInfo(v["voice_id"], v["name"], self.name, "multi", language or "multi", v.get("labels", {}).get("gender", "Unknown"), is_paid=True, is_local=False))
            return out
        except Exception:
            return []

    def synthesize(self, req: VoiceRequest) -> VoiceResult:
        if not req.allow_paid:
            raise PermissionError(
                "ElevenLabs is a PAID service and is blocked under the default ₹0 budget. "
                "Pass allow_paid=True explicitly to authorize."
            )
        api_key = os.environ.get("ELEVENLABS_API_KEY")
        if not api_key:
            raise RuntimeError("ELEVENLABS_API_KEY environment variable is not set.")
        voice_id = req.voice_id or "21m00Tcm4TlvDq8ikWAM"
        url = f"{self.API_BASE}/text-to-speech/{voice_id}"
        payload = {
            "text": req.text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.78, "style": 0.35},
        }
        http_req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"xi-api-key": api_key, "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(http_req, timeout=45) as resp:
            audio_bytes = resp.read()
        out_path = req.output_path or os.path.abspath(f"output/narration/eleven_{int(time.time()*1000)}.{req.output_format}")
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            tf.write(audio_bytes)
            tmp_mp3 = tf.name
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", tmp_mp3, "-ar", str(req.sample_rate), "-ac", "2", out_path],
                check=True,
            )
        finally:
            if os.path.exists(tmp_mp3):
                os.unlink(tmp_mp3)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", out_path], text=True).strip())
        return VoiceResult(
            engine=self.name, voice_id=voice_id, language=req.language, locale=req.locale or req.language,
            audio_path=os.path.abspath(out_path), duration_s=round(dur, 3), sample_rate=req.sample_rate,
            format=req.output_format, words=[], timestamps_authentic=False, emotion_native=True,
            is_paid=True, cost_note="Paid ElevenLabs API call (user-authorized)",
        )
