"""BEGIN CUT STUDIO — Local FastAPI + SQLite + WebSocket backend.

Powers the browser UI using the exact same BeginCutOrchestrator engine as the
master skill and CLI. Runs strictly on localhost by default.
"""

from __future__ import annotations

import asyncio
import json
import os
import sqlite3
import threading
import time
import uuid
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_PATH = os.path.join(ROOT, "studio", "studio.db")
FRONTEND_DIR = os.path.join(ROOT, "studio", "frontend", "dist")
STATIC_FALLBACK_DIR = os.path.join(ROOT, "studio", "frontend", "public")

import sys
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core import __brand__, __creator__, __tagline__, __version__
from core.dependency_manager import check_all_dependencies
from core.hardware_detector import detect_hardware
from core.orchestrator import BeginCutOrchestrator
from core.project_manager import ProjectManager
from modules.color_grading.engine import COLOR_PRESETS, EFFECT_NAMES
from modules.scene_director.camera import CAMERA_MOVEMENTS
from modules.transitions.engine import TRANSITION_NAMES
from styles.registry import list_styles


def _init_db() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS favorites (
                item_id TEXT PRIMARY KEY,
                kind TEXT,
                created_at TEXT
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS render_jobs (
                id TEXT PRIMARY KEY,
                prompt TEXT,
                status TEXT,
                progress INTEGER,
                message TEXT,
                output_video TEXT,
                project_dir TEXT,
                created_at TEXT,
                updated_at TEXT
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS usage_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id TEXT,
                event TEXT,
                created_at TEXT
            )"""
        )
        conn.commit()


_init_db()

app = FastAPI(title="BEGIN CUT STUDIO", version=__version__)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8787", "http://localhost:8787", "http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount real rendered media directories so <video> and <img> tags stream natively
for mount_name, rel_path in (
    ("/media/examples", "examples"),
    ("/media/styles", "styles"),
    ("/media/projects", "projects"),
    ("/media/gallery", "gallery"),
    ("/media/voices", "assets/voices"),
    ("/media/output", "output"),
):
    full = os.path.join(ROOT, rel_path)
    os.makedirs(full, exist_ok=True)
    app.mount(mount_name, StaticFiles(directory=full), name=mount_name.strip("/"))

ws_clients: List[WebSocket] = []
orch = BeginCutOrchestrator(os.path.join(ROOT, "projects"))
pm = ProjectManager(os.path.join(ROOT, "projects"))


class CreateProjectRequest(BaseModel):
    prompt: str
    style_id: Optional[str] = None
    language: Optional[str] = None
    aspect: str = "16:9"
    duration: float = 12.0
    mode: str = "ECO"
    color_preset: Optional[str] = None


class RemixRequest(BaseModel):
    example_id: str
    title: Optional[str] = None
    language: Optional[str] = None
    color_preset: Optional[str] = None


class FavoriteRequest(BaseModel):
    item_id: str
    kind: str = "example"


class ChatPlanRequest(BaseModel):
    message: str


class VoiceSpeakRequest(BaseModel):
    text: str
    preset_id: Optional[str] = None
    language: Optional[str] = None
    gender: Optional[str] = None
    voice_id: Optional[str] = None


def _voice_mods():
    import importlib
    if os.path.join(ROOT, "skills") not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, "skills"))
    return {
        "engines": importlib.import_module("ai-voice-over.engines"),
        "base": importlib.import_module("ai-voice-over.engines.base"),
        "presets": importlib.import_module("ai-voice-over.presets"),
        "chars": importlib.import_module("ai-voice-over.character_voices"),
        "pron": importlib.import_module("ai-voice-over.pronunciation"),
        "lang": importlib.import_module("ai-voice-over.language_detection"),
    }


@app.get("/api/voice/engines")
def api_voice_engines() -> Dict[str, Any]:
    return _voice_mods()["engines"].VoiceEngineRouter().status_report()


@app.get("/api/voice/presets")
def api_voice_presets(language: Optional[str] = None) -> Dict[str, Any]:
    items = _voice_mods()["presets"].list_presets(language=language)
    return {"count": len(items), "presets": items}


@app.get("/api/voice/voices")
def api_voice_list(language: Optional[str] = None, gender: Optional[str] = None) -> Dict[str, Any]:
    items = [v.to_dict() for v in _voice_mods()["engines"].VoiceEngineRouter().list_voices(language=language, gender=gender)]
    return {"count": len(items), "voices": items}


@app.get("/api/voice/characters")
def api_voice_characters() -> Dict[str, Any]:
    return {"characters": _voice_mods()["chars"].load_characters()}


@app.get("/api/voice/samples")
def api_voice_samples() -> Dict[str, Any]:
    idx_p = os.path.join(ROOT, "assets", "voices", "samples", "voice_library_index.json")
    if os.path.exists(idx_p):
        with open(idx_p, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {"preset_samples": [], "multilingual_samples": [], "examples": []}


@app.post("/api/voice/speak")
def api_voice_speak(req: VoiceSpeakRequest) -> Dict[str, Any]:
    vm = _voice_mods()
    pr = vm["presets"].get_preset(req.preset_id) if req.preset_id else None
    lang = req.language or (pr["language"] if pr else str(vm["lang"].detect_script_and_language(req.text)["language"]))
    tts_txt = vm["pron"].prepare_text_for_tts(req.text, language=lang)
    fname = f"studio_{uuid.uuid4().hex[:8]}.mp3"
    out_p = os.path.join(ROOT, "output", "narration", fname)
    vreq = vm["base"].VoiceRequest(
        text=tts_txt,
        language="ta" if lang == "tanglish" else lang,
        voice_id=req.voice_id or (pr["voice_id"] if pr else None),
        gender=req.gender or (pr["gender"] if pr else None),
        rate=pr["rate"] if pr else "+0%",
        pitch=pr["pitch"] if pr else "+0Hz",
        volume=pr["volume"] if pr else "+0%",
        emotion=pr["delivery"] if pr else "neutral",
        output_path=out_p,
        output_format="mp3",
    )
    res = vm["engines"].VoiceEngineRouter().synthesize(vreq)
    return {**res.to_dict(), "url": f"/media/output/narration/{fname}"}


@app.get("/api/lyric/overview")
def api_lyric_overview() -> Dict[str, Any]:
    import importlib
    if os.path.join(ROOT, "skills") not in sys.path:
        sys.path.insert(0, os.path.join(ROOT, "skills"))
    studio_m = importlib.import_module("lyric-video-studio")
    refs_m = importlib.import_module("reference-analyzer")
    anim_m = importlib.import_module("lyric-animation")
    col_m = importlib.import_module("colour-grading")
    afx_m = importlib.import_module("audio-processing")
    rep_p = os.path.join(ROOT, "examples", "lyric-demos", "lyric_library_report.json")
    rep = json.load(open(rep_p, encoding="utf-8")) if os.path.exists(rep_p) else {}
    return {
        "engines": studio_m.ten_engine_status(),
        "references": refs_m.list_references(),
        "typography_presets": anim_m.list_lyric_presets(),
        "colour_presets": col_m.list_colour_presets(),
        "audio_presets": afx_m.list_audio_presets(),
        "report": rep,
    }


class AutonomousGenerateRequest(BaseModel):
    prompt: str
    preview_only: bool = True
    duration: Optional[float] = 6.0
    language: Optional[str] = None
    resolution: Optional[str] = None


@app.get("/api/3d/overview")
def api_3d_overview() -> Dict[str, Any]:
    import modules.animation_3d as a3d
    from modules.animation_3d.examples_3d import EXAMPLES_3D

    return {
        **a3d.studio_3d_status(),
        "styles": a3d.list_3d_styles(),
        "characters": a3d.list_characters(),
        "environments": a3d.list_environments(),
        "examples_count": len(EXAMPLES_3D),
        "examples": EXAMPLES_3D,
    }


@app.get("/api/skills")
def api_skills() -> Dict[str, Any]:
    from core.skill_registry import UniversalSkillRegistry

    reg = UniversalSkillRegistry(ROOT)
    return {"skills": reg.list_skills(), "matrix": reg.capability_matrix()}


@app.post("/api/generate")
def api_autonomous_generate(req: AutonomousGenerateRequest) -> Dict[str, Any]:
    from core.universal_director import build_autonomous_plan

    ov: Dict[str, Any] = {}
    if req.duration:
        ov["duration"] = req.duration
    if req.language:
        ov["language"] = req.language
    if req.resolution:
        ov["resolution"] = req.resolution
    plan = build_autonomous_plan(req.prompt, ROOT, overrides=ov)
    return {"plan": plan, "note": "Run POST /api/render or CLI `begin-cut generate` to execute rendering."}


def _load_gallery() -> Dict[str, Any]:
    path = os.path.join(ROOT, "gallery", "index.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {"examples": [], "raw_clips": [], "before_after": [], "transitions": [], "effects": [], "typography": []}


def _update_job(job_id: str, status: str, progress: int, message: str, output_video: str = "", project_dir: str = "") -> None:
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "UPDATE render_jobs SET status=?, progress=?, message=?, output_video=?, project_dir=?, updated_at=? WHERE id=?",
            (status, progress, message, output_video, project_dir, now, job_id),
        )
        conn.commit()


async def _broadcast(payload: Dict[str, Any]) -> None:
    dead: List[WebSocket] = []
    for ws in ws_clients:
        try:
            await ws.send_json(payload)
        except Exception:
            dead.append(ws)
    for ws in dead:
        if ws in ws_clients:
            ws_clients.remove(ws)


@app.get("/api/info")
def api_info() -> Dict[str, Any]:
    return {
        "brand": __brand__,
        "creator": __creator__,
        "version": __version__,
        "tagline": __tagline__,
        "hardware": detect_hardware(ROOT).to_dict(),
        "dependencies": check_all_dependencies(),
        "color_presets": list(COLOR_PRESETS.keys()),
        "camera_movements": CAMERA_MOVEMENTS,
        "transition_names": TRANSITION_NAMES,
        "effect_names": EFFECT_NAMES,
    }


@app.get("/api/styles")
def api_styles(category: Optional[str] = None) -> Dict[str, Any]:
    items = list_styles(category)
    return {"count": len(items), "styles": items}


@app.get("/api/gallery")
def api_gallery(q: Optional[str] = None, category: Optional[str] = None) -> Dict[str, Any]:
    data = _load_gallery()
    if q:
        ql = q.lower()
        data["examples"] = [e for e in data.get("examples", []) if ql in e.get("title", "").lower() or ql in e.get("prompt", "").lower() or ql in e.get("style_id", "").lower()]
    if category and category.lower() not in ("all", "discover"):
        cl = category.lower()
        data["examples"] = [e for e in data.get("examples", []) if cl in e.get("category", "").lower() or cl in e.get("language", "").lower()]
    with sqlite3.connect(DB_PATH) as conn:
        favs = [r[0] for r in conn.execute("SELECT item_id FROM favorites").fetchall()]
        # Only report trending if real usage events exist
        trending_rows = conn.execute(
            "SELECT item_id, COUNT(*) as c FROM usage_events GROUP BY item_id ORDER BY c DESC LIMIT 12"
        ).fetchall()
    data["favorites"] = favs
    data["trending"] = [{"item_id": r[0], "views": r[1]} for r in trending_rows]
    return data


@app.get("/api/projects")
def api_projects() -> Dict[str, Any]:
    return {"projects": pm.list_projects()}


@app.post("/api/chat/plan")
def api_chat_plan(req: ChatPlanRequest) -> Dict[str, Any]:
    return orch.plan(req.message)


@app.post("/api/favorites")
def api_toggle_favorite(req: FavoriteRequest) -> Dict[str, Any]:
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("SELECT item_id FROM favorites WHERE item_id=?", (req.item_id,)).fetchone()
        if cur:
            conn.execute("DELETE FROM favorites WHERE item_id=?", (req.item_id,))
            saved = False
        else:
            conn.execute("INSERT INTO favorites(item_id, kind, created_at) VALUES(?,?,?)", (req.item_id, req.kind, now))
            saved = True
        conn.commit()
    return {"item_id": req.item_id, "favorite": saved}


@app.post("/api/remix")
def api_remix(req: RemixRequest) -> Dict[str, Any]:
    idx = _load_gallery()
    ex = next((e for e in idx.get("examples", []) if e.get("id") == req.example_id), None)
    if not ex:
        raise HTTPException(status_code=404, detail=f"Example not found: {req.example_id}")
    src_dir = os.path.join(ROOT, ex["dir"])
    res = pm.duplicate_for_remix(src_dir, new_title=req.title, overrides={"language": req.language, "color_preset": req.color_preset})
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("INSERT INTO usage_events(item_id, event, created_at) VALUES(?,?,?)", (req.example_id, "remix", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
        conn.commit()
    return res


@app.get("/api/jobs")
def api_jobs() -> Dict[str, Any]:
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, prompt, status, progress, message, output_video, project_dir, created_at, updated_at FROM render_jobs ORDER BY created_at DESC LIMIT 30"
        ).fetchall()
    return {
        "jobs": [
            {
                "id": r[0], "prompt": r[1], "status": r[2], "progress": r[3],
                "message": r[4], "output_video": r[5], "project_dir": r[6],
                "created_at": r[7], "updated_at": r[8],
            }
            for r in rows
        ]
    }


@app.post("/api/render")
async def api_render(req: CreateProjectRequest) -> Dict[str, Any]:
    job_id = f"job-{uuid.uuid4().hex[:8]}"
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO render_jobs VALUES(?,?,?,?,?,?,?,?,?)",
            (job_id, req.prompt, "queued", 0, "Queued", "", "", now, now),
        )
        conn.commit()

    loop = asyncio.get_running_loop()

    def _worker() -> None:
        try:
            _update_job(job_id, "running", 5, "Planning scenes...")
            asyncio.run_coroutine_threadsafe(_broadcast({"job_id": job_id, "status": "running", "progress": 5, "message": "Planning scenes..."}), loop)

            def _cb(done: int, total: int) -> None:
                pct = 5 + int((done / max(1, total)) * 88)
                _update_job(job_id, "running", pct, f"Rendering {done}/{total} frames")
                asyncio.run_coroutine_threadsafe(_broadcast({"job_id": job_id, "status": "running", "progress": pct, "message": f"Rendering {done}/{total} frames"}), loop)

            overrides: Dict[str, Any] = {"aspect": req.aspect, "duration": req.duration}
            if req.style_id:
                overrides["style_id"] = req.style_id
            if req.language:
                overrides["language"] = req.language
            if req.color_preset:
                overrides["color_preset"] = req.color_preset

            res = orch.create_video(prompt=req.prompt, mode=req.mode, overrides=overrides, progress_cb=_cb)
            rel_vid = "/media/projects/" + os.path.relpath(res["video_path"], os.path.join(ROOT, "projects")).replace(os.sep, "/")
            _update_job(job_id, "completed", 100, "Done", output_video=rel_vid, project_dir=res["project_dir"])
            asyncio.run_coroutine_threadsafe(_broadcast({"job_id": job_id, "status": "completed", "progress": 100, "output_video": rel_vid}), loop)
        except Exception as exc:
            _update_job(job_id, "failed", 0, str(exc))
            asyncio.run_coroutine_threadsafe(_broadcast({"job_id": job_id, "status": "failed", "progress": 0, "message": str(exc)}), loop)

    threading.Thread(target=_worker, daemon=True).start()
    return {"job_id": job_id, "status": "queued"}


@app.websocket("/ws/progress")
async def ws_progress(ws: WebSocket) -> None:
    await ws.accept()
    ws_clients.append(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        if ws in ws_clients:
            ws_clients.remove(ws)


@app.get("/")
def serve_ui() -> Any:
    for d in (FRONTEND_DIR, STATIC_FALLBACK_DIR):
        idx = os.path.join(d, "index.html")
        if os.path.exists(idx):
            return FileResponse(idx)
    return HTMLResponse("<h1>BEGIN CUT STUDIO</h1><p>Frontend assets not built yet.</p>")


if os.path.isdir(FRONTEND_DIR):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="frontend_assets")
