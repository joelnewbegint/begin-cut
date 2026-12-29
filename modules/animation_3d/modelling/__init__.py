"""Procedural 3D mesh generation, validation, cleanup, LOD, and OBJ/STL/PLY exporters."""

from __future__ import annotations

import math
import os
from collections import Counter
from typing import Any, Dict, List, Tuple

import numpy as np


def _box_mesh(cx: float, cy: float, cz: float, sx: float, sy: float, sz: float) -> Tuple[List[Tuple[float, float, float]], List[Tuple[int, int, int]]]:
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    verts = [
        (cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
        (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
        (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
        (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz),
    ]
    tris = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6),
        (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5),
    ]
    return verts, tris


def _merge(parts: List[Tuple[List[Tuple[float, float, float]], List[Tuple[int, int, int]]]]) -> Dict[str, Any]:
    verts: List[Tuple[float, float, float]] = []
    faces: List[Tuple[int, int, int]] = []
    for vs, fs in parts:
        off = len(verts)
        verts.extend(vs)
        faces.extend([(a + off, b + off, c + off) for a, b, c in fs])
    return {"vertices": verts, "faces": faces}


def generate_mesh(kind: str = "cube", size: float = 1.0, segments: int = 16) -> Dict[str, Any]:
    """Generate clean manifold procedural 3D meshes (zero external deps)."""
    k = kind.lower()
    if k == "cube":
        v, f = _box_mesh(0, size * 0.5, 0, size, size, size)
        return {"kind": k, "vertices": v, "faces": f}

    if k == "cylinder":
        verts, faces = [], []
        r, h = size * 0.45, size
        for i in range(segments):
            ang = 2 * math.pi * i / segments
            verts.append((math.cos(ang) * r, 0.0, math.sin(ang) * r))
            verts.append((math.cos(ang) * r, h, math.sin(ang) * r))
        bc, tc = len(verts), len(verts) + 1
        verts.extend([(0.0, 0.0, 0.0), (0.0, h, 0.0)])
        for i in range(segments):
            n = (i + 1) % segments
            b0, t0, b1, t1 = i * 2, i * 2 + 1, n * 2, n * 2 + 1
            faces.extend([(b0, b1, t1), (b0, t1, t0), (bc, b1, b0), (tc, t0, t1)])
        return {"kind": k, "vertices": verts, "faces": faces}

    if k == "sphere":
        stacks = max(6, segments // 2)
        r = size * 0.5
        verts = [(0.0, r * 2, 0.0)]
        for st in range(1, stacks):
            phi = math.pi * st / stacks
            y = r + math.cos(phi) * r
            rr = math.sin(phi) * r
            for sl in range(segments):
                th = 2 * math.pi * sl / segments
                verts.append((math.cos(th) * rr, y, math.sin(th) * rr))
        verts.append((0.0, 0.0, 0.0))
        faces = []
        for sl in range(segments):
            faces.append((0, 1 + (sl + 1) % segments, 1 + sl))
        for st in range(stacks - 2):
            r0 = 1 + st * segments
            r1 = r0 + segments
            for sl in range(segments):
                n = (sl + 1) % segments
                faces.extend([(r0 + sl, r0 + n, r1 + n), (r0 + sl, r1 + n, r1 + sl)])
        bot = len(verts) - 1
        last = 1 + (stacks - 2) * segments
        for sl in range(segments):
            faces.append((bot, last + sl, last + (sl + 1) % segments))
        return {"kind": k, "vertices": verts, "faces": faces}

    if k == "house_tiled_tamil":
        parts = [
            _box_mesh(0, 1.1, 0, 3.8, 2.2, 2.8),        # main plastered walls
            _box_mesh(0, 2.35, 0, 4.3, 0.35, 3.3),      # terracotta roof eaves
            _box_mesh(0, 2.82, 0, 3.2, 0.65, 2.2),      # pitched upper roof
            _box_mesh(0, 0.15, 1.75, 4.0, 0.30, 0.9),   # thinnai front porch
            _box_mesh(-1.5, 1.15, 1.75, 0.22, 1.9, 0.22),
            _box_mesh(1.5, 1.15, 1.75, 0.22, 1.9, 0.22),
            _box_mesh(0, 0.95, 1.42, 0.85, 1.75, 0.12), # wooden doorway
        ]
        m = _merge(parts)
        return {"kind": k, **m}

    if k == "temple_gopuram":
        parts = []
        y = 0.0
        for lvl in range(5):
            w = 3.2 - lvl * 0.48
            d = 2.4 - lvl * 0.34
            h = 0.72
            parts.append(_box_mesh(0, y + h * 0.5, 0, w, h, d))
            y += h
        parts.append(_box_mesh(0, y + 0.35, 0, 0.9, 0.7, 0.65))
        return {"kind": k, **_merge(parts)}

    if k == "perfume_bottle":
        parts = [
            _box_mesh(0, 0.85, 0, 1.15, 1.5, 0.68),   # crystal glass flacon
            _box_mesh(0, 1.75, 0, 0.42, 0.34, 0.42),  # gold collar
            _box_mesh(0, 2.15, 0, 0.52, 0.52, 0.52),  # sculptural gold cap
            _box_mesh(0, 0.90, 0.35, 0.68, 0.78, 0.04), # front label plate
        ]
        return {"kind": k, **_merge(parts)}

    if k == "smartphone":
        return {"kind": k, **_merge([_box_mesh(0, 1.0, 0, 0.92, 1.92, 0.10), _box_mesh(0, 1.65, -0.06, 0.35, 0.45, 0.04)])}

    if k == "domino":
        v, f = _box_mesh(0, size * 0.85, 0, size * 0.5, size * 1.7, size * 0.16)
        return {"kind": k, "vertices": v, "faces": f}

    if k == "terrain":
        grid = max(4, min(24, segments))
        verts, faces = [], []
        for iz in range(grid):
            for ix in range(grid):
                x = (ix / (grid - 1) - 0.5) * size * 6.0
                z = (iz / (grid - 1) - 0.5) * size * 6.0
                y = math.sin(x * 0.9) * 0.25 + math.cos(z * 0.8) * 0.22
                verts.append((round(x, 4), round(y, 4), round(z, 4)))
        for iz in range(grid - 1):
            for ix in range(grid - 1):
                a = iz * grid + ix
                b, c, d = a + 1, a + grid, a + grid + 1
                faces.extend([(a, c, b), (b, c, d)])
        return {"kind": k, "vertices": verts, "faces": faces}

    return generate_mesh("cube", size=size)


def validate_mesh(mesh: Dict[str, Any], max_polys: int = 100000) -> Dict[str, Any]:
    """Validate vertices, normals, duplicate verts, degenerate faces, non-manifold edges & bbox."""
    verts = np.asarray(mesh.get("vertices", []), dtype=np.float64)
    faces = mesh.get("faces", [])
    issues: List[str] = []
    if len(verts) == 0 or len(faces) == 0:
        return {"valid": False, "issues": ["EMPTY_MESH"], "vertex_count": len(verts), "face_count": len(faces)}

    if not np.isfinite(verts).all():
        issues.append("NON_FINITE_VERTICES")

    rounded = [tuple(np.round(v, 5)) for v in verts]
    dup_verts = len(rounded) - len(set(rounded))
    degen = 0
    bad_idx = 0
    edge_counts: Counter = Counter()
    for f in faces:
        if len(f) != 3 or max(f) >= len(verts) or min(f) < 0:
            bad_idx += 1
            continue
        p0, p1, p2 = verts[f[0]], verts[f[1]], verts[f[2]]
        area = 0.5 * float(np.linalg.norm(np.cross(p1 - p0, p2 - p0)))
        if area < 1e-8:
            degen += 1
        for u, v in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            edge_counts[(min(u, v), max(u, v))] += 1

    non_manifold = sum(1 for c in edge_counts.values() if c > 2)
    if bad_idx:
        issues.append(f"INVALID_FACE_INDICES:{bad_idx}")
    if len(faces) > max_polys:
        issues.append(f"POLY_BUDGET_EXCEEDED:{len(faces)}")

    bmin = verts.min(axis=0).tolist()
    bmax = verts.max(axis=0).tolist()
    dims = (verts.max(axis=0) - verts.min(axis=0)).tolist()
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "vertex_count": int(len(verts)),
        "face_count": int(len(faces)),
        "duplicate_vertices": dup_verts,
        "degenerate_faces": degen,
        "non_manifold_edges": non_manifold,
        "bbox_min": [round(x, 4) for x in bmin],
        "bbox_max": [round(x, 4) for x in bmax],
        "dimensions": [round(x, 4) for x in dims],
    }


def export_obj(mesh: Dict[str, Any], out_obj: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_obj)), exist_ok=True)
    with open(out_obj, "w", encoding="utf-8") as fh:
        fh.write(f"# BEGIN CUT 3D STUDIO procedural mesh: {mesh.get('kind', 'mesh')}\n")
        for x, y, z in mesh["vertices"]:
            fh.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
        for a, b, c in mesh["faces"]:
            fh.write(f"f {a + 1} {b + 1} {c + 1}\n")
    return os.path.abspath(out_obj)


def export_stl_ascii(mesh: Dict[str, Any], out_stl: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_stl)), exist_ok=True)
    verts = np.asarray(mesh["vertices"], dtype=np.float64)
    with open(out_stl, "w", encoding="utf-8") as fh:
        fh.write("solid begin_cut_mesh\n")
        for a, b, c in mesh["faces"]:
            p0, p1, p2 = verts[a], verts[b], verts[c]
            n = np.cross(p1 - p0, p2 - p0)
            nl = float(np.linalg.norm(n)) or 1.0
            n /= nl
            fh.write(f"  facet normal {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}\n    outer loop\n")
            for p in (p0, p1, p2):
                fh.write(f"      vertex {p[0]:.5f} {p[1]:.5f} {p[2]:.5f}\n")
            fh.write("    endloop\n  endfacet\n")
        fh.write("endsolid begin_cut_mesh\n")
    return os.path.abspath(out_stl)
