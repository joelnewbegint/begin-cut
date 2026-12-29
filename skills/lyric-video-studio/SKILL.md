---
name: lyric-video-studio
description: Internal BEGIN CUT module for cinematic Tamil & English lyric videos, reference video analysis, Tamil handwriting animation, beat synchronization, slowed+reverb audio FX, romantic overlays, colour grading, style mixing, and 10-engine integration.
---

# BEGIN CUT AI — Cinematic Lyric Video Studio

Integrated directly inside BEGIN CUT (`begin-cut lyric ...`).

## Modules
- `skills/reference-analyzer/` — Registers REF-01..04 (`references/reference_01..04.json`); real local-MP4 analyzer via PySceneDetect + OpenCV + Librosa (never downloads copyrighted YouTube videos or invents stats).
- `skills/lyric-animation/` — 30 configurable lyric typography presets.
- `skills/tamil-handwriting/` — HarfBuzz progressive ink reveal, golden glowing nib, underline & sheen (never splits Tamil vowel signs).
- `skills/visual-storytelling/` — 15 emotional lyric concepts (rain, love, memories, moonlight, separation, hope, etc.).
- `skills/beat-sync/` — Real Librosa BPM/beat/onset/chorus detection, honest line-level alignment, LRC export, FFmpeg mid/side stem fallback.
- `skills/audio-processing/` — 15 non-destructive FFmpeg lyric audio presets (slowed+reverb, romantic reverb, vintage radio, lo-fi, warm analogue, stereo widening, seamless loop) + timestamp recalculation.
- `skills/colour-grading/` — 16 lyric grading presets + clip colour matching.
- `skills/visual-effects/` — 18 selective overlays (flower petals, fireflies, stars, water reflection, mist, light streaks, etc.).
- `skills/style-mixer/` — Combines ONLY verified analyzed reference profiles.
- `engines/` — 10-repo integration layer (`remotion`, `manim`, `motion_canvas`, `librosa`, `whisperx`, `demucs`, `scenedetect`, `moviepy`, `opencv`, `ffmpeg`).
