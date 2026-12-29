"""Persistent multi-character voice profile system with speaker parsing & separate tracks."""

from __future__ import annotations

import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from ..engines import VoiceEngineRouter
from ..engines.base import VoiceRequest, VoiceResult

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PROFILES_PATH = os.path.join(ROOT, "assets", "voices", "profiles", "characters.json")

DEFAULT_CHARACTERS: Dict[str, Dict[str, Any]] = {
    "Narrator": {"voice_id": "ta-IN-ValluvarNeural", "language": "ta", "gender": "male", "rate": "-10%", "pitch": "-5Hz", "volume": "+0%", "description": "Deep Tamil documentary narrator", "cloned": False, "consent_verified": True},
    "Narrator_EN": {"voice_id": "en-US-ChristopherNeural", "language": "en", "gender": "male", "rate": "-8%", "pitch": "-5Hz", "volume": "+0%", "description": "Deep cinematic English narrator", "cloned": False, "consent_verified": True},
    "Investigator": {"voice_id": "en-GB-RyanNeural", "language": "en", "gender": "male", "rate": "-6%", "pitch": "-3Hz", "volume": "+2%", "description": "Serious adult male detective", "cloned": False, "consent_verified": True},
    "Meera": {"voice_id": "ta-IN-PallaviNeural", "language": "ta", "gender": "female", "rate": "+0%", "pitch": "+0Hz", "volume": "+0%", "description": "Natural adult Tamil female voice", "cloned": False, "consent_verified": True},
    "Arin": {"voice_id": "en-IN-PrabhatNeural", "language": "en", "gender": "male", "rate": "+2%", "pitch": "+0Hz", "volume": "+0%", "description": "Warm adult male voice", "cloned": False, "consent_verified": True},
    "Newsreader": {"voice_id": "en-IN-NeerjaNeural", "language": "en", "gender": "female", "rate": "+4%", "pitch": "+0Hz", "volume": "+2%", "description": "Professional news anchor", "cloned": False, "consent_verified": True},
}


def load_characters() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(PROFILES_PATH):
        os.makedirs(os.path.dirname(PROFILES_PATH), exist_ok=True)
        with open(PROFILES_PATH, "w", encoding="utf-8") as fh:
            json.dump(DEFAULT_CHARACTERS, fh, indent=2, ensure_ascii=False)
        return json.loads(json.dumps(DEFAULT_CHARACTERS))
    try:
        with open(PROFILES_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return {**DEFAULT_CHARACTERS, **data}
    except Exception:
        return json.loads(json.dumps(DEFAULT_CHARACTERS))


def save_character(name: str, profile: Dict[str, Any]) -> Dict[str, Any]:
    if profile.get("cloned") and not profile.get("consent_verified"):
        raise PermissionError("Cloned voices require explicit consent_verified=True authorization.")
    chars = load_characters()
    chars[name] = profile
    os.makedirs(os.path.dirname(PROFILES_PATH), exist_ok=True)
    with open(PROFILES_PATH, "w", encoding="utf-8") as fh:
        json.dump(chars, fh, indent=2, ensure_ascii=False)
    return chars[name]


def parse_dialogue_script(script: str, default_speaker: str = "Narrator") -> List[Tuple[str, str]]:
    """Parse `Speaker: line` dialogue scripts automatically."""
    turns: List[Tuple[str, str]] = []
    for raw_ln in (script or "").splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        m = re.match(r"^([A-Za-z0-9_ \u0B80-\u0BFF]{2,28})\s*:\s*(.+)$", ln)
        if m:
            turns.append((m.group(1).strip(), m.group(2).strip()))
        else:
            turns.append((default_speaker, ln))
    return turns


def synthesize_dialogue(
    script: str,
    out_dir: str,
    router: Optional[VoiceEngineRouter] = None,
    pause_between_ms: int = 350,
    language_override: Optional[str] = None,
    regenerate_index: Optional[int] = None,
) -> Dict[str, Any]:
    """Generate separate dialogue tracks + timeline schedule with reaction pauses."""
    os.makedirs(out_dir, exist_ok=True)
    rt = router or VoiceEngineRouter()
    chars = load_characters()
    turns = parse_dialogue_script(script)
    tracks: List[Dict[str, Any]] = []
    cursor_s = 0.0

    for idx, (speaker, line) in enumerate(turns, 1):
        prof = chars.get(speaker) or chars.get("Narrator_EN" if not language_override or language_override == "en" else "Narrator")
        lang = language_override or prof["language"]
        track_wav = os.path.join(out_dir, f"line_{idx:02d}_{speaker.lower().replace(' ', '_')}.wav")
        req = VoiceRequest(
            text=line,
            language=lang,
            voice_id=prof["voice_id"] if not language_override else None,
            gender=prof["gender"],
            rate=prof.get("rate", "+0%"),
            pitch=prof.get("pitch", "+0Hz"),
            volume=prof.get("volume", "+0%"),
            output_path=track_wav,
            output_format="wav",
            use_cache=(regenerate_index != idx),
        )
        res: VoiceResult = rt.synthesize(req)
        tracks.append({
            "index": idx,
            "speaker": speaker,
            "text": line,
            "start_s": round(cursor_s, 3),
            "end_s": round(cursor_s + res.duration_s, 3),
            "duration_s": res.duration_s,
            "audio_path": res.audio_path,
            "voice_id": res.voice_id,
            "words": res.words,
            "timestamps_authentic": res.timestamps_authentic,
        })
        cursor_s += res.duration_s + (pause_between_ms / 1000.0)

    return {"total_duration_s": round(cursor_s, 3), "tracks": tracks, "speaker_count": len(set(t["speaker"] for t in tracks))}
