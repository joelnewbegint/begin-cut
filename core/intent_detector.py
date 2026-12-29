"""Natural-language intent, language, genre, style, and media detector for BEGIN CUT."""

from __future__ import annotations

import os
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
TELUGU_RE = re.compile(r"[\u0C00-\u0C7F]")
MALAYALAM_RE = re.compile(r"[\u0D00-\u0D7F]")
KANNADA_RE = re.compile(r"[\u0C80-\u0CFF]")

TANGLISH_MARKERS = {
    "panni", "pannunga", "kodu", "intha", "andha", "oru", "kathai", "nalla",
    "irukku", "varum", "pesu", "video", "epdi", "eppadi", "romba", "enna",
    "naan", "nee", "avan", "aval", "ungal", "enga", "indha", "tamizh", "tamil",
    "katha", "marma", "raja", "thambi", "anna", "machan", "super", "mass",
    "illa", "sollu", "sollunga", "vendum", "venum", "paaru", "paarunga",
}


@dataclass
class DetectedIntent:
    raw_prompt: str
    intent: str  # create_video | edit_video | add_subtitles | remix | showcase | gallery
    language: str  # ta | en | tanglish | hi | te | ml | kn
    genre: str
    audience: str
    duration_seconds: float
    style_id: str
    tone: str
    platform: str
    aspect: str
    resolution: str
    input_media: List[str] = field(default_factory=list)
    requested_features: List[str] = field(default_factory=list)
    overrides: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def detect_language(text: str) -> str:
    if not text:
        return "en"
    if TAMIL_RE.search(text):
        return "ta"
    if DEVANAGARI_RE.search(text):
        return "hi"
    if TELUGU_RE.search(text):
        return "te"
    if MALAYALAM_RE.search(text):
        return "ml"
    if KANNADA_RE.search(text):
        return "kn"
    tokens = set(re.findall(r"[a-zA-Z]+", text.lower()))
    tamil_hits = tokens & (TANGLISH_MARKERS - {"video", "super", "mass", "tamil"})
    if len(tamil_hits) >= 2:
        return "tanglish"
    if "tamil" in tokens or "tamizh" in tokens:
        return "ta"
    return "en"


def _extract_duration(text: str, default: float = 15.0) -> float:
    low = text.lower()
    m_min = re.search(r"(\d+(?:\.\d+)?)[\s-]*(?:min|mins|minute|minutes|நிமிட)", low)
    if m_min:
        return min(600.0, max(5.0, float(m_min.group(1)) * 60.0))
    m_sec = re.search(r"(\d+(?:\.\d+)?)[\s-]*(?:s|sec|secs|second|seconds|வினாடி)\b", low)
    if m_sec:
        return min(600.0, max(3.0, float(m_sec.group(1))))
    if any(k in low for k in ("reel", "short", "tiktok", "status")):
        return 15.0
    return default


def _classify_media_paths(paths: List[str]) -> Dict[str, List[str]]:
    buckets: Dict[str, List[str]] = {"video": [], "audio": [], "image": [], "subtitle": [], "script": [], "other": []}
    for p in paths:
        ext = os.path.splitext(p)[1].lower()
        if ext in (".mp4", ".mov", ".mkv", ".webm", ".avi"):
            buckets["video"].append(p)
        elif ext in (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac"):
            buckets["audio"].append(p)
        elif ext in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".svg"):
            buckets["image"].append(p)
        elif ext in (".srt", ".ass", ".vtt"):
            buckets["subtitle"].append(p)
        elif ext in (".txt", ".md", ".fountain"):
            buckets["script"].append(p)
        else:
            buckets["other"].append(p)
    return buckets


