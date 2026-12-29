---
name: ai-voice-over
description: Internal BEGIN CUT Voice Over Studio sub-module for multilingual AI narration, Tamil/Tanglish speech, 30 cinematic voice presets, multi-character dialogue, narration-first video sync, -14 LUFS audio mastering, authentic word-level subtitles, and dubbing.
---

# BEGIN CUT — AI Voice Over Studio (`skills/ai-voice-over/`)

Integrated directly into **BEGIN CUT** (never a separate standalone app).

## Engine Priority & ₹0 Default Budget
1. **Edge TTS** (`edge_tts_engine.py`) — Free online, 309 neural voices / 142 locales, authentic `WordBoundary` timestamps.
2. **Indic Parler-TTS** (`indic_parler_engine.py`) — Optional local Apache-2.0 GPU/CPU engine (18 Indian languages incl. Punjabi, Assamese, Odia, Sanskrit), lazy load + explicit `unload()` for 6GB VRAM.
3. **Indic-TTS** (`indic_tts_engine.py`) — Optional MIT local fallback adapter (`INDIC_TTS_MODELS_DIR`).
4. **ElevenLabs** (`elevenlabs_engine.py`) — Strictly opt-in paid REST provider (`ELEVENLABS_API_KEY` + `allow_paid=True`).

## Sub-Modules
- `engines/` — Unified `VoiceEngine` interface, router, cache, budget guard.
- `language_detection/` — Indian & international script + Tanglish detector.
- `pronunciation/` — Custom dictionary, Tanglish→spoken Tamil converter, currency/date/number verbalizer.
- `translation/` — Optional translation hook (`deep_translator`) + honest unavailability reporting.
- `presets/` — 30 configurable cinematic voice presets (transparently labeled simulated prosody vs native emotion).
- `voice_director/` — Automatic mood/tension/pace/pause screenplay director.
- `character_voices/` — Persistent multi-character voice registry (`assets/voices/profiles/characters.json`), speaker parser, separate tracks, per-line regeneration.
- `audio_processing/` — 48kHz PCM WAV mastering chain (`EQ`, `deesser`, `acompressor`, `loudnorm -14 LUFS`, `alimiter -1.0 dBTP`, sidechain BGM ducking).
- `subtitles/` — Authentic timestamp SRT/VTT/ASS/JSON exporter (reuses `modules/subtitles/engine.py`).
- `synchronization/` — Narration-first pipeline integrated with BEGIN CUT's renderer & QA checker.
- `dubbing/` — Multi-language dubbing preserving visual identity, BGM, and sequence.

## CLI Commands (via `begin-cut voice ...`)
```bash
begin-cut voice engines
begin-cut voice voices --language ta
begin-cut voice presets
begin-cut voice speak "கடந்த இரவின் மர்மம்" --preset dark-psychological-thriller
begin-cut voice tanglish "Vanakkam makkale intha oru marma kathai"
begin-cut voice direct --script story.txt
begin-cut voice dialogue --script conv.txt
begin-cut voice sync --script story.txt --style dark-psychological-thriller --out out.mp4
begin-cut voice dub --script story.txt --source ta --targets en hi te ml kn
```
