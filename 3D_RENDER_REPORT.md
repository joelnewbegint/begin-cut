# BEGIN CUT 3D STUDIO — Render & QA Report

Generated: `2026-12-29T17:47:56Z`  
Renderer: `modules/animation_3d/director/renderer_3d.py` (`python_software_3d` + FFmpeg `libx264`)

## Flagship Rendered MP4s (6 verified via FFprobe)

| ID | Slug | Resolution | FPS | Codec | Duration | Audio | Size | Render Time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `3d-01` | `tamil-village-morning` | 854×480 | 20/1 | h264 | 4.0s | Silent preview | 530,429 B | 1.14s |
| `3d-06` | `isometric-crime-investigation` | 854×480 | 20/1 | h264 | 4.0s | Silent preview | 487,376 B | 0.86s |
| `3d-08` | `character-walk-run` | 854×480 | 20/1 | h264 | 4.0s | Silent preview | 482,518 B | 0.96s |
| `3d-16` | `rigid-body-domino` | 854×480 | 20/1 | h264 | 4.0s | Silent preview | 516,639 B | 1.12s |
| `3d-21` | `luxury-perfume-ad` | 854×480 | 20/1 | h264 | 4.0s | Silent preview | 509,853 B | 1.0s |
| `3d-25` | `golden-tamil-3d-lyrics` | 854×480 | 20/1 | h264 | 4.0s | Silent preview | 682,979 B | 2.29s |

## Visual Contact-Sheet Inspection

Inspected `3d_flagships_verify.png` (sampled mid-frames across all 6 MP4s):
- All 6 MP4s rendered non-black, visually distinct 3D perspective geometry with proper depth sorting and particles.
- `3d-25` (`golden-tamil-3d-lyrics`) verified HarfBuzz Tamil shaping for `தங்கமே` with intact vowel signs (`ே`, `ம`).
- `3d-08` (`character-walk-run`) currently places the articulated character beside a golden stepped tower; visually valid, though a minimal flat floor track would be cleaner in a future polish pass.
- All 6 MP4s are silent visual preview clips (`acodec: null`), ready to be paired with Voice Over Studio or Lyric Video Studio audio tracks.
- Remaining `24` of `30` 3D examples contain complete Blender `.py`, interactive Three.js `.html`, procedural `.obj` meshes, and JSON manifests (not pre-rendered to MP4 to keep disk usage small).
