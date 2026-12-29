# BEGIN CUT — Universal Autonomous Director Report

Generated: `2026-12-29T17:47:56Z`  
Modules: `core/universal_director.py`, `core/autonomous_pipeline.py`, `core/skill_registry.py`  
CLI Entry Points: `begin-cut generate "PROMPT"`, `begin-cut skills list|route|write-manifests`, `begin-cut 3d ...`  
Studio API: `GET /api/skills`, `POST /api/generate`, `GET /api/3d/overview`

## Live Engine Probe (18 entries covering 17+ referenced engines)

| Engine | Status | Role |
| --- | --- | --- |
| `ffmpeg` | Available | Encoding/decoding/audio/compositing |
| `ffprobe` | Available | Media QA & inspection |
| `opencv` | Available | Tracking/image processing/video analysis |
| `moviepy` | Available | Python clip editing & compositing |
| `pyscenedetect` | Available | Automatic shot boundary detection |
| `librosa` | Available | Beat/BPM/onset music analysis |
| `edge_tts` | Available | Free online multilingual neural TTS |
| `threejs` | Available | Interactive WebGL HTML 3D previews |
| `remotion` | Available | Scaffold generator (React deps optional) |
| `motion_canvas` | Available | Scaffold generator (TS deps optional) |
| `manim` | Not Installed (Optional) | Mathematical/educational vector animation |
| `blender` | Not Installed (Optional) | Primary offline 3D engine (optional install) |
| `whisperx` | Not Installed (Optional) | Neural transcription & forced alignment |
| `demucs` | Not Installed (Optional) | Neural vocal/instrumental separation |
| `indic_parler` | Not Installed (Optional) | Local Indian-language neural TTS |
| `comfyui` | Not Installed (Optional) | Optional external local diffusion server |
| `ollama` | Not Installed (Optional) | Optional local LLM planner |
| `kdenlive` | Not Installed (Optional) | Optional desktop timeline editor |

## Verified Prompt Routing (14/14 PASS, 770.71 ms total)

| Prompt | Routing Case | Lang | Primary Engine | Status |
| --- | --- | --- | --- | --- |
| `Create a Tamil psychological thriller documentary` | `case_7_crime_thriller` | `ta` | `python_procedural` | PASS |
| `Make a stickman comedy animation` | `case_8_cartoon_stickman` | `en` | `python_procedural` | PASS |
| `Create a 3D isometric crime investigation scene` | `case_15_multi_category` | `en` | `python_software_3d` | PASS |
| `Make a romantic Tamil lyric video with supplied song and lyrics` | `case_5_song_and_lyrics` | `ta` | `lyric_video_studio_ffmpeg` | PASS |
| `Indha video va cinematic ah edit panni song ku sync pannu` | `case_4_song_and_video` | `tanglish` | `ffmpeg` | PASS |
| `Create a luxury product advertisement` | `case_11_product_ad` | `en` | `python_procedural` | PASS |
| `Explain cloud computing in an educational video` | `case_10_educational_explainer` | `en` | `python_procedural` | PASS |
| `Create a historical paper collage documentary` | `case_6_documentary` | `en` | `python_procedural` | PASS |
| `Generate an Instagram Reel about rain` | `case_12_social_reel` | `en` | `python_procedural` | PASS |
| `Replace scene three and make the ending more emotional` | `case_13_existing_project_modification` | `en` | `ffmpeg` | PASS |
| `Create a 3D perfume commercial turntable` | `case_9_3d_animation` | `en` | `python_software_3d` | PASS |
| `Edit my uploaded raw footage cleanly` | `case_3_raw_video_clips` | `en` | `ffmpeg` | PASS |
| `Create a Tamil historical crime documentary with 3D investigation scenes and paper collage` | `case_15_multi_category` | `ta` | `python_software_3d` | PASS |
| `An inspiring idea about dreams` | `case_1_idea_only` | `en` | `python_procedural` | PASS |

## End-to-End Autonomous CLI Generation Check

Command:
```bash
.venv/bin/python begin_cut.py generate "Create a 3D product advertisement" --preview --duration 3
```
- Output directory: `projects/auto_20261229_231628_create-a-3d-product-advertisement/`
- Routing case: `case_9_3d_animation` | Primary engine: `python_software_3d` | Elapsed: `2.46s`
- Persistent artifacts saved: `production_plan.json`, `selected_skills.json`, `execution_graph.json`, `execution_log.json`, `asset_manifest.json`, `asset_licenses.json`, `scene_manifest.json`, `timeline.json`, `render_settings.json`, `task_status.json`, `project_memory.json`, `qa_report.json`, `quality_report.md`
- QA result: **`PASSED`** (`issues: []`, `warnings: []`, `854×480`, `h264`, `yuv420p`, `3.0s`, `461,639 B`, `0` black frames, `0` frozen pairs, `motion_delta_mean: 2.81`, silent preview)

## Honest UI & External Adapter Notes

- Studio backend endpoints (`/api/3d/overview`, `/api/skills`, `/api/generate`) are live and tested.
- `studio/frontend/public/index.html` was not rebuilt in this pass with dedicated 3D viewport / skill-registry UI tabs.
- Uninstalled optional engines (`blender`, `whisperx`, `demucs`, `manim`, `indic_parler`, `comfyui`, `ollama`, `kdenlive`, `BEGIN 3D AI`) are honestly surfaced as unavailable rather than faked.
