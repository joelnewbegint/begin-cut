# Dependencies — BEGIN CUT v1.0.0

## Required (Core Local Pipeline — $0 API Cost)
| Dependency | Purpose | License |
|---|---|---|
| Python >= 3.10 | Orchestrator, CLI, procedural rendering, QA | PSF |
| FFmpeg >= 5.0 & FFprobe | Encoding, filtergraphs, transitions, audio mixing, QA | LGPL/GPL (external CLI) |
| Pillow (with HarfBuzz/raqm) | Frame composition & complex Indic/Tamil text shaping | HPND |
| NumPy | Fast procedural frames, effects, audio synthesis | BSD-3-Clause |

## Recommended (Enhanced Quality)
| Dependency | Purpose | Fallback when missing |
|---|---|---|
| SciPy | Butterworth filters, audio DSP envelopes | Pure NumPy fallback |
| OpenCV (`cv2`) | Video stabilization, optical ops, face detection | PIL/FFmpeg fallback |
| SoundFile | High-speed WAV I/O | stdlib `wave` module |
| Noto Sans/Serif Tamil (system or `fonts/`) | Crisp Tamil Unicode rendering | Bundled OFL fonts in `fonts/` |
| Node.js >= 20 + Chrome/Chromium + Playwright | Three.js WebGL / Canvas / SVG deterministic capture | Python procedural renderer |
| `edge-tts` | Free neural TTS incl. Tamil (`ta-IN-ValluvarNeural` / `PallaviNeural`) | Timed offline silent track (or user voiceover) |

## Optional (Never Required)
| Dependency | Purpose | Notes |
|---|---|---|
| FastAPI + Uvicorn + Pydantic + WebSockets | Begin Cut Studio local web UI backend | CLI & skill work without these |
| React + Vite + TypeScript + Tailwind CSS | Begin Cut Studio frontend dev/build | Built static bundle served directly |
| Blender | Advanced 3D Cycles/Eevee rendering | Three.js / Python isometric fallback |
| OpenAI Whisper / `faster-whisper` | Local offline speech-to-text transcription | Script-paced timing fallback |
| MoviePy | Optional Python editing bridge | Direct FFmpeg filtergraph is default |
| Remotion | Optional React video composition | HTML/Canvas/FFmpeg default |
| ComfyUI / Unsora MCP | Optional external AI media generation | Local procedural engine is default |
| `espeak-ng` / `piper` | Offline speech synthesis | Timed placeholder / user audio |

## Language Limitations Disclosure
- **Local TTS**: `espeak-ng` / `piper` vary in Tamil voice naturalness and may not be installed by default. `edge-tts` requires internet access and offers natural neural voices for Tamil (`ta-IN`), English (`en-US`, `en-IN`), Hindi (`hi-IN`), Telugu (`te-IN`), Malayalam (`ml-IN`), and Kannada (`kn-IN`).
- **Local Transcription**: Accurate Tamil/Tanglish ASR requires `whisper` / `faster-whisper` (`medium` or larger model download). Without it, BEGIN CUT aligns narration using user-provided scripts and measured silence/duration pacing.
- **Text Shaping**: Tamil vowel signs and conjuncts require HarfBuzz/raqm (Pillow) or Chromium/libass. `begin-cut doctor` verifies this explicitly.
