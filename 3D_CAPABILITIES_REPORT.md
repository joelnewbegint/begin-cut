# BEGIN CUT 3D STUDIO — Capabilities Report

Generated: `2026-12-29T17:47:56Z`  
Module: `begin-cut/modules/animation_3d/` (internal module of `begin-cut`, zero separate app)  
Default Budget: ₹0

## Live Engine Availability

| Engine | Status | Notes |
| --- | --- | --- |
| `python_software_3d` | **Active (Primary local fallback)** | Real perspective projection, look-at matrix, backface culling, painter Z-sort, Lambert + rim shading, articulated skeletons, extruded HarfBuzz Tamil text |
| `threejs` | **Active (HTML generator)** | Node `/home/erjoel/.local/bin/node` — exports standalone interactive Three.js ES-module HTML scenes with OrbitControls |
| `physics_local` | **Active (Local CPU)** | Newtonian rigid-body, domino chain, cloth wave, destruction shards |
| `blender` | **Optional — Not Installed** | `bpy` script generator active; install Blender 4.5 LTS to unlock native Cycles/EEVEE/Rigify |
| `blender-mcp` | **Optional — Not Installed** | Hook documented (`ahujasid/blender-mcp`); requires Blender + user opt-in |
| `godot` | **Optional — Not Installed** | CLI adapter only (`MIT`) |
| `pybullet` / `taichi` / `warp` | **Optional — Not Installed** | Not auto-installed; local physics fallback runs by default |
| AI 3D Generators (`TripoSR`, `stable-fast-3d`, `Hunyuan3D-2`, `TRELLIS`, `InstantMesh`, `BEGIN 3D AI`) | **Optional — Not Installed** | Restricted licences or >6 GB VRAM typical; never auto-installed |

## Registered Counts (Verified Live)

- **3D Style Presets**: `40` (`modules/animation_3d/styles_3d.py`)
- **Characters**: `4` (`meera`, `arin`, `detective_rajan`, `chibi_robo`, 8 turnaround views)
- **Human Rig**: 18-bone humanoid IK/FK armature with validator (`modules/animation_3d/rigging/`)
- **Body Animation Actions**: `15` reusable joint pose actions
- **Lip Sync**: Tamil & Latin grapheme-safe phoneme → viseme mapper + explicitly labelled `amplitude_jaw_fallback`
- **Procedural Environments**: `10` environments + `19` lighting presets
- **Example Projects**: `30` generated under `examples/3d-animation/` (`6` rendered playable MP4s, `24` source-only Blender/Three.js/OBJ scaffolds)
- **Studio Backend API**: `/api/3d/overview` active in `studio/backend/server.py` (frontend HTML tab not rebuilt in this pass)

## Evaluated Repositories (26 total)

| Repository | Category | License | Integration |
| --- | --- | --- | --- |
| `blender` | core_engine | GPL-3.0 | `optional_cli_subprocess_bpy` |
| `blender-mcp` | core_engine | MIT | `optional_mcp_adapter` |
| `three.js` | core_engine | MIT | `html_preview_generator` |
| `react-three-fiber` | core_engine | MIT | `optional_frontend_adapter` |
| `drei` | core_engine | MIT | `optional_frontend_adapter` |
| `Babylon.js` | core_engine | Apache-2.0 | `evaluated_optional_adapter` |
| `godot` | core_engine | MIT | `optional_cli_adapter` |
| `mediapipe` | character_motion | Apache-2.0 | `optional_python_adapter` |
| `openpose` | character_motion | Academic Non-Commercial (Restricted) | `excluded_by_default_optional_hook` |
| `freemocap` | character_motion | AGPL-3.0 | `optional_data_importer` |
| `rhubarb-lip-sync` | character_motion | MIT | `optional_cli_adapter` |
| `makehuman` | character_motion | AGPL-3.0 (models CC0) | `optional_asset_importer` |
| `VRM-Addon-for-Blender` | character_motion | MIT | `optional_blender_addon` |
| `TripoSR` | ai_3d_generation | MIT (check weights card) | `optional_adapter_not_auto_installed` |
| `stable-fast-3d` | ai_3d_generation | Stability AI Community License (Restricted) | `excluded_by_default_optional_hook` |
| `Hunyuan3D-2` | ai_3d_generation | Tencent Hunyuan Community License (Restricted) | `optional_external_hook_only` |
| `TRELLIS` | ai_3d_generation | MIT | `optional_external_hook_only` |
| `InstantMesh` | ai_3d_generation | Apache-2.0 | `optional_external_hook_only` |
| `Open3D` | ai_3d_generation | MIT | `optional_python_adapter` |
| `trimesh` | ai_3d_generation | MIT | `optional_python_adapter` |
| `bullet3` | physics | zlib | `optional_python_adapter` |
| `rapier` | physics | Apache-2.0 | `evaluated_optional_adapter` |
| `cannon-es` | physics | MIT | `evaluated_optional_adapter` |
| `taichi` | physics | Apache-2.0 | `optional_python_adapter` |
| `warp` | physics | Apache-2.0 | `optional_python_adapter` |
| `openvdb` | physics | MPL-2.0 | `optional_blender_builtin` |

## Honest Scope Notes

- No GPU ray-tracing / Cycles / EEVEE rendering occurs without Blender installed.
- `python_software_3d` previews are stylized real-perspective software renders meant for fast deterministic pre-vis, blocking, physics demos, and Tamil 3D text previews at low memory.
- Restricted repositories (`openpose`, `stable-fast-3d`, `Hunyuan3D-2`) are excluded by default.
