"""Priority 1 Engine: Microsoft Edge TTS (Free online, 309 voices, 142 locales).

Uses the installed LGPL-3.0 `edge-tts` Python package via public API (no
upstream GPL/LGPL source copied into BEGIN CUT). Captures genuine neural
WordBoundary timestamps directly from the stream.
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import tempfile
import time
from typing import Any, Dict, List, Optional

from .base import VoiceEngine, VoiceInfo, VoiceRequest, VoiceResult

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CACHE_JSON = os.path.join(ROOT, "assets", "voices", "edge_voices_cache.json")

# Preferred defaults per language & gender (regional Indian Tamil + major international)
PREFERRED_VOICES: Dict[str, Dict[str, str]] = {
    "ta": {"male": "ta-IN-ValluvarNeural", "female": "ta-IN-PallaviNeural"},
    "ta-lk": {"male": "ta-LK-KumarNeural", "female": "ta-LK-SaranyaNeural"},
    "ta-my": {"male": "ta-MY-SuryaNeural", "female": "ta-MY-KaniNeural"},
    "ta-sg": {"male": "ta-SG-AnbuNeural", "female": "ta-SG-VenbaNeural"},
    "te": {"male": "te-IN-MohanNeural", "female": "te-IN-ShrutiNeural"},
    "ml": {"male": "ml-IN-MidhunNeural", "female": "ml-IN-SobhanaNeural"},
    "kn": {"male": "kn-IN-GaganNeural", "female": "kn-IN-SapnaNeural"},
    "hi": {"male": "hi-IN-MadhurNeural", "female": "hi-IN-SwaraNeural"},
    "bn": {"male": "bn-IN-BashkarNeural", "female": "bn-IN-TanishaaNeural"},
    "mr": {"male": "mr-IN-ManoharNeural", "female": "mr-IN-AarohiNeural"},
    "gu": {"male": "gu-IN-NiranjanNeural", "female": "gu-IN-DhwaniNeural"},
    "ur": {"male": "ur-IN-SalmanNeural", "female": "ur-IN-GulNeural"},
    "ne": {"male": "ne-NP-SagarNeural", "female": "ne-NP-HemkalaNeural"},
    "en": {"male": "en-US-ChristopherNeural", "female": "en-US-AriaNeural"},
    "en-in": {"male": "en-IN-PrabhatNeural", "female": "en-IN-NeerjaNeural"},
    "en-gb": {"male": "en-GB-RyanNeural", "female": "en-GB-SoniaNeural"},
    "fr": {"male": "fr-FR-HenriNeural", "female": "fr-FR-DeniseNeural"},
    "es": {"male": "es-ES-AlvaroNeural", "female": "es-ES-ElviraNeural"},
    "de": {"male": "de-DE-ConradNeural", "female": "de-DE-KatjaNeural"},
    "ja": {"male": "ja-JP-KeitaNeural", "female": "ja-JP-NanamiNeural"},
    "ko": {"male": "ko-KR-InJoonNeural", "female": "ko-KR-SunHiNeural"},
    "zh": {"male": "zh-CN-YunxiNeural", "female": "zh-CN-XiaoxiaoNeural"},
    "ar": {"male": "ar-SA-HamedNeural", "female": "ar-SA-ZariyahNeural"},
    "ru": {"male": "ru-RU-DmitryNeural", "female": "ru-RU-SvetlanaNeural"},
    "it": {"male": "it-IT-DiegoNeural", "female": "it-IT-ElsaNeural"},
    "pt": {"male": "pt-BR-AntonioNeural", "female": "pt-BR-FranciscaNeural"},
    "tr": {"male": "tr-TR-AhmetNeural", "female": "tr-TR-EmelNeural"},
    "id": {"male": "id-ID-ArdiNeural", "female": "id-ID-GadisNeural"},
}


def _probe_duration(path: str) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        text=True,
        timeout=15,
    ).strip()
    return float(out)


def _normalize_rate(rate: str) -> str:
    s = (rate or "+0%").strip()
    if s.endswith("%"):
        if not s.startswith(("+", "-")):
            s = "+" + s
        return s
    return "+0%"


def _normalize_pitch(pitch: str) -> str:
    s = (pitch or "+0Hz").strip()
    if s.lower().endswith("hz"):
        if not s.startswith(("+", "-")):
            s = "+" + s
        return s[:-2] + "Hz"
    return "+0Hz"


def _normalize_volume(vol: str) -> str:
    s = (vol or "+0%").strip()
    if s.endswith("%"):
        if not s.startswith(("+", "-")):
            s = "+" + s
        return s
    return "+0%"


class EdgeTTSEngine(VoiceEngine):
    name = "edge_tts"
    priority = 1
    is_paid = False
    is_local = False
    supports_native_emotion = False  # Uses rate/pitch/volume + punctuation (honestly disclosed!)

    def __init__(self) -> None:
        self._voices_cache: Optional[List[Dict[str, Any]]] = None

    def is_available(self) -> bool:
        try:
            import edge_tts  # noqa: F401
            return True
        except Exception:
            return False

    def availability_details(self) -> Dict[str, Any]:
        avail = self.is_available()
        version = ""
        if avail:
            import edge_tts
            version = getattr(edge_tts, "__version__", "")
        cached = self._load_raw_voices(allow_fetch=False)
        return {
            "engine": self.name,
            "available": avail,
            "version": version,
            "is_paid": False,
            "is_local": False,
            "requires_internet": True,
            "cached_voices": len(cached),
            "supports_native_emotion": False,
            "emotion_note": "Uses rate, pitch, volume, and punctuation pacing (simulated style presets).",
            "supports_word_timestamps": True,
            "license": "LGPL-3.0 Python package (invoked as installed dependency, not vendored)",
        }

    def _load_raw_voices(self, allow_fetch: bool = True) -> List[Dict[str, Any]]:
        if self._voices_cache is not None:
            return self._voices_cache
        if os.path.exists(CACHE_JSON):
            try:
                with open(CACHE_JSON, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if isinstance(data, list) and data:
                    self._voices_cache = data
                    return data
            except Exception:
                pass
        if allow_fetch and self.is_available():
            try:
                import edge_tts
                data = asyncio.run(edge_tts.list_voices())
                os.makedirs(os.path.dirname(CACHE_JSON), exist_ok=True)
                with open(CACHE_JSON, "w", encoding="utf-8") as fh:
                    json.dump(data, fh, indent=2, ensure_ascii=False)
                self._voices_cache = data
                return data
            except Exception:
                pass
        return []

    def refresh_voices(self) -> int:
        if not self.is_available():
            return 0
        import edge_tts
        data = asyncio.run(edge_tts.list_voices())
        os.makedirs(os.path.dirname(CACHE_JSON), exist_ok=True)
        with open(CACHE_JSON, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        self._voices_cache = data
        return len(data)

    def supported_languages(self) -> List[str]:
        raw = self._load_raw_voices(allow_fetch=False)
        langs = sorted(set(v.get("Locale", "").split("-")[0].lower() for v in raw if v.get("Locale")))
        return langs

    def list_voices(self, language: Optional[str] = None, gender: Optional[str] = None) -> List[VoiceInfo]:
        raw = self._load_raw_voices(allow_fetch=True)
        out: List[VoiceInfo] = []
        lq = (language or "").lower().strip()
        gq = (gender or "").lower().strip()
        for v in raw:
            loc = v.get("Locale", "")
            base_lang = loc.split("-")[0].lower() if loc else ""
            g = str(v.get("Gender", "Unknown"))
            if lq and not (loc.lower().startswith(lq) or base_lang == lq):
                continue
            if gq and g.lower() != gq:
                continue
            sn = v.get("ShortName", "")
            out.append(
                VoiceInfo(
                    voice_id=sn,
                    name=v.get("FriendlyName", sn),
                    engine=self.name,
                    locale=loc,
                    language=base_lang,
                    gender=g,
                    accent=loc,
                    styles=["general"],
                    is_paid=False,
                    is_local=False,
                )
            )
        return out

    def resolve_voice(self, language: str, gender: Optional[str] = None, locale: Optional[str] = None, voice_id: Optional[str] = None) -> Optional[VoiceInfo]:
        voices = self.list_voices()
        if voice_id:
            match = next((v for v in voices if v.voice_id.lower() == voice_id.lower()), None)
            if match:
                return match
        g_key = "female" if (gender or "").lower().startswith("f") else "male"
        lang_key = (locale or language or "en").lower()
        pref_id = PREFERRED_VOICES.get(lang_key, {}).get(g_key) or PREFERRED_VOICES.get(language.lower(), {}).get(g_key)
        if pref_id:
            match = next((v for v in voices if v.voice_id == pref_id), None)
            if match:
                return match
        # Dynamic match by locale/language + gender
        cands = self.list_voices(language=locale or language, gender=g_key)
        if cands:
            return cands[0]
        cands = self.list_voices(language=language)
        return cands[0] if cands else None

    async def _stream_tts(self, text: str, voice_id: str, rate: str, pitch: str, volume: str, out_mp3: str) -> List[Dict[str, Any]]:
        import edge_tts

        comm = edge_tts.Communicate(
            text=text,
            voice=voice_id,
            rate=rate,
            pitch=pitch,
            volume=volume,
            boundary="WordBoundary",
        )
        words: List[Dict[str, Any]] = []
        with open(out_mp3, "wb") as fh:
            async for chunk in comm.stream():
                ctype = chunk.get("type")
                if ctype == "audio":
                    fh.write(chunk["data"])
                elif ctype == "WordBoundary":
                    st = chunk["offset"] / 10_000_000.0
                    dur = chunk["duration"] / 10_000_000.0
                    words.append({
                        "text": chunk["text"],
                        "start": round(st, 3),
                        "end": round(st + dur, 3),
                    })
        return words

    def synthesize(self, req: VoiceRequest) -> VoiceResult:
        if not self.is_available():
            raise RuntimeError("edge-tts package is not installed.")
        if not (req.text or "").strip():
            raise ValueError("Voice synthesis text cannot be empty.")

        vinfo = self.resolve_voice(req.language, gender=req.gender, locale=req.locale, voice_id=req.voice_id)
        if not vinfo:
            raise ValueError(
                f"Language/locale '{req.locale or req.language}' is not supported by Edge TTS. "
                f"Available locales include ta-IN/LK/MY/SG, te-IN, ml-IN, kn-IN, hi-IN, bn-IN, mr-IN, gu-IN, ur-IN, ne-NP, en-IN/US/GB."
            )

        rate = _normalize_rate(req.rate)
        pitch = _normalize_pitch(req.pitch)
        volume = _normalize_volume(req.volume)
        out_fmt = (req.output_format or "wav").lower()
        out_path = req.output_path or os.path.join(ROOT, "output", "narration", f"edge_{int(time.time()*1000)}.{out_fmt}")
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            tmp_mp3 = tf.name
        try:
            words: List[Dict[str, Any]] = []
            last_exc: Optional[Exception] = None
            for attempt in range(3):
                try:
                    words = asyncio.run(self._stream_tts(req.text.strip(), vinfo.voice_id, rate, pitch, volume, tmp_mp3))
                    if os.path.exists(tmp_mp3) and os.path.getsize(tmp_mp3) >= 256:
                        last_exc = None
                        break
                except Exception as exc:
                    last_exc = exc
                    if attempt < 2:
                        time.sleep(1.5 * (attempt + 1))
            if last_exc is not None:
                raise last_exc
            if not os.path.exists(tmp_mp3) or os.path.getsize(tmp_mp3) < 256:
                raise RuntimeError(f"Edge TTS returned empty audio for voice {vinfo.voice_id}.")
            if out_fmt == "wav":
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", tmp_mp3, "-ar", str(req.sample_rate), "-ac", "2", "-c:a", "pcm_s16le", out_path,
                    ],
                    check=True,
                )
            else:
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                        "-i", tmp_mp3, "-ar", str(req.sample_rate), "-ac", "2", "-b:a", "192k", out_path,
                    ],
                    check=True,
                )
        finally:
            if os.path.exists(tmp_mp3):
                os.unlink(tmp_mp3)

        dur = _probe_duration(out_path)
        return VoiceResult(
            engine=self.name,
            voice_id=vinfo.voice_id,
            language=vinfo.language,
            locale=vinfo.locale,
            audio_path=os.path.abspath(out_path),
            duration_s=round(dur, 3),
            sample_rate=req.sample_rate,
            format=out_fmt,
            words=words,
            timestamps_authentic=bool(words),
            emotion_native=False,
            cached=False,
            is_paid=False,
            cost_note="₹0 (free online Edge TTS)",
            warnings=[] if req.emotion in ("neutral", "", None) else [
                f"Emotion '{req.emotion}' is simulated via rate/pitch/volume adjustments on Edge TTS."
            ],
            metadata={"rate": rate, "pitch": pitch, "volume": volume},
        )
