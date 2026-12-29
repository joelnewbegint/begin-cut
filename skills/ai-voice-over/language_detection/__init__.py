"""Universal multilingual script & language detection for AI Voice Over Studio."""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

SCRIPT_RANGES: List[Tuple[str, re.Pattern[str]]] = [
    ("ta", re.compile(r"[\u0B80-\u0BFF]")),
    ("te", re.compile(r"[\u0C00-\u0C7F]")),
    ("ml", re.compile(r"[\u0D00-\u0D7F]")),
    ("kn", re.compile(r"[\u0C80-\u0CFF]")),
    ("bn", re.compile(r"[\u0980-\u09FF]")),
    ("gu", re.compile(r"[\u0A80-\u0AFF]")),
    ("pa", re.compile(r"[\u0A00-\u0A7F]")),
    ("or", re.compile(r"[\u0B00-\u0B7F]")),
    ("hi", re.compile(r"[\u0900-\u097F]")),  # Devanagari covers hi/mr/sa/ne
    ("ur", re.compile(r"[\u0600-\u06FF]")),  # Arabic script covers ar/ur
    ("ja", re.compile(r"[\u3040-\u30FF]")),
    ("ko", re.compile(r"[\uAC00-\uD7AF]")),
    ("zh", re.compile(r"[\u4E00-\u9FFF]")),
    ("ru", re.compile(r"[\u0400-\u04FF]")),
]

TANGLISH_WORDS = {
    "vanakkam", "eppadi", "irukku", "irukkeenga", "iruka", "panni", "pannunga",
    "kodu", "kodunga", "sollu", "sollunga", "paaru", "paarunga", "intha", "indha",
    "andha", "oru", "kathai", "nalla", "romba", "enna", "naan", "nee", "avan", "aval",
    "ungal", "enga", "illa", "venum", "vendum", "aana", "aanal", "ippo", "appo",
    "iravu", "kaalai", "manam", "thambi", "anna", "akka", "amma", "appa", "nandri",
    "makkale", "vazhkai", "marma", "raja", "thala", "semma", "mokka", "konjam",
}

LANGUAGE_CATALOG: Dict[str, str] = {
    "ta": "Tamil", "te": "Telugu", "ml": "Malayalam", "kn": "Kannada", "hi": "Hindi",
    "bn": "Bengali", "mr": "Marathi", "gu": "Gujarati", "pa": "Punjabi", "ur": "Urdu",
    "sa": "Sanskrit", "as": "Assamese", "or": "Odia", "ne": "Nepali",
    "en": "English", "fr": "French", "es": "Spanish", "de": "German",
    "ja": "Japanese", "ko": "Korean", "zh": "Chinese", "ar": "Arabic",
    "ru": "Russian", "it": "Italian", "pt": "Portuguese", "tr": "Turkish", "id": "Indonesian",
}


def detect_script_and_language(text: str) -> Dict[str, object]:
    raw = (text or "").strip()
    if not raw:
        return {"language": "en", "name": "English", "is_mixed": False, "is_tanglish": False, "scripts": []}

    hits: List[Tuple[str, int]] = []
    for lang, pat in SCRIPT_RANGES:
        cnt = len(pat.findall(raw))
        if cnt > 0:
            hits.append((lang, cnt))
    latin_cnt = len(re.findall(r"[A-Za-z]", raw))

    if hits:
        hits.sort(key=lambda x: x[1], reverse=True)
        top_lang, top_cnt = hits[0]
        # Disambiguate Urdu vs Arabic heuristics lightly
        if top_lang == "ur" and any(ch in raw for ch in ("ے", "ھ", "ڑ", "ڈ", "ٹ", "ں")):
            top_lang = "ur"
        elif top_lang == "ur":
            top_lang = "ar"
        is_mixed = latin_cnt >= 3 and top_cnt >= 2
        return {
            "language": top_lang,
            "name": LANGUAGE_CATALOG.get(top_lang, top_lang),
            "is_mixed": is_mixed,
            "is_tanglish": False,
            "scripts": [h[0] for h in hits] + (["latin"] if latin_cnt else []),
        }

    tokens = set(re.findall(r"[a-zA-Z]+", raw.lower()))
    if len(tokens & TANGLISH_WORDS) >= 2:
        return {"language": "tanglish", "name": "Tanglish (Tamil in Latin)", "is_mixed": True, "is_tanglish": True, "scripts": ["latin"]}

    return {"language": "en", "name": "English", "is_mixed": False, "is_tanglish": False, "scripts": ["latin"]}
