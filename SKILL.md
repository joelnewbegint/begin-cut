---
name: begin-cut
description: Create and edit videos from scripts, ideas, voiceovers, images and existing footage. Supports cinematic animation, Tamil storytelling, documentary videos, collage animation, motion graphics, subtitles, audio editing and MP4 export.
---

# BEGIN CUT — One Skill. Every Story. Endless Creativity.

**Creator:** Joel New Begin T · **Version:** 1.0.0 · **Skill ID:** `begin-cut`

BEGIN CUT is a single, local-first master AI video creation and editing skill.
Users only need to describe the video they want (or supply a script, voiceover,
images, or footage). BEGIN CUT automatically detects intent, language, genre,
and hardware, selects the compatible internal modules, generates an editable
timeline, renders a real MP4, runs FFprobe/frame QA, and delivers the result.

## Natural-Language Entry Points

- Use Begin Cut to create a video.
- Create a Tamil animation using Begin Cut.
- Edit my existing video with Begin Cut.
- Turn this audio into a documentary.
- Animate this story.
- Create a cinematic thriller.
- Generate an Instagram Reel.
- Make a paper collage explainer.
- Add subtitles and sound effects.
- Create a 3D animated scene.

## Slash & CLI Commands

Where the host supports slash commands, invoke `/begin-cut <request>`.
In any terminal environment, use `python3 begin_cut.py <command>` (or `begin-cut <command>` after setup):

```bash
begin-cut setup
begin-cut doctor
begin-cut styles
begin-cut create "Create a Tamil mystery story"
begin-cut create --script story.txt
begin-cut create --audio narration.mp3
begin-cut edit --input video.mp4 --color-preset cool_thriller --aspect 9:16
begin-cut render project.json
begin-cut voice engines
begin-cut voice voices --language ta
begin-cut voice presets
begin-cut voice speak "கடந்த இரவின் மர்மம்" --preset dark-psychological-thriller
begin-cut voice tanglish "Vanakkam makkale intha oru marma kathai"
begin-cut voice direct --script story.txt
begin-cut voice dialogue --script conv.txt
begin-cut voice sync --script story.txt --style dark-psychological-thriller --out out.mp4
begin-cut voice dub --script story.txt --source ta --targets en hi te ml kn
begin-cut examples
begin-cut gallery
begin-cut templates
begin-cut effects
begin-cut transitions
begin-cut raw-clips
begin-cut before-after
begin-cut preview example-001
begin-cut remix example-001
begin-cut apply-style example-001 --input my_video.mp4
begin-cut download starter-pack
begin-cut studio
begin-cut update
begin-cut uninstall
```

## AI Voice Over Studio (`skills/ai-voice-over/`)

Supports natural-language voice commands:
- Generate a deep Tamil cinematic voice-over.
- Change the narrator to a female voice.
- Make this narration more suspenseful.
- Generate this video in five Indian languages.
- Synchronize all animations with the narration.
- Add natural pauses before the climax.
- Regenerate only scene number four.
- Convert this Tanglish script into spoken Tamil.
- Create a documentary with emotional narration.
- Show me all available Tamil voice samples.
- Preview every cinematic voice preset.
- Change the voice without changing the visuals.

Engine priority (default budget ₹0): **Edge TTS** (free online, 309 voices / 142 locales, authentic `WordBoundary` timestamps) → **Indic Parler-TTS** (optional local Apache-2.0, 18 Indian languages) → **Indic-TTS** (optional MIT local fallback) → **ElevenLabs** (strictly opt-in paid API).

## Cinematic Lyric Video Studio (`skills/lyric-video-studio/`)

```bash
begin-cut lyric engines
begin-cut lyric refs
begin-cut lyric analyze-ref REF-01 --input authorized_clip.mp4
begin-cut lyric presets
begin-cut lyric colour-presets
begin-cut lyric audio-presets
begin-cut lyric create --lyrics lyrics.txt --audio song.wav --handwriting --aspect 9:16-fhd --out reel.mp4
begin-cut lyric audio-fx --input song.wav --preset slowed_reverb --out slowed.wav
begin-cut lyric mix --typography-ref REF-01 --colour-ref REF-02
```

