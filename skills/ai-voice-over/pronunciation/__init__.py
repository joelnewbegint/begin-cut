"""Pronunciation, Tanglish->spoken Tamil, currency/number/date verbalizer."""

from __future__ import annotations

import json
import os
import re
from typing import Dict, List, Tuple

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DICT_PATH = os.path.join(ROOT, "assets", "voices", "pronunciation_dict.json")

# Practical Tanglish phrase & word map for natural spoken Tamil conversion
TANGLISH_MAP: List[Tuple[str, str]] = [
    ("vanakkam makkale", "வணக்கம் மக்களே"),
    ("eppadi irukkeenga", "எப்படி இருக்கீங்க"),
    ("eppadi irukku", "எப்படி இருக்கு"),
    ("romba nalla", "ரொம்ப நல்லா"),
    ("iravu mani pannirandu", "இரவு மணி பன்னிரண்டு"),
    ("vanakkam", "வணக்கம்"),
    ("nandri", "நன்றி"),
    ("intha", "இந்த"),
    ("indha", "இந்த"),
    ("andha", "அந்த"),
    ("oru", "ஒரு"),
    ("kathai", "கதை"),
    ("katha", "கதை"),
    ("iravu", "இரவு"),
    ("marma", "மர்ம"),
    ("marmam", "மர்மம்"),
    ("unmai", "உண்மை"),
    ("ragasiyam", "ரகசியம்"),
    ("thigil", "திகில்"),
    ("paaru", "பாரு"),
    ("paarunga", "பாருங்க"),
    ("sollu", "சொல்லு"),
    ("sollunga", "சொல்லுங்க"),
    ("solla", "சொல்ல"),
    ("pogiren", "போகிறேன்"),
    ("poren", "போறேன்"),
    ("vandhen", "வந்தேன்"),
    ("kodu", "கொடு"),
    ("kodunga", "கொடுங்க"),
    ("pannunga", "பண்ணுங்க"),
    ("panni", "பண்ணி"),
    ("irukku", "இருக்கு"),
    ("illa", "இல்ல"),
    ("venum", "வேணும்"),
    ("vendum", "வேண்டும்"),
    ("naan", "நான்"),
    ("nee", "நீ"),
    ("avan", "அவன்"),
    ("aval", "அவள்"),
    ("ungal", "உங்கள்"),
    ("enga", "எங்க"),
    ("enna", "என்ன"),
    ("ippo", "இப்போ"),
    ("appo", "அப்போ"),
    ("aana", "ஆனா"),
    ("nalla", "நல்ல"),
    ("romba", "ரொம்ப"),
    ("semma", "செம்ம"),
    ("vazhkai", "வாழ்க்கை"),
    ("amma", "அம்மா"),
    ("appa", "அப்பா"),
    ("thambi", "தம்பி"),
    ("anna", "அண்ணா"),
    ("akka", "அக்கா"),
    ("makkale", "மக்களே"),
    ("manam", "மனம்"),
    ("kanavu", "கனவு"),
    ("ulagam", "உலகம்"),
    ("varum", "வரும்"),
    ("pogum", "போகும்"),
    ("vaanga", "வாங்க"),
    ("video", "வீடியோ"),
    ("story", "கதை"),
    ("thriller", "த்ரில்லர்"),
    ("secret", "ரகசியம்"),
]

DEFAULT_PRONUNCIATION: Dict[str, str] = {
    "BEGIN CUT": "Begin Cut",
    "AI": "A I",
    "API": "A P I",
    "FFmpeg": "F F mpeg",
    "LUFS": "luffs",
    "dBTP": "decibels true peak",
    "SRT": "S R T",
    "TTS": "T T S",
    "பிகின் கட்": "பிகின் கட்",
}


def load_pronunciation_dict() -> Dict[str, str]:
    if not os.path.exists(DICT_PATH):
        os.makedirs(os.path.dirname(DICT_PATH), exist_ok=True)
        with open(DICT_PATH, "w", encoding="utf-8") as fh:
            json.dump(DEFAULT_PRONUNCIATION, fh, indent=2, ensure_ascii=False)
        return dict(DEFAULT_PRONUNCIATION)
    try:
        with open(DICT_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return {**DEFAULT_PRONUNCIATION, **data}
    except Exception:
        return dict(DEFAULT_PRONUNCIATION)


def save_pronunciation_entry(term: str, spoken: str) -> Dict[str, str]:
    d = load_pronunciation_dict()
    d[term] = spoken
    os.makedirs(os.path.dirname(DICT_PATH), exist_ok=True)
    with open(DICT_PATH, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=2, ensure_ascii=False)
    return d


def tanglish_to_tamil(text: str) -> str:
    """Convert common Tanglish phrases/words into natural spoken Tamil script."""
    out = text
    for src, dst in TANGLISH_MAP:
        out = re.sub(rf"\b{re.escape(src)}\b", dst, out, flags=re.IGNORECASE)
    return out


def normalize_numbers_currency_dates(text: str, language: str = "en") -> str:
    """Verbalize currency symbols, percentages, and common ISO dates cleanly."""
    out = text
    if language == "ta":
        out = re.sub(r"₹\s*([\d,]+)", r"\1 ரூபாய்", out)
        out = re.sub(r"\$\s*([\d,]+)", r"\1 டாலர்", out)
        out = re.sub(r"(\d+)\s*%", r"\1 சதவீதம்", out)
    else:
        out = re.sub(r"₹\s*([\d,]+)", r"\1 rupees", out)
        out = re.sub(r"\$\s*([\d,]+)", r"\1 dollars", out)
        out = re.sub(r"(\d+)\s*%", r"\1 percent", out)
    # 2026-12-29 -> 29 December 2026
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    def _date_sub(m: re.Match[str]) -> str:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12:
            return f"{d} {months[mo - 1]} {y}"
        return m.group(0)
    out = re.sub(r"\b(\d{4})-(\d{2})-(\d{2})\b", _date_sub, out)
    return out


def prepare_text_for_tts(text: str, language: str = "en", custom_dict: Dict[str, str] | None = None, convert_tanglish: bool = True) -> str:
    """Full pronunciation pre-processor for crisp, natural TTS delivery."""
    out = (text or "").strip()
    if convert_tanglish and language == "tanglish":
        out = tanglish_to_tamil(out)
        language = "ta"
    out = normalize_numbers_currency_dates(out, language=language)
    pdict = custom_dict if custom_dict is not None else load_pronunciation_dict()
    for term, spoken in sorted(pdict.items(), key=lambda x: len(x[0]), reverse=True):
        if term.isascii():
            out = re.sub(rf"\b{re.escape(term)}\b", spoken, out)
        else:
            out = out.replace(term, spoken)
    # Normalize spaced ellipsis pauses nicely
    out = re.sub(r"\.{3,}", "... ", out)
    return re.sub(r"\s+", " ", out).strip()
