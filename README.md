# BEGIN CUT

> **One Skill. Every Story. Endless Creativity.**

**Creator:** Joel New Begin T · **Version:** 1.0.0 · **Skill ID:** `begin-cut` · **License:** MIT

[தமிழ் README (`README.ta.md`)](README.ta.md) · [Architecture](docs/ARCHITECTURE.md) · [Third-Party Notices](THIRD_PARTY_NOTICES.md) · [Dependencies](DEPENDENCIES.md) · [Example Library Report](EXAMPLE_LIBRARY_REPORT.md)

---

## What is BEGIN CUT?

BEGIN CUT is a **single, unified, local-first master AI video creation and editing skill**.
Instead of installing and manually juggling multiple separate video skills, you install **one skill** (`begin-cut/SKILL.md`), describe the video you want in English, Tamil, or Tanglish, and let BEGIN CUT automatically:

1. Detect your intent, language, genre, target platform, duration, aspect ratio, and available hardware.
2. Route only the needed internal modules (progressive loading — keeps AI context lean!).
3. Generate a script, storyboard, shot list, character reference guide, and non-destructive `timeline.json`.
4. Render crisp animated visuals (paper collage, torn newspaper, crime boards, stickman 2-bone IK, 3D isometric rooms, maps, watercolor, Tamil heritage art, infographics, cyberpunk, typography) **locally at \$0 API cost**.
5. Shape Tamil & Indic Unicode text authentically using HarfBuzz/raqm (**never splitting Tamil vowel signs or conjuncts**).
6. Synthesize 48kHz stereo sound effects & ambient BGM, or synchronize your own voiceover.
7. Run FFprobe + frame inspection QA (aspect ratio, black frames, frozen frames, audio clipping, duration mismatch, subtitles).
8. Export playable MP4 + WebP thumbnail + SRT/ASS/VTT subtitles + editable project files.

## Quick Install

```bash
# Linux / macOS
bash installers/install.sh

# Windows PowerShell
powershell -ExecutionPolicy Bypass -File installers\install.ps1

# Verify environment
begin-cut doctor
```

By default, installation is **project-local** and never overwrites existing user skills or settings.

## Usage Examples

### Natural-Language Prompts (Antigravity / Claude Code / Codex / Cursor)
- `Use Begin Cut to create a 60-second Tamil thriller story with cinematic paper collage animation, camera movement, animated Tamil subtitles, and 1080p output.`
- `Create a Tamil animation using Begin Cut.`
- `Edit my existing video with Begin Cut.`
- `Turn this audio into a documentary.`
- `Generate an Instagram Reel.`
- `Create a 3D animated scene.`

### CLI Commands
```bash
begin-cut setup
begin-cut doctor
begin-cut styles
begin-cut create "Create a Tamil mystery story" --duration 15 --language ta
begin-cut create --script story.txt --audio narration.mp3
begin-cut edit --input video.mp4 --color-preset cool_thriller --aspect 9:16
begin-cut render projects/<id>/project.json
begin-cut examples
begin-cut raw-clips
begin-cut before-after
begin-cut transitions
begin-cut effects
begin-cut templates
begin-cut preview example-001
begin-cut remix example-001 --language ta
begin-cut apply-style example-001 --input my_video.mp4
begin-cut download starter-pack
begin-cut studio
```

## Included Capabilities

- **40 Visual Style Families** (`styles/registry.json`) with genuine procedural rendering & preview thumbnails.
- **25 Transitions** (reduced-motion safe, no harsh rapid flashing).
- **20 Visual Effects** (rain, snow, fog, dust, smoke, fire/golden particles, light rays, lens flare, film scratches, grain, VHS, neon glow, bokeh, DOF, shadow animation, letterbox, paper/watercolor texture, glass).
- **19 Cinematic Camera Movements** (dolly, pan, tilt, orbit, crane, tracking, push/pull, rack focus, Dutch angle, handheld, aerial, vertigo dolly zoom, etc.).
- **10 Color Grading Presets** (warm, cool thriller, vintage, golden hour, dark crime, natural daylight, teal & orange, B&W, muted documentary, traditional Indian cinema).
- **First-Class Multilingual Support**: Tamil, English, Tanglish, Hindi, Telugu, Malayalam, Kannada.
- **Begin Cut Studio** — Optional local dark matte-black, cream, and gold browser interface (`begin-cut studio` -> `http://127.0.0.1:8787`).
- **License-Compliant Architecture**: Full audit recorded in `SOURCE_MANIFEST.json` and `THIRD_PARTY_NOTICES.md`. Zero unlicensed or restricted-license upstream code is redistributed.