Includes 10-repository integration layer (`librosa`, `scenedetect`, `moviepy`, `opencv`, `ffmpeg` active; `remotion`, `manim`, `motion_canvas` script generators; `demucs`, `whisperx` optional adapters with safe fallbacks), 30 lyric typography presets, HarfBuzz Tamil handwriting reveal, 16 colour grading presets, 15 audio editing presets, 18 romantic visual effects overlays, and 4 registered reference profiles (`REF-01..04`, pending local import).

## Phase 21 — BEGIN CUT 3D Studio (`modules/animation_3d/`)

```bash
begin-cut 3d status
begin-cut 3d styles
begin-cut 3d characters
begin-cut 3d environments
begin-cut 3d rig --character meera
begin-cut 3d lipsync "தங்கமே வணக்கம்" --language ta --duration 3.0
begin-cut 3d mesh house_tiled_tamil --out house.obj
begin-cut 3d create "Tamil village morning 3D scene" --mode ECO --duration 4
begin-cut 3d examples --build
```

Primary offline engine: **Blender** when installed (deterministic `bpy` generator + optional `blender-mcp` hook), with active **local Python software-3D perspective renderer**, **Three.js interactive HTML preview generator**, **local Newtonian physics engine** (rigid body, domino chain, cloth wave, destruction shards), **40 3D style presets**, persistent characters (`meera`, `arin`, `detective_rajan`, `chibi_robo`), procedural OBJ/STL meshes with geometry validation, Tamil/English grapheme-safe viseme lip-sync, and 30 original 3D example projects.

## Phase 22 — Universal Autonomous Skill Orchestrator (`begin-cut generate`)

```bash
begin-cut generate "Create a Tamil thriller documentary" --preview
begin-cut generate "Indha video va cinematic ah edit panni song ku sync pannu" --input clip.mp4 --audio song.mp3
begin-cut generate "Create a 3D product advertisement" --duration 5
begin-cut skills list
begin-cut skills matrix
begin-cut skills route "Create a Tamil historical crime documentary with 3D investigation scenes"
```

Auto-discovers validated `skill.json` / `*.skill.json` manifests across all 13 skill families (A–M) without executing arbitrary code, handles informal English/Tamil/Tanglish prompts, inspects supplied files via FFprobe, plans a strict DAG (`production_plan.json`, `selected_skills.json`, `execution_graph.json`, `project_memory.json`), executes real rendering pipelines, and runs automated FFprobe QA. Optional external **BEGIN 3D AI** stays completely independent.

## Progressive Internal Module Loading

Do NOT load every internal module or third-party guide into context at once.
Run `begin-cut plan "<prompt>"` (or import `core.orchestrator.BeginCutOrchestrator`)
to let the intelligent router pick only the required modules:

- `core/` — orchestrator, intent detector, workflow router, timeline, hardware, render manager, QA.
- `modules/` — scriptwriter, storyboard, scene_director, character_animation, stickman, collage_animation, documentary, motion_graphics, animation_3d, video_editor, audio_editor, subtitles, typography, transitions, color_grading, sound_design, thumbnails, export.
- `engines/` — ffmpeg, python procedural, canvas, threejs (optional), blender (optional), moviepy (optional), whisper (optional), remotion (optional), comfyui (optional).
- `adapters/` — `doorless` (MIT), `tamil_collage` (MIT), `vox_collage` (independent local + optional Unsora MCP), `omni_animate` (independent local + optional user-installed hook), `external_providers`.

## Local-First & Cost Transparency

- Core rendering, procedural audio/SFX, subtitles, Tamil HarfBuzz shaping, editing, and QA run **locally at \$0 API cost** using Python, Pillow, NumPy, and FFmpeg.
- Paid voice/image/video services (Unsora MCP, cloud TTS, AI video APIs) are strictly optional and never required.
- User recordings are never uploaded without explicit permission.
- The user's AI assistant conversation cost is separate from local rendering.

## Golden Execution Rules

1. Always run `begin-cut doctor` when setting up on a new machine.
2. Preserve original source footage — all editing is non-destructive via `timeline.json`.
3. Never split Tamil grapheme clusters during animated typography (use `modules.typography.engine.split_graphemes`).
4. Always validate rendered MP4s with `core.quality_checker.validate_video` before delivering.
5. Check `THIRD_PARTY_NOTICES.md` and `SOURCE_MANIFEST.json` before integrating external assets.
