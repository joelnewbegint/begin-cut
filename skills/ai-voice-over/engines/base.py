"""Base unified voice engine interface & dataclasses."""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class VoiceInfo:
    voice_id: str
    name: str
    engine: str
    locale: str
    language: str
    gender: str = "Unknown"
    accent: str = ""
    styles: List[str] = field(default_factory=list)
    is_paid: bool = False
    is_local: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class VoiceRequest:
    text: str
    language: str = "en"
    locale: Optional[str] = None
    voice_id: Optional[str] = None
    gender: Optional[str] = None
    rate: str = "+0%"
    pitch: str = "+0Hz"
    volume: str = "+0%"
    emotion: str = "neutral"
    description: str = ""  # Used by Indic Parler TTS native style descriptions
    output_path: Optional[str] = None
    output_format: str = "wav"  # wav | mp3
    sample_rate: int = 48000
    allow_paid: bool = False
    use_cache: bool = True
    seed: Optional[int] = None

    def cache_key(self, engine_name: str) -> str:
        payload = {
            "engine": engine_name,
            "text": self.text,
            "language": self.language,
            "locale": self.locale,
            "voice_id": self.voice_id,
            "gender": self.gender,
            "rate": self.rate,
            "pitch": self.pitch,
            "volume": self.volume,
            "emotion": self.emotion,
            "description": self.description,
            "output_format": self.output_format,
            "sample_rate": self.sample_rate,
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:20]


@dataclass
class VoiceResult:
    engine: str
    voice_id: str
    language: str
    locale: str
    audio_path: str
    duration_s: float
    sample_rate: int
    format: str
    words: List[Dict[str, Any]] = field(default_factory=list)  # True timestamps only; [] if unavailable!
    timestamps_authentic: bool = False
    emotion_native: bool = False
    cached: bool = False
    is_paid: bool = False
    cost_note: str = "₹0 (free)"
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class VoiceEngine(ABC):
    """Unified interface implemented by every BEGIN CUT voice backend."""

    name: str = "base"
    priority: int = 99
    is_paid: bool = False
    is_local: bool = False
    supports_native_emotion: bool = False

    @abstractmethod
    def is_available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def availability_details(self) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def supported_languages(self) -> List[str]:
        raise NotImplementedError

    @abstractmethod
    def list_voices(self, language: Optional[str] = None, gender: Optional[str] = None) -> List[VoiceInfo]:
        raise NotImplementedError

    @abstractmethod
    def synthesize(self, req: VoiceRequest) -> VoiceResult:
        raise NotImplementedError

    def unload(self) -> None:
        """Release GPU/RAM weights if the engine holds lazy-loaded models."""
        return None
