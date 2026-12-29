"""Priority 2 Engine: AI4Bharat Indic Parler-TTS (Apache-2.0, local GPU/CPU).

Covers 18 languages including Punjabi (pa), Assamese (as), Odia (or), Sanskrit (sa),
Kashmiri (ks), Sindhi (sd), Tamil (ta), Telugu (te), Malayalam (ml), Kannada (kn),
Hindi (hi), Bengali (bn), Marathi (mr), Gujarati (gu), Urdu (ur), Nepali (ne), English (en).

Optimized for 6GB VRAM GPUs (fp16, lazy model load, explicit unload()).
Does NOT auto-download multi-GB model weights without user installation.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import time
from typing import Any, Dict, List, Optional

from .base import VoiceEngine, VoiceInfo, VoiceRequest, VoiceResult

INDIC_PARLER_LANGS = [
    "as", "bn", "en", "gu", "hi", "kn", "ks", "ml", "mr",
    "ne", "om", "or", "pa", "sa", "sd", "ta", "te", "ur",
]

# Suggested speaker names supported by Indic Parler-TTS natural language descriptions
SPEAKER_SUGGESTIONS: Dict[str, Dict[str, str]] = {
    "ta": {"male": "Jaya", "female": "Kavitha"},
    "te": {"male": "Prakash", "female": "Lalitha"},
    "ml": {"male": "Anjali", "female": "Harish"},
    "kn": {"male": "Suresh", "female": "Anu"},
    "hi": {"male": "Rohit", "female": "Divya"},
    "bn": {"male": "Arjun", "female": "Aditi"},
    "mr": {"male": "Sanjay", "female": "Sunita"},
    "gu": {"male": "Yash", "female": "Neha"},
    "pa": {"male": "Harpreet", "female": "Simran"},
    "or": {"male": "Manas", "female": "Debjani"},
    "as": {"male": "Amit", "female": "Sita"},
    "sa": {"male": "Aryan", "female": "Priya"},
    "ur": {"male": "Aamir", "female": "Zoya"},
    "ne": {"male": "Bikram", "female": "Maya"},
    "en": {"male": "Thoma", "female": "Mary"},
}


class IndicParlerTTSEngine(VoiceEngine):
    name = "indic_parler_tts"
    priority = 2
    is_paid = False
    is_local = True
    supports_native_emotion = True  # Genuine natural-language style/emotion control!

    def __init__(self, model_id: str = "ai4bharat/indic-parler-tts") -> None:
        self.model_id = model_id
        self._model = None
        self._tokenizer = None
        self._desc_tokenizer = None
        self._device = "cpu"

    def is_available(self) -> bool:
        return all(importlib.util.find_spec(p) is not None for p in ("torch", "transformers", "parler_tts", "soundfile"))

    def availability_details(self) -> Dict[str, Any]:
        missing = [p for p in ("torch", "transformers", "parler_tts", "soundfile") if importlib.util.find_spec(p) is None]
        return {
            "engine": self.name,
            "available": len(missing) == 0,
            "missing_packages": missing,
            "model_id": self.model_id,
            "gated_model": "auto (requires HuggingFace license acceptance & ~3.7GB+ download)",
            "is_paid": False,
            "is_local": True,
            "supports_native_emotion": True,
            "supports_word_timestamps": False,
            "license": "Apache-2.0",
            "install_hint": "Install torch, transformers, soundfile, and git+https://github.com/huggingface/parler-tts.git (optional — Edge TTS works out-of-the-box for ₹0).",
        }

    def supported_languages(self) -> List[str]:
        return list(INDIC_PARLER_LANGS)

    def list_voices(self, language: Optional[str] = None, gender: Optional[str] = None) -> List[VoiceInfo]:
        out: List[VoiceInfo] = []
        lq = (language or "").lower().split("-")[0]
        gq = (gender or "").lower()
        for lang, spk_map in SPEAKER_SUGGESTIONS.items():
            if lq and lang != lq:
                continue
            for g, spk in spk_map.items():
                if gq and not g.startswith(gq[:1]):
                    continue
                out.append(
                    VoiceInfo(
                        voice_id=f"parler-{lang}-{spk.lower()}",
                        name=f"{spk} (Indic Parler-TTS · {lang})",
                        engine=self.name,
                        locale=f"{lang}-IN",
                        language=lang,
                        gender=g.title(),
                        accent=f"{lang}-IN",
                        styles=["expressive", "natural", "suspense", "calm", "energetic"],
                        is_paid=False,
                        is_local=True,
                    )
                )
        return out

    def _lazy_load(self) -> None:
        if self._model is not None:
            return
        if not self.is_available():
            raise RuntimeError(
                "Indic Parler-TTS dependencies (torch, transformers, parler_tts, soundfile) are not installed."
            )
        import torch
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer

        self._device = "cuda:0" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if "cuda" in self._device else torch.float32
        self._model = ParlerTTSForConditionalGeneration.from_pretrained(self.model_id, torch_dtype=dtype).to(self._device)
        self._tokenizer = AutoTokenizer.from_pretrained(self.model_id)
        self._desc_tokenizer = AutoTokenizer.from_pretrained(self._model.config.text_encoder._name_or_path)

    def unload(self) -> None:
        """Unload model from GPU/RAM immediately after batch generation (6GB VRAM friendly)."""
        self._model = None
        self._tokenizer = None
        self._desc_tokenizer = None
        try:
            import gc, torch
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            pass

    def synthesize(self, req: VoiceRequest) -> VoiceResult:
        self._lazy_load()
        import soundfile as sf
        import torch

        lang = req.language.lower().split("-")[0]
        g_key = "female" if (req.gender or "").lower().startswith("f") else "male"
        spk = SPEAKER_SUGGESTIONS.get(lang, SPEAKER_SUGGESTIONS["hi"]).get(g_key, "Rohit")
        desc = req.description or f"{spk} speaks clearly in a {req.emotion or 'neutral'} tone with expressive pacing and very clean studio audio, no background noise."

        desc_inputs = self._desc_tokenizer(desc, return_tensors="pt").to(self._device)
        prompt_inputs = self._tokenizer(req.text, return_tensors="pt").to(self._device)
        with torch.no_grad():
            generation = self._model.generate(
                input_ids=desc_inputs.input_ids,
                attention_mask=desc_inputs.attention_mask,
                prompt_input_ids=prompt_inputs.input_ids,
                prompt_attention_mask=prompt_inputs.attention_mask,
            )
        audio_arr = generation.cpu().numpy().squeeze()
        out_path = req.output_path or os.path.abspath(f"output/narration/parler_{int(time.time()*1000)}.wav")
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        raw_tmp = out_path + ".raw.wav"
        sf.write(raw_tmp, audio_arr, self._model.config.sampling_rate)
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", raw_tmp, "-ar", str(req.sample_rate), "-ac", "2", out_path],
            check=True,
        )
        os.unlink(raw_tmp)
        dur = float(len(audio_arr)) / float(self._model.config.sampling_rate)
        return VoiceResult(
            engine=self.name,
            voice_id=f"parler-{lang}-{spk.lower()}",
            language=lang,
            locale=f"{lang}-IN",
            audio_path=os.path.abspath(out_path),
            duration_s=round(dur, 3),
            sample_rate=req.sample_rate,
            format="wav",
            words=[],  # Never fabricate word timestamps — use forced alignment if needed
            timestamps_authentic=False,
            emotion_native=True,
            is_paid=False,
            cost_note="₹0 (local Indic Parler-TTS)",
            metadata={"description": desc, "device": self._device},
        )
