"""40 complete reusable 3D visual style presets for BEGIN CUT 3D STUDIO."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

_BASE_PRESETS: List[Dict[str, Any]] = [
    {"id": "stylized-cinematic-3d", "name": "Stylized Cinematic 3D", "lighting": "golden_hour", "material": "subsurface_soft", "camera": "orbit", "bg": "#101728", "accent": "#f5c842", "tier": "BALANCED"},
    {"id": "realistic-cinematic-3d", "name": "Realistic Cinematic 3D", "lighting": "three_point", "material": "pbr_realistic", "camera": "dolly_in", "bg": "#0e1218", "accent": "#e8c488", "tier": "CINEMATIC"},
    {"id": "semi-realistic-3d", "name": "Semi-Realistic 3D", "lighting": "soft_cinematic", "material": "pbr_balanced", "camera": "tracking", "bg": "#141923", "accent": "#f0c869", "tier": "BALANCED"},
    {"id": "low-poly-3d", "name": "Low-Poly 3D", "lighting": "studio", "material": "matte_flat", "camera": "isometric", "bg": "#182436", "accent": "#38bdf8", "tier": "ECO"},
    {"id": "isometric-3d", "name": "Isometric 3D", "lighting": "three_point", "material": "architectural_matte", "camera": "isometric", "bg": "#101828", "accent": "#f5c842", "tier": "ECO"},
    {"id": "clay-animation-3d", "name": "Clay Animation 3D", "lighting": "window_light", "material": "clay_matte", "camera": "dolly_in", "bg": "#241d1a", "accent": "#f4976c", "tier": "ECO"},
    {"id": "toy-like-3d", "name": "Toy-Like 3D", "lighting": "studio", "material": "glossy_plastic", "camera": "turntable", "bg": "#1d2236", "accent": "#ff6b9d", "tier": "ECO"},
    {"id": "miniature-diorama-3d", "name": "Miniature Diorama", "lighting": "golden_hour", "material": "tilt_shift_matte", "camera": "isometric", "bg": "#1e1a16", "accent": "#f7c873", "tier": "BALANCED"},
    {"id": "cel-shaded-3d", "name": "Cel-Shaded 3D", "lighting": "dramatic", "material": "toon_ramp", "camera": "orbit", "bg": "#121526", "accent": "#00e5ff", "tier": "ECO"},
    {"id": "toon-shaded-3d", "name": "Toon-Shaded 3D", "lighting": "soft_cinematic", "material": "toon_outline", "camera": "tracking", "bg": "#172033", "accent": "#ffd166", "tier": "ECO"},
    {"id": "hand-painted-3d", "name": "Hand-Painted 3D", "lighting": "golden_hour", "material": "painterly_albedo", "camera": "dolly_in", "bg": "#221a18", "accent": "#f4b961", "tier": "BALANCED"},
    {"id": "watercolour-3d", "name": "Watercolour 3D", "lighting": "soft_cinematic", "material": "watercolor_wash", "camera": "crane", "bg": "#1f2430", "accent": "#f6c9a5", "tier": "BALANCED"},
    {"id": "paper-cut-3d", "name": "Paper-Cut 3D", "lighting": "window_light", "material": "paper_fiber", "camera": "dolly_in", "bg": "#231e19", "accent": "#f5e6c8", "tier": "ECO"},
    {"id": "stop-motion-3d", "name": "Stop-Motion Inspired 3D", "lighting": "candlelight", "material": "felt_clay", "camera": "shoulder", "bg": "#1c1614", "accent": "#e09f3e", "tier": "BALANCED"},
    {"id": "voxel-animation-3d", "name": "Voxel Animation 3D", "lighting": "studio", "material": "voxel_plastic", "camera": "isometric", "bg": "#0f1c2e", "accent": "#64ffda", "tier": "ECO"},
    {"id": "chibi-animation-3d", "name": "Chibi Animation 3D", "lighting": "soft_cinematic", "material": "subsurface_soft", "camera": "orbit", "bg": "#281b2e", "accent": "#ff8fab", "tier": "ECO"},
    {"id": "traditional-tamil-3d", "name": "Traditional Tamil 3D", "lighting": "golden_hour", "material": "silk_and_gold", "camera": "orbit", "bg": "#241312", "accent": "#ffd700", "tier": "BALANCED"},
    {"id": "historical-reconstruction-3d", "name": "Historical Reconstruction", "lighting": "golden_hour", "material": "aged_stone", "camera": "crane", "bg": "#211912", "accent": "#d9a05b", "tier": "CINEMATIC"},
    {"id": "crime-scene-reconstruction-3d", "name": "Crime Scene Reconstruction", "lighting": "rainy_night", "material": "evidence_matte", "camera": "isometric", "bg": "#0a1220", "accent": "#f5c842", "tier": "BALANCED"},
    {"id": "architectural-visualization-3d", "name": "Architectural Visualization", "lighting": "hdri_day", "material": "concrete_glass", "camera": "walkthrough", "bg": "#16202e", "accent": "#7dd3fc", "tier": "CINEMATIC"},
    {"id": "luxury-product-3d", "name": "Luxury Product Animation", "lighting": "product_studio", "material": "gold_and_glass", "camera": "turntable", "bg": "#09090d", "accent": "#d4af37", "tier": "CINEMATIC"},
    {"id": "automobile-commercial-3d", "name": "Automobile Commercial", "lighting": "rim_dramatic", "material": "car_clearcoat", "camera": "tracking", "bg": "#0c1018", "accent": "#ff7849", "tier": "CINEMATIC"},
    {"id": "mechanical-exploded-view-3d", "name": "Mechanical Exploded View", "lighting": "studio", "material": "brushed_metal", "camera": "orbit", "bg": "#11161f", "accent": "#38bdf8", "tier": "BALANCED"},
    {"id": "scientific-visualization-3d", "name": "Scientific Visualization", "lighting": "soft_cinematic", "material": "emissive_glass", "camera": "orbit", "bg": "#081426", "accent": "#54efff", "tier": "BALANCED"},
    {"id": "space-animation-3d", "name": "Space Animation", "lighting": "rim_dramatic", "material": "emissive_nebula", "camera": "flythrough", "bg": "#04060e", "accent": "#a855f7", "tier": "BALANCED"},
    {"id": "fantasy-animation-3d", "name": "Fantasy Animation", "lighting": "volumetric", "material": "iridescent", "camera": "crane", "bg": "#0e1b24", "accent": "#ffd88a", "tier": "CINEMATIC"},
    {"id": "cyberpunk-animation-3d", "name": "Cyberpunk Animation", "lighting": "neon", "material": "wet_metal", "camera": "fpv", "bg": "#0a0714", "accent": "#ff2e93", "tier": "BALANCED"},
    {"id": "neon-wireframe-3d", "name": "Neon Wireframe 3D", "lighting": "neon", "material": "wireframe_emissive", "camera": "orbit", "bg": "#05070e", "accent": "#00e5ff", "tier": "ECO"},
    {"id": "holographic-animation-3d", "name": "Holographic Animation", "lighting": "neon", "material": "hologram_alpha", "camera": "turntable", "bg": "#06101c", "accent": "#64ffda", "tier": "ECO"},
    {"id": "abstract-procedural-3d", "name": "Abstract Procedural 3D", "lighting": "volumetric", "material": "metallic_chrome", "camera": "orbit", "bg": "#0f0d1a", "accent": "#c7a6ff", "tier": "BALANCED"},
    {"id": "infographic-3d", "name": "3D Infographic Animation", "lighting": "studio", "material": "clean_ceramic", "camera": "isometric", "bg": "#0f172a", "accent": "#f5c842", "tier": "ECO"},
    {"id": "geographical-maps-3d", "name": "3D Geographical Maps", "lighting": "hdri_day", "material": "terrain_matte", "camera": "aerial", "bg": "#0b1926", "accent": "#38bdf8", "tier": "BALANCED"},
    {"id": "cinematic-lyric-3d", "name": "Cinematic Lyric 3D", "lighting": "moonlight", "material": "gold_metallic", "camera": "dolly_in", "bg": "#0a1020", "accent": "#ffd700", "tier": "BALANCED"},
    {"id": "romantic-storytelling-3d", "name": "Romantic Storytelling 3D", "lighting": "golden_hour", "material": "silk_soft", "camera": "orbit", "bg": "#1d141c", "accent": "#ff85a2", "tier": "BALANCED"},
    {"id": "dark-mystery-3d", "name": "Dark Mystery 3D", "lighting": "rainy_night", "material": "wet_stone", "camera": "dutch_push", "bg": "#090c14", "accent": "#d4af37", "tier": "BALANCED"},
    {"id": "underwater-animation-3d", "name": "Underwater Animation", "lighting": "volumetric", "material": "caustic_glass", "camera": "drift", "bg": "#041c2c", "accent": "#54efff", "tier": "BALANCED"},
    {"id": "nature-documentary-3d", "name": "Nature Documentary 3D", "lighting": "hdri_day", "material": "foliage_sss", "camera": "crane", "bg": "#0f2018", "accent": "#9be564", "tier": "CINEMATIC"},
    {"id": "character-comedy-3d", "name": "Character-Driven Comedy", "lighting": "studio", "material": "stylized_matte", "camera": "medium_snap", "bg": "#1c2233", "accent": "#ffd166", "tier": "ECO"},
    {"id": "digital-twin-3d", "name": "Digital Twin Visualization", "lighting": "studio", "material": "technical_pbr", "camera": "orbit", "bg": "#0a111a", "accent": "#38bdf8", "tier": "BALANCED"},
    {"id": "dreamlike-surreal-3d", "name": "Dreamlike Surreal 3D", "lighting": "blue_hour", "material": "iridescent_velvet", "camera": "vertigo", "bg": "#140e24", "accent": "#c7a6ff", "tier": "BALANCED"},
]

STYLES_3D: List[Dict[str, Any]] = [
    {**p, "num": i + 1, "engines": ["blender", "threejs", "python_software_3d"], "editable": True}
    for i, p in enumerate(_BASE_PRESETS)
]
STYLE_3D_MAP: Dict[str, Dict[str, Any]] = {s["id"]: s for s in STYLES_3D}


def list_3d_styles(tier: Optional[str] = None) -> List[Dict[str, Any]]:
    if tier:
        tl = tier.upper()
        return [s for s in STYLES_3D if s["tier"] == tl]
    return list(STYLES_3D)


def get_3d_style(style_id: str) -> Dict[str, Any]:
    return dict(STYLE_3D_MAP.get(style_id, STYLE_3D_MAP["stylized-cinematic-3d"]))