## Local Cost vs AI Assistant Cost
Local rendering, procedural audio, Tamil typography, subtitles, editing, and QA run at **\$0 API cost**. Optional cloud TTS/media providers and your AI assistant's own subscription/usage are separate.

## AI Voice Over Studio (`skills/ai-voice-over/`)

Integrated directly into BEGIN CUT (default budget: **₹0**):
- **309 Live Neural Voices / 142 Locales** via **Edge TTS** (free online, authentic `WordBoundary` timestamps; 8 Tamil regional voices across `ta-IN`, `ta-LK`, `ta-MY`, `ta-SG`).
- **Optional Local Indian-Language Backends**: `ai4bharat/indic-parler-tts` (Apache-2.0, 18 languages incl. Punjabi, Assamese, Odia, Sanskrit, lazy load/unload for 6GB VRAM) and `AI4Bharat/Indic-TTS` (MIT fallback).
- **Optional Paid Backend**: ElevenLabs REST adapter strictly blocked unless `ELEVENLABS_API_KEY` is set and `allow_paid=True` is explicitly passed.
- **30 Configurable Cinematic Voice Presets**, **AI Voice Director**, **Tanglish → Spoken Tamil**, **Custom Pronunciation Dictionary**, **Multi-Character Dialogue Tracks**, **Narration-First Sync**, **48kHz PCM WAV Mastering (`-14 LUFS`, `-1.0 dBTP`)**, **Sidechain BGM Ducking**, and **Multilingual Dubbing**.

```bash
begin-cut voice engines
begin-cut voice voices --language ta
begin-cut voice presets
begin-cut voice speak "கடந்த இரவின் மர்மம்" --preset dark-psychological-thriller
begin-cut voice tanglish "Vanakkam makkale intha oru marma kathai"
begin-cut voice sync --script story.txt --style dark-psychological-thriller --out out.mp4
begin-cut voice dub --script story.txt --source ta --targets en hi te ml kn
```

## Cinematic Lyric Video Studio (`skills/lyric-video-studio/`)

- **10-Engine Integration Layer:** Active `librosa` (BPM/beats/chorus), `scenedetect` (shot boundaries), `moviepy` (compositing), `opencv` (optical flow & k-means palettes), and `ffmpeg`; script generators for `remotion`, `manim`, and `motion_canvas`; optional adapters for `whisperx` and `demucs` (with FFmpeg mid/side stem fallback).
- **Reference Analyzer & Style Mixer:** Registers `REF-01..04` (`references/reference_01..04.json`, honestly marked `pending_local_import` — zero fabricated stats, never downloads copyrighted YouTube Shorts).
- **30 Lyric Typography Presets**, **HarfBuzz Tamil Handwriting Animation** (invisible glowing pen, underline, sheen, zero split vowel marks), **15 Emotional Storytelling Concepts**, **16 Colour Grading Presets**, **15 Audio Editing Presets** (`slowed_reverb`, romantic reverb, lo-fi, vintage radio, spatial, seamless loop + timestamp retimer), and **18 Romantic Overlays**.

```bash
begin-cut lyric engines
begin-cut lyric refs
begin-cut lyric analyze-ref REF-01 --input authorized_clip.mp4
begin-cut lyric create --lyrics lyrics.txt --audio song.wav --handwriting --aspect 9:16-fhd --out reel.mp4
begin-cut lyric audio-fx --input song.wav --preset slowed_reverb --out slowed.wav
```
