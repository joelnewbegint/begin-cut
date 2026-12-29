# Architecture — BEGIN CUT v1.0.0

```text
User Prompt / Script / Voiceover / Footage
   │
   ├──► core/intent_detector.py      (language, genre, style, aspect, duration, features)
   ├──► core/hardware_detector.py    (CPU, RAM, disk, NVIDIA GPU, FFmpeg encoders, ECO/BALANCED/CINEMATIC)
   ├──► core/dependency_manager.py   (binaries, Python libs, HarfBuzz/raqm, Indic fonts, optional MCP)
   ├──► core/workflow_router.py      (progressive module loading & fallback selection)
   │
   ├──► modules/scriptwriter/        (beats, shot list, character reference guide)
   ├──► core/timeline_engine.py      (non-destructive editable timeline.json)
   ├──► modules/typography/          (HarfBuzz/raqm Tamil/Indic shaping, grapheme-safe animation)
   ├──► modules/subtitles/           (SRT / ASS / VTT / karaoke + optional edge-tts)
   ├──► modules/sound_design/        (48kHz stereo procedural SFX & BGM + voice ducking)
   ├──► modules/audio_editor/        (FFmpeg denoise, EQ, loudnorm, silence removal, beat detection)
   ├──► modules/scene_director/      (40-style procedural renderer + 19 camera movements)
   ├──► modules/transitions/         (25 reduced-motion-safe transitions)
   ├──► modules/color_grading/       (10 presets + 20 visual effects)
   ├──► modules/video_editor/        (trim, merge, scdet, speed, reverse, vidstab, chromakey, aspect)
   │
   ├──► core/render_manager.py       (FFmpeg rawvideo pipe, sequential cache, resume, proxy)
   ├──► core/quality_checker.py      (FFprobe + sampled frame black/frozen/aspect/audio/subtitle QA)
   │
   └──► Delivery: MP4 + WebP thumbnail + SRT/ASS/VTT + timeline.json + storyboard.json + qa_report.json
```

## Progressive Skill Disclosure
Only `begin-cut/SKILL.md` is exposed as a public Agent Skill. Specialized modules, styles, and upstream adapters are loaded on demand by `core/workflow_router.py`.

## Single Engine Across Three Interfaces
1. **Master Skill**: `begin-cut/SKILL.md` (`/begin-cut` or natural language)
2. **CLI**: `begin_cut.py` / `begin-cut`
3. **Local Web Studio**: `studio/backend/server.py` (FastAPI + SQLite + WebSocket) + `studio/frontend/public/index.html`
