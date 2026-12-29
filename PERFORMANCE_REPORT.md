# BEGIN CUT — Hardware & Performance Report

Generated: `2026-12-29T17:47:56Z`

## Detected Hardware (Live)

- **OS**: Linux 7.0.0-44-generic (`x86_64`)
- **CPU Threads**: 12
- **RAM**: 15,675 MB total / 5,482 MB available
- **Disk Free**: 37.64 GB
- **GPU**: NVIDIA GeForce RTX 3050 6GB Laptop GPU (6144 MB total / 5815 MB free, driver `620.73.04`, CUDA `True`)
- **FFmpeg Encoders**: `libx264, libx265, libvpx-vp9` (Recommended: `libx264`, Mode: `BALANCED`)
- **Hardware Warnings**: NVIDIA GPU detected, but FFmpeg build has no active h264_nvenc encoder; using libx264 CPU fallback.

## Measured Benchmarks (Real Runs)

| Workload | Measured Time | Notes |
| --- | --- | --- |
| 14-prompt autonomous routing batch | `770.71 ms` | Average `55.05 ms` per prompt (pure local DAG planner) |
| 6 flagship 3D MP4 renders (`854×480 @ 20 FPS`, `4.0s`) | Avg `1.23s` / clip | Range `0.86s – 2.29s` on CPU software 3D + `libx264` |
| End-to-end `begin-cut generate` 3D ad preview (`3.0s`) | `2.46s` | Includes prompt parsing, DAG planning, 3D render, persistent manifests, and FFprobe QA |
| Full 32-test pytest suite (`task-872`) | `61.05s` | Includes live Edge TTS Tamil/English generation, Librosa beat analysis, FFmpeg renders, 3D MP4 render, FastAPI checks |
| Phase 22 + Studio API re-run (`task-883`) | `20.53s` | 5/5 passed after routing fix |

## Optimization Notes

- No `h264_nvenc` encoder is compiled into this FFmpeg build, so `libx264` CPU fallback is used automatically.
- Heavy optional AI/3D models (`Hunyuan3D-2`, `TRELLIS`, `Demucs`, `WhisperX`, `Indic Parler-TTS`) are **not** loaded or auto-installed, preserving disk space (`37.64 GB` free) and staying within 6 GB VRAM / ₹0 budget.
- Benign deprecation warnings (`417` total in full pytest run) come from Pillow 13 deprecating the explicit `mode=` argument in `Image.fromarray(...)` inside `modules/scene_director/renderer.py` and `skills/tamil-handwriting/__init__.py`.
