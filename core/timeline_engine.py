"""Non-destructive JSON timeline engine for BEGIN CUT.

Stores scenes, clips, audio tracks, subtitles, transitions, effects, camera
keyframes, and color grading independently from original source media.
"""

from __future__ import annotations

import copy
import json
import os
import time
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class CameraKeyframe:
    time: float
    movement: str = "dolly_in"
    zoom: float = 1.0
    pan_x: float = 0.0
    pan_y: float = 0.0
    tilt: float = 0.0
    rotation: float = 0.0
    easing: str = "ease_in_out"


@dataclass
class SubtitleCue:
    index: int
    start: float
    end: float
    text: str
    lang: str = "en"
    translation: str = ""
    words: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class TimelineClip:
    id: str
    scene_id: str
    label: str
    duration: float
    start: float = 0.0
    source_path: Optional[str] = None
    in_point: float = 0.0
    out_point: Optional[float] = None
    speed: float = 1.0
    reverse: bool = False
    opacity: float = 1.0
    layer: str = "video"  # video | overlay | text | background
    transition_in: Dict[str, Any] = field(default_factory=lambda: {"type": "fade", "duration": 0.4})
    transition_out: Dict[str, Any] = field(default_factory=lambda: {"type": "fade", "duration": 0.4})
    camera: List[Dict[str, Any]] = field(default_factory=list)
    effects: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AudioTrack:
    id: str
    kind: str  # voice | music | sfx | ambience
    label: str
    source_path: Optional[str] = None
    start: float = 0.0
    duration: float = 0.0
    volume: float = 1.0
    fade_in: float = 0.2
    fade_out: float = 0.3
    ducking: bool = False
    pan: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class Timeline:
    """Editable, non-destructive multi-track timeline backed by timeline.json."""

    SCHEMA_VERSION = "1.0.0"

    def __init__(
        self,
        title: str = "Untitled Begin Cut Project",
        width: int = 1920,
        height: int = 1080,
        fps: int = 30,
        aspect: str = "16:9",
        style_id: str = "paper-collage",
        color_preset: str = "cinematic_warm",
        language: str = "en",
    ) -> None:
        self.id = f"tl-{uuid.uuid4().hex[:8]}"
        self.title = title
        self.width = width
        self.height = height
        self.fps = fps
        self.aspect = aspect
        self.style_id = style_id
        self.color_preset = color_preset
        self.language = language
        self.clips: List[Dict[str, Any]] = []
        self.audio_tracks: List[Dict[str, Any]] = []
        self.subtitles: List[Dict[str, Any]] = []
        self.markers: List[Dict[str, Any]] = []
        self.effects: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {
            "non_destructive": True,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "schema_version": self.SCHEMA_VERSION,
        }

    @property
    def total_duration(self) -> float:
        max_end = 0.0
        for c in self.clips:
            max_end = max(max_end, float(c.get("start", 0.0)) + float(c.get("duration", 0.0)))
        for a in self.audio_tracks:
            max_end = max(max_end, float(a.get("start", 0.0)) + float(a.get("duration", 0.0)))
        return round(max_end, 3)

    def _touch(self) -> None:
        self.metadata["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    def add_clip(self, clip: TimelineClip) -> Dict[str, Any]:
        if clip.start == 0.0 and self.clips and clip.layer == "video":
            video_ends = [
                float(c["start"]) + float(c["duration"])
                for c in self.clips
                if c.get("layer", "video") == "video"
            ]
            clip.start = round(max(video_ends), 3) if video_ends else 0.0
        item = asdict(clip)
        self.clips.append(item)
        self._touch()
        return item

    def add_audio(self, track: AudioTrack) -> Dict[str, Any]:
        item = asdict(track)
        self.audio_tracks.append(item)
        self._touch()
        return item

    def add_subtitle(self, cue: SubtitleCue) -> Dict[str, Any]:
        item = asdict(cue)
        self.subtitles.append(item)
        self._touch()
        return item

    def recalculate_timing(self) -> float:
        cursor = 0.0
        for c in self.clips:
            if c.get("layer", "video") != "video":
                continue
            speed = max(0.1, float(c.get("speed", 1.0)))
            in_pt = float(c.get("in_point", 0.0))
            out_pt = c.get("out_point")
            if out_pt is not None and float(out_pt) > in_pt:
                c["duration"] = round((float(out_pt) - in_pt) / speed, 3)
            c["start"] = round(cursor, 3)
            cursor += float(c["duration"])
        self._touch()
        return round(cursor, 3)

    def trim_clip(self, clip_id: str, in_point: float, out_point: float) -> bool:
        for c in self.clips:
            if c["id"] == clip_id:
                c["in_point"] = max(0.0, float(in_point))
                c["out_point"] = max(c["in_point"] + 0.05, float(out_point))
                self.recalculate_timing()
                return True
        return False

    def split_clip(self, clip_id: str, at_seconds: float) -> Optional[tuple[str, str]]:
        for idx, c in enumerate(self.clips):
            if c["id"] == clip_id:
                start = float(c["start"])
                dur = float(c["duration"])
                rel = float(at_seconds) - start
                if rel <= 0.1 or rel >= dur - 0.1:
                    return None
                left = copy.deepcopy(c)
                right = copy.deepcopy(c)
                left["id"] = f"{clip_id}-a"
                right["id"] = f"{clip_id}-b"
                left["duration"] = round(rel, 3)
                right["duration"] = round(dur - rel, 3)
                right["start"] = round(start + rel, 3)
                right["in_point"] = round(float(c.get("in_point", 0.0)) + rel * float(c.get("speed", 1.0)), 3)
                if c.get("out_point") is not None:
                    left["out_point"] = right["in_point"]
                self.clips[idx : idx + 1] = [left, right]
                self.recalculate_timing()
                return left["id"], right["id"]
        return None

    def set_j_cut(self, clip_index: int, audio_lead_seconds: float = 0.4) -> None:
        if 0 <= clip_index < len(self.clips):
            self.clips[clip_index].setdefault("metadata", {})["j_cut_lead_s"] = round(audio_lead_seconds, 3)
            self._touch()

    def set_l_cut(self, clip_index: int, audio_trail_seconds: float = 0.4) -> None:
        if 0 <= clip_index < len(self.clips):
            self.clips[clip_index].setdefault("metadata", {})["l_cut_trail_s"] = round(audio_trail_seconds, 3)
            self._touch()

    def replace_source_refs(self, mapping: Dict[str, str]) -> int:
        changed = 0
        for c in self.clips:
            if c.get("source_path") in mapping:
                c["source_path"] = mapping[c["source_path"]]
                changed += 1
        for a in self.audio_tracks:
            if a.get("source_path") in mapping:
                a["source_path"] = mapping[a["source_path"]]
                changed += 1
        if changed:
            self._touch()
        return changed

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "schema_version": self.SCHEMA_VERSION,
            "title": self.title,
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "aspect": self.aspect,
            "style_id": self.style_id,
            "color_preset": self.color_preset,
            "language": self.language,
            "duration": self.total_duration,
            "clips": self.clips,
            "audio_tracks": self.audio_tracks,
            "subtitles": self.subtitles,
            "markers": self.markers,
            "effects": self.effects,
            "metadata": self.metadata,
        }

    def save(self, path: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=2, ensure_ascii=False)
        return os.path.abspath(path)

    @classmethod
    def load(cls, path: str) -> "Timeline":
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        tl = cls(
            title=data.get("title", "Untitled"),
            width=int(data.get("width", 1920)),
            height=int(data.get("height", 1080)),
            fps=int(data.get("fps", 30)),
            aspect=data.get("aspect", "16:9"),
            style_id=data.get("style_id", "paper-collage"),
            color_preset=data.get("color_preset", "cinematic_warm"),
            language=data.get("language", "en"),
        )
        tl.id = data.get("id", tl.id)
        tl.clips = data.get("clips", [])
        tl.audio_tracks = data.get("audio_tracks", [])
        tl.subtitles = data.get("subtitles", [])
        tl.markers = data.get("markers", [])
        tl.effects = data.get("effects", [])
        tl.metadata = data.get("metadata", tl.metadata)
        return tl
