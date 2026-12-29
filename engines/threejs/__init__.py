"""Three.js lightweight interactive WebGL 3D preview generator."""

from __future__ import annotations

import json
import os
import shutil
from typing import Any, Dict

ENGINE_NAME = "threejs"
OPTIONAL = True


def status() -> Dict[str, Any]:
    node = shutil.which("node")
    return {
        "engine": "threejs",
        "available": bool(node),
        "node_path": node,
        "mode": "interactive_html_preview_generator",
        "note": "Exports standalone Three.js ES-module interactive HTML scenes with OrbitControls, PBR lighting & camera rigs.",
    }


def generate_threejs_preview_html(scene_spec: Dict[str, Any], out_html: str) -> str:
    """Create a standalone interactive Three.js preview HTML file for any BEGIN CUT 3D scene."""
    os.makedirs(os.path.dirname(os.path.abspath(out_html)), exist_ok=True)
    data = json.dumps(scene_spec, ensure_ascii=False)
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>BEGIN CUT 3D Preview — {scene_spec.get("title", "Scene")}</title>
<style>
  html,body{{margin:0;height:100%;background:#0a0b10;color:#f7f1e3;font-family:system-ui,sans-serif;overflow:hidden}}
  #hud{{position:fixed;top:14px;left:16px;background:rgba(10,12,18,.72);padding:8px 14px;border:1px solid rgba(245,200,66,.35);border-radius:10px;font-size:13px}}
</style>
<script type="importmap">{{"imports":{{"three":"https://unpkg.com/three@0.170.0/build/three.module.js","three/addons/":"https://unpkg.com/three@0.170.0/examples/jsm/"}}}}</script>
</head>
<body>
<div id="hud"><strong>BEGIN CUT 3D</strong> — {scene_spec.get("title", "Preview")} · Drag to orbit · Scroll to zoom</div>
<script type="module">
import * as THREE from 'three';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';

const SPEC = {data};
const scene = new THREE.Scene();
scene.background = new THREE.Color(SPEC.bg_hex || '#0c111e');
scene.fog = new THREE.Fog(scene.background, 10, 32);

const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 100);
camera.position.set(5, 4.2, 7.2);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
document.body.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.target.set(0, 1, 0);

scene.add(new THREE.AmbientLight(0xdce4ff, 0.45));
const key = new THREE.DirectionalLight(0xffe0a8, 1.8);
key.position.set(5, 9, 6);
key.castShadow = true;
scene.add(key);

const rim = new THREE.PointLight(0x64b5ff, 22, 20);
rim.position.set(-5, 4, -4);
scene.add(rim);

const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(36, 36),
  new THREE.MeshStandardMaterial({{ color: 0x161b26, roughness: 0.85, metalness: 0.1 }})
);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

const animated = [];
for (const obj of (SPEC.objects || [])) {{
  let geo;
  if (obj.kind === 'sphere') geo = new THREE.SphereGeometry(0.55, 24, 18);
  else if (obj.kind === 'cylinder') geo = new THREE.CylinderGeometry(0.4, 0.45, 1.3, 24);
  else if (obj.kind === 'torus') geo = new THREE.TorusGeometry(0.6, 0.2, 16, 40);
  else geo = new THREE.BoxGeometry(1, 1, 1);
  const c = obj.color || [0.95, 0.78, 0.26];
  const mat = new THREE.MeshStandardMaterial({{
    color: new THREE.Color(c[0], c[1], c[2]),
    metalness: obj.metallic ?? 0.25,
    roughness: obj.roughness ?? 0.35
  }});
  const mesh = new THREE.Mesh(geo, mat);
  const loc = obj.location || [0, 0.6, 0];
  mesh.position.set(loc[0], loc[2] ?? 0.6, -(loc[1] ?? 0));
  const sc = obj.scale || [1, 1, 1];
  mesh.scale.set(sc[0], sc[2] ?? sc[1], sc[1]);
  mesh.castShadow = true;
  scene.add(mesh);
  if (obj.rotate_turntable) animated.push(mesh);
}}

addEventListener('resize', () => {{
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
}});

(function tick(now) {{
  requestAnimationFrame(tick);
  for (const m of animated) m.rotation.y = now * 0.0008;
  controls.update();
  renderer.render(scene, camera);
}})(0);
</script>
</body>
</html>
"""
    with open(out_html, "w", encoding="utf-8") as fh:
        fh.write(html)
    return os.path.abspath(out_html)
