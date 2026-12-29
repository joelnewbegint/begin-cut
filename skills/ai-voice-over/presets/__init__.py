"""30 configurable cinematic voice presets for BEGIN CUT AI Voice Over Studio.

Every preset explicitly marks `emotion_mode` ("simulated_prosody" on Edge TTS
vs "native_description" when routed to Indic Parler-TTS / ElevenLabs).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

VOICE_PRESETS: List[Dict[str, Any]] = [
    {"id": "deep-cinematic-trailer", "num": 1, "name": "Deep Cinematic Trailer", "language": "en", "voice_id": "en-US-ChristopherNeural", "gender": "male", "rate": "-12%", "pitch": "-8Hz", "volume": "+5%", "pause_ms": 550, "intensity": 0.95, "delivery": "epic", "eq": "cinematic_deep"},
    {"id": "crime-investigation-doc", "num": 2, "name": "Crime Investigation Documentary", "language": "en", "voice_id": "en-GB-RyanNeural", "gender": "male", "rate": "-8%", "pitch": "-4Hz", "volume": "+0%", "pause_ms": 500, "intensity": 0.80, "delivery": "serious", "eq": "broadcast_clear"},
    {"id": "dark-psychological-thriller", "num": 3, "name": "Dark Psychological Thriller", "language": "ta", "voice_id": "ta-IN-ValluvarNeural", "gender": "male", "rate": "-14%", "pitch": "-6Hz", "volume": "+0%", "pause_ms": 650, "intensity": 0.90, "delivery": "suspense", "eq": "noir_warm"},
    {"id": "historical-documentary", "num": 4, "name": "Historical Documentary", "language": "en", "voice_id": "en-GB-RyanNeural", "gender": "male", "rate": "-10%", "pitch": "-3Hz", "volume": "+0%", "pause_ms": 480, "intensity": 0.72, "delivery": "reverent", "eq": "warm_docu"},
    {"id": "horror-whisper", "num": 5, "name": "Horror Whisper", "language": "en", "voice_id": "en-US-ChristopherNeural", "gender": "male", "rate": "-20%", "pitch": "-10Hz", "volume": "-8%", "pause_ms": 800, "intensity": 0.95, "delivery": "eerie", "eq": "whisper_intimate"},
    {"id": "emotional-storytelling", "num": 6, "name": "Emotional Storytelling", "language": "ta", "voice_id": "ta-IN-PallaviNeural", "gender": "female", "rate": "-10%", "pitch": "-2Hz", "volume": "-2%", "pause_ms": 580, "intensity": 0.85, "delivery": "warm", "eq": "soft_intimate"},
    {"id": "romantic-narration", "num": 7, "name": "Romantic Narration", "language": "en", "voice_id": "en-US-AriaNeural", "gender": "female", "rate": "-12%", "pitch": "-2Hz", "volume": "-4%", "pause_ms": 520, "intensity": 0.70, "delivery": "gentle", "eq": "soft_intimate"},
    {"id": "motivational-speech", "num": 8, "name": "Motivational Speech", "language": "en", "voice_id": "en-US-ChristopherNeural", "gender": "male", "rate": "+6%", "pitch": "+2Hz", "volume": "+8%", "pause_ms": 380, "intensity": 0.95, "delivery": "inspiring", "eq": "punchy_vocal"},
    {"id": "professional-news-reporting", "num": 9, "name": "Professional News Reporting", "language": "en", "voice_id": "en-IN-NeerjaNeural", "gender": "female", "rate": "+4%", "pitch": "+0Hz", "volume": "+4%", "pause_ms": 280, "intensity": 0.65, "delivery": "crisp", "eq": "broadcast_clear"},
    {"id": "youtube-explainer", "num": 10, "name": "YouTube Explainer", "language": "en", "voice_id": "en-US-GuyNeural", "gender": "male", "rate": "+5%", "pitch": "+2Hz", "volume": "+2%", "pause_ms": 260, "intensity": 0.75, "delivery": "engaging", "eq": "broadcast_clear"},
    {"id": "documentary-collage-narration", "num": 11, "name": "Documentary Collage Narration", "language": "en", "voice_id": "en-IN-PrabhatNeural", "gender": "male", "rate": "-4%", "pitch": "-1Hz", "volume": "+0%", "pause_ms": 400, "intensity": 0.72, "delivery": "editorial", "eq": "warm_docu"},
    {"id": "educational-presentation", "num": 12, "name": "Educational Presentation", "language": "en", "voice_id": "en-US-AriaNeural", "gender": "female", "rate": "+0%", "pitch": "+0Hz", "volume": "+0%", "pause_ms": 320, "intensity": 0.60, "delivery": "clear", "eq": "broadcast_clear"},
    {"id": "luxury-advertisement", "num": 13, "name": "Luxury Advertisement", "language": "en", "voice_id": "en-GB-SoniaNeural", "gender": "female", "rate": "-12%", "pitch": "-3Hz", "volume": "+2%", "pause_ms": 480, "intensity": 0.80, "delivery": "sleek", "eq": "cinematic_deep"},
    {"id": "technology-advertisement", "num": 14, "name": "Technology Advertisement", "language": "hi", "voice_id": "hi-IN-MadhurNeural", "gender": "male", "rate": "+6%", "pitch": "+1Hz", "volume": "+5%", "pause_ms": 260, "intensity": 0.85, "delivery": "modern", "eq": "punchy_vocal"},
    {"id": "natural-tamil-storytelling", "num": 15, "name": "Natural Tamil Storytelling", "language": "ta", "voice_id": "ta-IN-ValluvarNeural", "gender": "male", "rate": "-4%", "pitch": "+0Hz", "volume": "+0%", "pause_ms": 420, "intensity": 0.75, "delivery": "natural", "eq": "warm_docu"},
    {"id": "village-storytelling", "num": 16, "name": "Village Storytelling", "language": "ta", "voice_id": "ta-LK-KumarNeural", "gender": "male", "rate": "-8%", "pitch": "-2Hz", "volume": "+0%", "pause_ms": 500, "intensity": 0.78, "delivery": "folk", "eq": "warm_docu"},
    {"id": "suspense-investigation", "num": 17, "name": "Suspense Investigation", "language": "ta", "voice_id": "ta-IN-ValluvarNeural", "gender": "male", "rate": "-12%", "pitch": "-5Hz", "volume": "+0%", "pause_ms": 600, "intensity": 0.88, "delivery": "suspense", "eq": "noir_warm"},
    {"id": "epic-historical-narration", "num": 18, "name": "Epic Historical Narration", "language": "ta", "voice_id": "ta-SG-AnbuNeural", "gender": "male", "rate": "-10%", "pitch": "-6Hz", "volume": "+6%", "pause_ms": 540, "intensity": 0.92, "delivery": "epic", "eq": "cinematic_deep"},
    {"id": "comedy-conversation", "num": 19, "name": "Comedy Conversation", "language": "en", "voice_id": "en-US-GuyNeural", "gender": "male", "rate": "+12%", "pitch": "+4Hz", "volume": "+4%", "pause_ms": 180, "intensity": 0.85, "delivery": "playful", "eq": "punchy_vocal"},
    {"id": "podcast-discussion", "num": 20, "name": "Podcast Discussion", "language": "en", "voice_id": "en-IN-PrabhatNeural", "gender": "male", "rate": "+2%", "pitch": "+0Hz", "volume": "+0%", "pause_ms": 280, "intensity": 0.65, "delivery": "conversational", "eq": "podcast_warm"},
    {"id": "childrens-storytelling", "num": 21, "name": "Children's Storytelling", "language": "en", "voice_id": "en-US-AriaNeural", "gender": "female", "rate": "-4%", "pitch": "+5Hz", "volume": "+2%", "pause_ms": 400, "intensity": 0.80, "delivery": "cheerful", "eq": "soft_intimate"},
    {"id": "spiritual-narration", "num": 22, "name": "Spiritual Narration", "language": "ta", "voice_id": "ta-IN-PallaviNeural", "gender": "female", "rate": "-16%", "pitch": "-2Hz", "volume": "-2%", "pause_ms": 720, "intensity": 0.70, "delivery": "calm", "eq": "warm_docu"},
    {"id": "corporate-presentation", "num": 23, "name": "Corporate Presentation", "language": "en", "voice_id": "en-IN-NeerjaNeural", "gender": "female", "rate": "+0%", "pitch": "+0Hz", "volume": "+2%", "pause_ms": 340, "intensity": 0.60, "delivery": "professional", "eq": "broadcast_clear"},
    {"id": "mysterious-narrator", "num": 24, "name": "Mysterious Narrator", "language": "ta", "voice_id": "ta-MY-SuryaNeural", "gender": "male", "rate": "-15%", "pitch": "-7Hz", "volume": "+0%", "pause_ms": 680, "intensity": 0.90, "delivery": "mysterious", "eq": "noir_warm"},
    {"id": "breaking-news", "num": 25, "name": "Breaking News", "language": "en", "voice_id": "en-US-ChristopherNeural", "gender": "male", "rate": "+14%", "pitch": "+2Hz", "volume": "+6%", "pause_ms": 180, "intensity": 0.90, "delivery": "urgent", "eq": "broadcast_clear"},
    {"id": "science-documentary", "num": 26, "name": "Science Documentary", "language": "en", "voice_id": "en-GB-SoniaNeural", "gender": "female", "rate": "-4%", "pitch": "+0Hz", "volume": "+0%", "pause_ms": 420, "intensity": 0.70, "delivery": "curious", "eq": "warm_docu"},
    {"id": "social-media-reel", "num": 27, "name": "Social Media Reel Narration", "language": "en", "voice_id": "en-US-GuyNeural", "gender": "male", "rate": "+14%", "pitch": "+3Hz", "volume": "+6%", "pause_ms": 160, "intensity": 0.92, "delivery": "energetic", "eq": "punchy_vocal"},
    {"id": "slow-poetic-narration", "num": 28, "name": "Slow Poetic Narration", "language": "ta", "voice_id": "ta-SG-VenbaNeural", "gender": "female", "rate": "-18%", "pitch": "-3Hz", "volume": "-2%", "pause_ms": 750, "intensity": 0.85, "delivery": "poetic", "eq": "soft_intimate"},
    {"id": "natural-conversational-dialogue", "num": 29, "name": "Natural Conversational Dialogue", "language": "en", "voice_id": "en-IN-NeerjaNeural", "gender": "female", "rate": "+2%", "pitch": "+1Hz", "volume": "+0%", "pause_ms": 240, "intensity": 0.65, "delivery": "natural", "eq": "podcast_warm"},
    {"id": "emotional-climax-narration", "num": 30, "name": "Emotional Climax Narration", "language": "ta", "voice_id": "ta-IN-ValluvarNeural", "gender": "male", "rate": "-10%", "pitch": "-4Hz", "volume": "+6%", "pause_ms": 620, "intensity": 0.98, "delivery": "climax", "eq": "cinematic_deep"},
]

for _p in VOICE_PRESETS:
    _p.setdefault("emotion_mode", "simulated_prosody")
    _p.setdefault("emotion_disclosure", "Edge TTS adjusts rate/pitch/volume/pauses/EQ (native emotion description available with optional Indic Parler-TTS or ElevenLabs).")


def list_presets(language: Optional[str] = None, delivery: Optional[str] = None) -> List[Dict[str, Any]]:
    out = VOICE_PRESETS
    if language:
        lq = language.lower().split("-")[0]
        out = [p for p in out if p["language"] == lq]
    if delivery:
        dq = delivery.lower()
        out = [p for p in out if dq in p["delivery"].lower() or dq in p["name"].lower()]
    return list(out)


def get_preset(preset_id: str) -> Dict[str, Any]:
    low = (preset_id or "").lower()
    for p in VOICE_PRESETS:
        if p["id"] == low or low in p["id"] or low in p["name"].lower():
            return dict(p)
    return dict(VOICE_PRESETS[0])
