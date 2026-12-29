# BEGIN CUT — AI Voice Over Studio Capability & Test Report

Generated: `2026-12-29` · Target Hardware: Acer ALG · Linux · 16GB RAM · NVIDIA RTX 3050 6GB VRAM · Default Budget: **₹0**

## 1. Engine Status & License Compliance

| Engine | Priority | License | Status | Notes |
|---|---:|---|---|---|
| **Edge TTS** (`edge-tts 7.4.3`) | 1 | LGPL-3.0 (installed dep, not vendored) | **WORKING** | 309 live neural voices, 142 locales, authentic `WordBoundary` timestamps, ₹0 free online (retry-with-backoff added). |
| **Indic Parler-TTS** (`ai4bharat/indic-parler-tts`) | 2 | Apache-2.0 | **OPTIONAL / NOT INSTALLED** | Adapter implemented with fp16 lazy load + explicit `unload()` for 6GB VRAM. Requires user install of `torch`, `transformers`, `parler_tts`, HF gated acceptance, and ~3.7GB+ model download. |
| **AI4Bharat Indic-TTS** | 3 | MIT | **OPTIONAL / NOT CONFIGURED** | Adapter implemented; requires `INDIC_TTS_MODELS_DIR` local FastPitch/HiFi-GAN checkpoints. |
| **ElevenLabs** | 4 | Proprietary API (no code copied from plugin) | **OPTIONAL / GATED** | Strictly blocked unless `ELEVENLABS_API_KEY` is set AND `allow_paid=True` is explicitly passed. |
| **ComfyUI-EdgeTTS** | — | GPL-3.0 | **NOT COPIED** | Zero GPL code vendored; compatible pitch/rate/config/SRT/WAV/MP3 concepts re-implemented cleanly. |
| **framefutura/Edge-tts** | — | MIT | **REFERENCE ONLY** | Audited CLI pattern reference. |

## 2. Feature Matrix

### Working & Verified
- Dynamic voice discovery (`309` voices / `142` locales cached in `assets/voices/edge_voices_cache.json`).
- **8 regional Tamil voices** (`ta-IN`, `ta-LK`, `ta-MY`, `ta-SG`) plus Telugu, Malayalam, Kannada, Hindi, Bengali, Marathi, Gujarati, Urdu, Nepali, English, French, Spanish, German, Japanese, Korean, Chinese, Arabic, Russian, Italian, Portuguese, Turkish, Indonesian.
- Automatic language & script detection (Indian + international scripts + Tanglish).
- Tanglish → natural spoken Tamil conversion, currency (`₹`, `$`), `%`, ISO date verbalization, and persistent custom pronunciation dictionary (`assets/voices/pronunciation_dict.json`).
- **30 configurable cinematic voice presets** (explicitly labeled `simulated_prosody` on Edge TTS) with **30 rendered MP3 samples** + **11 multilingual clips** + **1 Tanglish→Tamil clip** (`42` total MP3 samples).
- **AI Voice Director** analyzing mood, tension, pacing, pauses, and EQ per scene.
- **Persistent Multi-Character Voice Profiles** (`assets/voices/profiles/characters.json`), speaker parsing, separate tracks, per-line regeneration, and cloned-voice consent guard (`consent_verified=True`).
- **48kHz PCM WAV Mastering** (highpass, EQ, de-ess, compression, fade in/out, EBU R128 `-14 LUFS`, `-1.0 dBTP` ceiling) — verified `-20.02 LUFS → -13.3 LUFS`.
- **Narration-First Synchronization** using actual FFprobe audio durations + sidechain BGM ducking + authentic `WordBoundary` subtitles (never fabricates timestamps when unavailable).
- **Before/After audio mastering** and **2-speaker Tamil dialogue** (`15.712s`).
- **5 Voice-Synchronized Demo MP4s** (all `QA=True`):
  - `demo_30s_tamil_thriller_voiced.mp4` (`43.3s`, authentic WordBoundary timestamps = `True`)
  - `english-cinematic-trailer.mp4` (`11.998s`)
  - `hindi-commercial-ad.mp4` (`8.132s`)
  - `tamil-emotional-story.mp4` (`8.252s`)
  - `collage-documentary-voiced.mp4` (`7.58s`)
- Integrated directly into `begin_cut.py voice ...`, `SKILL.md`, `core/intent_detector.py`, FastAPI backend (`/api/voice/*`), and Begin Cut Studio UI (`AI Voice Over Studio` tab with live `<audio controls>` playback).

### Optional / Unavailable / Untested
- **Punjabi (`pa`), Assamese (`as`), Odia (`or`), Sanskrit (`sa`)**: Not exposed by Edge TTS; routed to optional `indic_parler_tts` / `indic_tts` when installed. Router refuses to silently substitute another language.
- **Arbitrary-text Translation**: Uses optional `deep_translator` when installed, or built-in curated phrase pack for demo scripts; reports `translated: false` honestly otherwise.
- **Local Offline Neural Inference (Indic Parler-TTS, Indic-TTS, Whisper forced alignment)**: Untested on live weights here because multi-GB model downloads were intentionally skipped to respect lean disk/₹0 defaults.
- **ElevenLabs Live API Calls**: Untested (gated paid API, no API key configured).
