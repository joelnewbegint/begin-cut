# Third-Party Notices — BEGIN CUT v1.0.0

BEGIN CUT's original orchestration engine, Python procedural rendering engine,
video/audio editing pipelines, camera system, color grading, subtitle/Tamil
HarfBuzz layout, QA checker, CLI, installers, Studio UI, and example library are
original works licensed under the **MIT License** (`LICENSE`), Copyright (c) 2026
Joel New Begin T.

The following upstream repositories were audited on 2026-12-29:

## 1. doorlessai/explainer-video (MIT License — Compatible)
- URL: https://github.com/doorlessai/explainer-video.git
- Commit: `be559f988bb6f46134d199ba865d2df65f42a708`
- Copyright: Copyright (c) 2026 Crazy Mei (@CrazyKaomei / github.com/kaomei)
- License file: `licenses/doorless-explainer-video-MIT.txt`
- Usage: Optional adapter (`adapters/doorless/`) reads MIT-licensed style
  metadata and bridges deterministic HTML/Three.js/Canvas runtime rendering when
  installed or present locally.

## 2. stickman-updates-tamil/collage-explainer-video (MIT License — Compatible)
- URL: https://github.com/stickman-updates-tamil/collage-explainer-video.git
- Commit: `315c8a55f62f291349131974237928e89fb7fd4c`
- Copyright: Copyright (c) 2026 Stickman Updates Tamil
- License file: `licenses/tamil-collage-MIT.txt`
- Bundled OFL / Apache fonts: `fonts/` with full license texts in
  `fonts/licenses/` (`Anek Tamil`, `Noto Serif Tamil`, `Kavivanar`,
  `Abril Fatface`, `Bebas Neue`, `Special Elite`, `Permanent Marker`).
- Geographic map references: Natural Earth (public domain).
- Usage: Adapter (`adapters/tamil_collage/`) and bundled OFL fonts for Tamil &
  English editorial paper-collage storytelling.

## 3. sadekxD/vox-style-collage-video-skill (No License File — NOT Redistributed)
- URL: https://github.com/sadekxD/vox-style-collage-video-skill.git
- Commit: `70e9571df4ffbd84f02db0508b94a4f2f2e506bc`
- License status: **No LICENSE file present in repository.**
- Compliance: **No source code, prompt text, or media assets were copied or
  redistributed.** BEGIN CUT provides an independent original local editorial
  collage renderer (`modules/collage_animation/`, `adapters/vox_collage/`) using
  FFmpeg, Python (NumPy/Pillow), Canvas, and SVG. Unsora MCP is supported solely
  as an optional external provider stub.

## 4. omnieditxstudio-IT/antigravity-animation-skill (Restricted Use — NOT Redistributed)
- URL: https://github.com/omnieditxstudio-IT/antigravity-animation-skill.git
- Commit: `0d2d9efe794cd9c2694448f665a1349e6813c1ed`
- License status: **ANTIGRAVITY MOTION STUDIO – RESTRICTED USE LICENSE
  (All Rights Reserved; forbids redistribution, modification, and derivatives).**
- Compliance: **Zero source code, assets, skills, or templates were copied,
  adapted, or redistributed.** BEGIN CUT implements independent, original
  stickman animation, 2-bone IK rigging, 2.5D parallax, documentary map
  animation, camera moves, and QA validation. The `adapters/omni_animate/`
  module is a read-only environment hook that detects an optional user-installed
  copy without bundling it.

## 5. Supersynergy/awesome-ai-video-editing (CC0 1.0 Universal — Reference Only)
- URL: https://github.com/Supersynergy/awesome-ai-video-editing.git
- Commit: `a916cf4c29f06d18074f88984103322bf7921b61`
- License file: `licenses/awesome-ai-video-editing-CC0.txt`
- Usage: Discovery catalog reference documented in `docs/DISCOVERY_CATALOG.md`.
  Listed external tools are NOT automatically installed.

## System & Open-Source Dependencies
- **FFmpeg / FFprobe** (LGPL / GPL depending on build; invoked as external CLI binary, not linked into BEGIN CUT).
- **Python packages**: Pillow (HPND), NumPy (BSD-3), SciPy (BSD-3), OpenCV (Apache-2.0), FastAPI (MIT), Uvicorn (BSD-3), Pydantic (MIT), WebSockets (BSD-3), pytest (MIT), edge-tts (LGPL-3.0 optional).
- **Node packages (optional)**: Three.js (MIT), Playwright Core (Apache-2.0), React/Vite/Tailwind (MIT).

## AI Voice Over Studio Audited Sources (2026-12-29)
1. **rany2/edge-tts** (`e16d3e712235f4a295cfed139b92ae4d1edd877f`) — **LGPL-3.0** (`srt.py` MIT). Invoked as installed Python package (`edge-tts 7.4.3`), not vendored. Primary free online engine (309 voices, 142 locales, authentic `WordBoundary` timestamps).
2. **framefutura/Edge-tts** (`34218aa9ca122c59f520c78193c963db535fb157`) — **MIT** (`Copyright (c) 2026 aahl`). Reference pattern for Edge TTS CLI flags; no code copied.
3. **AI4Bharat/Indic-TTS** (`ad2461c22c373f89a140c5d9fb617b101219bdad`) — **MIT** (`Copyright (c) 2023 AI4Bhārat`). Optional local fallback adapter (`indic_tts_engine.py`); checkpoints not auto-downloaded.
4. **ai4bharat/indic-parler-tts** (HuggingFace, `gated: auto`) — **Apache-2.0**. Optional local 18-language GPU/CPU engine adapter (`indic_parler_engine.py`) with lazy loading and explicit `unload()`. Weights not auto-downloaded.
5. **1038lab/ComfyUI-EdgeTTS** (`f29ff3a2d19405743dc6da65b84fbb6b6eba17c8`) — **GPL-3.0**. **Zero source code copied** to preserve MIT compatibility; compatible concepts re-implemented cleanly.
6. **elevenlabs/plugin** (`f94b624e8dcfab89a500651fe1963b9122098882`) — **No root LICENSE file**. **Zero source code copied**; strictly opt-in paid REST adapter (`ELEVENLABS_API_KEY` + `allow_paid=True`).

## Cinematic Lyric Video Studio — 10 Integrated Repositories (2026-12-29)
- **Active Installed:** `librosa` (`1.0.1`, ISC), `PySceneDetect` (`0.7.4`, BSD-3-Clause), `MoviePy` (`2.1.2`, MIT), `OpenCV` (`5.1.0`, Apache-2.0), `FFmpeg` (`7.0.2`, external CLI binary).
- **Script/Template Generators (Zero Heavy Bloat):** `Remotion` (custom Remotion license — see upstream terms before commercial team use >3), `ManimCommunity/manim` (MIT), `motion-canvas/motion-canvas` (MIT).
- **Optional Heavy GPU Adapters (Not Auto-Installed):** `m-bain/whisperX` (BSD-2-Clause), `facebookresearch/demucs` (MIT; FFmpeg mid/side fallback active).
- **Reference Videos (`REF-01..04`):** Registered as `pending_local_import` in `references/reference_01..04.json`. No YouTube downloads or copyrighted audio extraction performed.