def detect_intent(
    prompt: str,
    input_media: Optional[List[str]] = None,
    overrides: Optional[Dict[str, Any]] = None,
) -> DetectedIntent:
    text = (prompt or "").strip()
    low = text.lower()
    media = list(input_media or [])
    buckets = _classify_media_paths(media)
    ov = dict(overrides or {})

    # 1. Intent
    if any(k in low for k in ("voice sample", "voice preset", "voice-over", "voiceover", "dub", "five indian languages", "tanglish script", "spoken tamil", "change the narrator", "regenerate only scene", "natural pauses")):
        intent = "voice_studio"
    elif any(k in low for k in ("remix", "template", "example-")) and "create" not in low:
        intent = "remix"
    elif buckets["video"] or any(k in low for k in ("edit my", "existing video", "trim", "cut my", "stabilize", "remove silence", "merge video", "color grade")):
        intent = "edit_video"
    elif any(k in low for k in ("add subtitles", "caption", "subtitle only", "srt")):
        intent = "add_subtitles"
    else:
        intent = "create_video"

    # 2. Language
    lang = ov.get("language") or detect_language(text)

    # 3. Genre & Style & Tone
    style_id = "paper-collage"
    genre = "explainer"
    tone = "engaging"
    audience = "general"

    if any(k in low for k in ("thriller", "suspense", "psychological", "மர்ம", "திகில்")):
        genre, tone, style_id = "thriller", "suspenseful", "dark-psychological-thriller"
    elif any(k in low for k in ("crime", "investigation", "murder", "mystery", "detective", "கொலை", "குற்ற", "ரகசிய")):
        genre, tone, style_id = "crime_investigation", "investigative", "crime-investigation"
    elif any(k in low for k in ("horror", "ghost", "haunted", "பேய்", "பயம்")):
        genre, tone, style_id = "horror", "eerie", "horror-storytelling"
    elif any(k in low for k in ("isometric", "3d", "blender", "threejs", "three.js", "low-poly")):
        genre, tone, style_id = "3d_animation", "cinematic", "low-poly-3d" if "low-poly" in low else "3d-isometric-animation"
    elif any(k in low for k in ("stickman", "stick figure", "comedy", "funny", "காமெடி", "நகைச்சுவை")):
        genre, tone, style_id = "comedy", "playful", "stickman-animation"
    elif any(k in low for k in ("kids", "child", "children", "bedtime", "cartoon", "குழந்தை")):
        genre, tone, audience, style_id = "children_story", "warm", "children", "hand-drawn-animation"
    elif any(k in low for k in ("watercolor", "painting", "dream", "emotional", "கவிதை")):
        genre, tone, style_id = "poetic_story", "reflective", "traditional-watercolor"
    elif any(k in low for k in ("newspaper", "headline", "journalism", "vox", "press")):
        genre, tone, style_id = "documentary", "editorial", "torn-newspaper"
    elif any(k in low for k in ("map", "geography", "route", "war", "border", "வரைபட")):
        genre, tone, style_id = "documentary", "authoritative", "cinematic-map-animation"
    elif any(k in low for k in ("history", "historical", "ancient", "chola", "வரலாறு", "சோழ")):
        genre, tone, style_id = "historical_documentary", "reverent", "historical-storytelling"
    elif any(k in low for k in ("shadow puppet", "thol pavai", "பொம்மலாட்டம்")):
        genre, tone, style_id = "folk_story", "dramatic", "shadow-puppetry"
    elif any(k in low for k in ("folk", "traditional tamil", "kolam", "கோலம்", "தமிழ் கலை")):
        genre, tone, style_id = "cultural", "heritage", "traditional-tamil-artwork"
    elif any(k in low for k in ("cyberpunk", "sci-fi", "futuristic", "neon")):
        genre, tone, style_id = "scifi", "electric", "neon-typography" if "typo" in low else "cyberpunk"
    elif any(k in low for k in ("typography", "kinetic", "lyric", "golden text", "எழுத்து")):
        genre, tone, style_id = "typography", "bold", "golden-kinetic-typography"
    elif any(k in low for k in ("product", "commercial", "ad ", "advert", "brand", "car ", "automobile", "fashion")):
        genre, tone, style_id = "commercial", "sleek", "product-commercial"
    elif any(k in low for k in ("whiteboard", "tutorial", "lesson", "explain", "science", "data", "chart", "infographic")):
        genre, tone, style_id = "educational", "clear", "animated-infographics" if any(k in low for k in ("data", "chart", "stat", "infographic")) else "minimal-vector-animation"
    elif any(k in low for k in ("documentary", "docu", "ஆவண")):
        genre, tone, style_id = "documentary", "cinematic", "vintage-documentary"
    elif any(k in low for k in ("collage", "paper", "cutout")):
        genre, tone, style_id = "explainer", "tactile", "paper-collage"
    elif any(k in low for k in ("parallax", "2.5d")):
        genre, tone, style_id = "storytelling", "immersive", "2-5d-parallax"
    elif any(k in low for k in ("manga", "anime")):
        genre, tone, style_id = "animation", "energetic", "manga-inspired-animation"
    elif any(k in low for k in ("comic", "superhero")):
        genre, tone, style_id = "animation", "dynamic", "comic-book-animation"
    elif any(k in low for k in ("title sequence", "logo reveal", "intro")):
        genre, tone, style_id = "branding", "epic", "cinematic-title-sequence"
    elif lang in ("ta", "tanglish"):
        genre, tone, style_id = "tamil_storytelling", "cinematic", "paper-collage"

    # Explicit style mention overrides heuristic
    if "paper collage" in low and style_id in ("dark-psychological-thriller", "crime-investigation", "vintage-documentary"):
        style_id = "paper-collage"
    if ov.get("style_id"):
        style_id = str(ov["style_id"])

    # 4. Platform & Aspect & Resolution
    platform = "youtube"
    aspect = "16:9"
    resolution = "1080p"
    if any(k in low for k in ("instagram reel", "reel", "reels", "shorts", "youtube short", "tiktok", "vertical", "9:16")):
        platform = "instagram_reel" if "reel" in low or "instagram" in low else "youtube_shorts"
        aspect = "9:16"
    elif "1:1" in low or "square" in low:
        platform, aspect = "social_square", "1:1"
    elif "4:5" in low or "instagram post" in low:
        platform, aspect = "instagram_post", "4:5"

    if "720p" in low:
        resolution = "720p"
    elif "4k" in low or "2160p" in low:
        resolution = "4k"
    if ov.get("aspect"):
        aspect = str(ov["aspect"])
    if ov.get("resolution"):
        resolution = str(ov["resolution"])

    # 5. Requested features
    features: List[str] = []
    if any(k in low for k in ("subtitle", "caption", "srt", "karaoke", "துணை எழுத்து")):
        features.append("subtitles")
    if lang in ("ta", "tanglish"):
        features.append("tamil_typography")
    if any(k in low for k in ("sfx", "sound effect", "foley", "music", "audio", "ஒலி")):
        features.append("sound_design")
    if any(k in low for k in ("camera", "dolly", "orbit", "zoom", "parallax", "pan")):
        features.append("cinematic_camera")
    if any(k in low for k in ("color", "grade", "lighting", "grain", "lut")):
        features.append("color_grading")
    if any(k in low for k in ("transition", "torn", "tear", "dissolve", "wipe")):
        features.append("transitions")
    if buckets["audio"]:
        features.append("voice_sync")
    if buckets["video"]:
        features.append("footage_edit")

    duration = float(ov.get("duration") or _extract_duration(text, default=15.0))

    return DetectedIntent(
        raw_prompt=text,
        intent=str(ov.get("intent") or intent),
        language=lang,
        genre=str(ov.get("genre") or genre),
        audience=str(ov.get("audience") or audience),
        duration_seconds=duration,
        style_id=style_id,
        tone=str(ov.get("tone") or tone),
        platform=str(ov.get("platform") or platform),
        aspect=aspect,
        resolution=resolution,
        input_media=media,
        requested_features=sorted(set(features)),
        overrides=ov,
    )
