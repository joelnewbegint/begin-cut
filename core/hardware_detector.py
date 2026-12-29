"""Hardware detection and performance-mode selection for BEGIN CUT.

Never assumes CUDA, NVENC, or discrete GPUs are present; gracefully selects
ECO / BALANCED / CINEMATIC / CUSTOM presets based on live system telemetry.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


PERFORMANCE_MODES: Dict[str, Dict[str, Any]] = {
    "ECO": {
        "width": 1280,
        "height": 720,
        "fps": 24,
        "preset": "veryfast",
        "crf": 24,
        "threads": 4,
        "effects_quality": "low",
        "use_gpu": False,
        "description": "CPU-friendly 720p preview rendering for low-RAM or CPU-only systems.",
    },
    "BALANCED": {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "preset": "medium",
        "crf": 20,
        "threads": 0,  # auto
        "effects_quality": "medium",
        "use_gpu": True,
        "description": "Full 1080p rendering with hardware acceleration when available.",
    },
    "CINEMATIC": {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "preset": "slow",
        "crf": 17,
        "threads": 0,
        "effects_quality": "high",
        "use_gpu": True,
        "description": "High-bitrate cinema output with enhanced lighting, grain, and color grading.",
    },
    "CUSTOM": {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "preset": "medium",
        "crf": 20,
        "threads": 0,
        "effects_quality": "medium",
        "use_gpu": True,
        "description": "User-defined rendering resolution, frame rate, encoder, and effects.",
    },
}


@dataclass
class GPUInfo:
    name: str
    vram_total_mb: int = 0
    vram_free_mb: int = 0
    driver: str = ""
    vendor: str = "unknown"
    cuda_available: bool = False


@dataclass
class HardwareProfile:
    os_name: str
    os_release: str
    arch: str
    cpu_count: int
    ram_total_mb: int
    ram_available_mb: int
    disk_free_gb: float
    gpus: List[GPUInfo] = field(default_factory=list)
    ffmpeg_hw_encoders: List[str] = field(default_factory=list)
    recommended_mode: str = "BALANCED"
    recommended_encoder: str = "libx264"
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _detect_ram_mb() -> tuple[int, int]:
    total_mb = 0
    avail_mb = 0
    sys_name = platform.system().lower()
    if sys_name == "linux" and os.path.exists("/proc/meminfo"):
        try:
            with open("/proc/meminfo", "r", encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("MemTotal:"):
                        total_mb = int(line.split()[1]) // 1024
                    elif line.startswith("MemAvailable:"):
                        avail_mb = int(line.split()[1]) // 1024
        except OSError:
            pass
    elif sys_name == "darwin":
        try:
            out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()
            total_mb = int(out) // (1024 * 1024)
            avail_mb = total_mb // 2
        except Exception:
            pass
    elif sys_name == "windows":
        try:
            import ctypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            total_mb = int(stat.ullTotalPhys // (1024 * 1024))
            avail_mb = int(stat.ullAvailPhys // (1024 * 1024))
        except Exception:
            pass
    return total_mb, avail_mb


def _detect_gpus() -> List[GPUInfo]:
    gpus: List[GPUInfo] = []
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.check_output(
                [
                    "nvidia-smi",
                    "--query-gpu=name,memory.total,memory.free,driver_version",
                    "--format=csv,noheader,nounits",
                ],
                text=True,
                timeout=5,
                stderr=subprocess.DEVNULL,
            )
            for line in out.strip().splitlines():
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 4:
                    gpus.append(
                        GPUInfo(
                            name=parts[0],
                            vram_total_mb=int(float(parts[1])),
                            vram_free_mb=int(float(parts[2])),
                            driver=parts[3],
                            vendor="nvidia",
                            cuda_available=True,
                        )
                    )
        except Exception:
            pass
    return gpus


def _detect_ffmpeg_hw_encoders() -> List[str]:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return []
    found: List[str] = []
    candidates = [
        "h264_nvenc",
        "hevc_nvenc",
        "h264_vaapi",
        "h264_qsv",
        "h264_videotoolbox",
        "h264_amf",
        "libx264",
        "libx265",
        "libvpx-vp9",
    ]
    try:
        out = subprocess.check_output(
            [ffmpeg_bin, "-hide_banner", "-encoders"],
            text=True,
            timeout=5,
            stderr=subprocess.DEVNULL,
        )
        for enc in candidates:
            if f" {enc} " in out:
                found.append(enc)
    except Exception:
        pass
    return found


def _test_nvenc_usable(ffmpeg_bin: Optional[str]) -> bool:
    if not ffmpeg_bin:
        return False
    try:
        res = subprocess.run(
            [
                ffmpeg_bin,
                "-hide_banner",
                "-loglevel",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=c=black:s=256x256:d=0.1",
                "-c:v",
                "h264_nvenc",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            timeout=8,
        )
        return res.returncode == 0
    except Exception:
        return False


def detect_hardware(path_for_disk: str = ".") -> HardwareProfile:
    sys_name = platform.system()
    sys_rel = platform.release()
    arch = platform.machine()
    cpu_count = os.cpu_count() or 2
    ram_total, ram_avail = _detect_ram_mb()
    disk_usage = shutil.disk_usage(os.path.abspath(path_for_disk))
    disk_free_gb = round(disk_usage.free / (1024**3), 2)
    gpus = _detect_gpus()
    encoders = _detect_ffmpeg_hw_encoders()
    warnings: List[str] = []

    if ram_avail and ram_avail < 2500:
        warnings.append(f"Low available RAM ({ram_avail} MB). Consider ECO mode or sequential scene rendering.")
    if disk_free_gb < 2.0:
        warnings.append(f"Low disk space ({disk_free_gb} GB free). Clean temporary render caches before large exports.")

    ffmpeg_bin = shutil.which("ffmpeg")
    nvenc_ok = "h264_nvenc" in encoders and bool(gpus) and _test_nvenc_usable(ffmpeg_bin)
    if gpus and not nvenc_ok:
        warnings.append("NVIDIA GPU detected, but FFmpeg build has no active h264_nvenc encoder; using libx264 CPU fallback.")

    if nvenc_ok:
        recommended_encoder = "h264_nvenc"
    elif "h264_videotoolbox" in encoders and sys_name == "Darwin":
        recommended_encoder = "h264_videotoolbox"
    else:
        recommended_encoder = "libx264"

    if (ram_total and ram_total < 8000) or cpu_count <= 2:
        recommended_mode = "ECO"
    elif (gpus and max(g.vram_total_mb for g in gpus) >= 6000) and ram_total >= 12000:
        recommended_mode = "BALANCED"
    else:
        recommended_mode = "BALANCED" if cpu_count >= 4 else "ECO"

    return HardwareProfile(
        os_name=sys_name,
        os_release=sys_rel,
        arch=arch,
        cpu_count=cpu_count,
        ram_total_mb=ram_total,
        ram_available_mb=ram_avail,
        disk_free_gb=disk_free_gb,
        gpus=gpus,
        ffmpeg_hw_encoders=encoders,
        recommended_mode=recommended_mode,
        recommended_encoder=recommended_encoder,
        warnings=warnings,
    )


def resolve_render_profile(
    mode: str = "BALANCED",
    aspect: str = "16:9",
    custom: Optional[Dict[str, Any]] = None,
    hw: Optional[HardwareProfile] = None,
) -> Dict[str, Any]:
    norm_mode = (mode or "BALANCED").upper()
    if norm_mode not in PERFORMANCE_MODES:
        norm_mode = "BALANCED"
    cfg = dict(PERFORMANCE_MODES[norm_mode])
    if custom:
        cfg.update({k: v for k, v in custom.items() if v is not None})

    # Apply aspect ratio while respecting mode height/scale
    short_side = min(cfg["width"], cfg["height"])
    long_side = max(cfg["width"], cfg["height"])
    norm_aspect = aspect.replace("x", ":").strip()
    if norm_aspect == "9:16":
        cfg["width"], cfg["height"] = short_side, long_side
    elif norm_aspect == "1:1":
        side = short_side if short_side >= 720 else 720
        cfg["width"], cfg["height"] = side, side
    elif norm_aspect == "4:5":
        h = short_side if norm_mode == "ECO" else 1350
        w = int(round(h * 4 / 5 / 2) * 2)
        cfg["width"], cfg["height"] = w, h
    else:
        cfg["width"], cfg["height"] = long_side, short_side
        norm_aspect = "16:9"

    hw_profile = hw or detect_hardware()
    cfg["mode"] = norm_mode
    cfg["aspect"] = norm_aspect
    cfg["encoder"] = hw_profile.recommended_encoder if cfg.get("use_gpu") else "libx264"
    # Guarantee even dimensions for yuv420p
    cfg["width"] = int(cfg["width"]) - (int(cfg["width"]) % 2)
    cfg["height"] = int(cfg["height"]) - (int(cfg["height"]) % 2)
    return cfg


def query_gpu_memory_mb() -> Optional[Dict[str, int]]:
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used,memory.free,memory.total", "--format=csv,noheader,nounits"],
            text=True,
            timeout=4,
            stderr=subprocess.DEVNULL,
        ).strip().splitlines()[0]
        used, free, total = [int(float(x.strip())) for x in out.split(",")]
        return {"used_mb": used, "free_mb": free, "total_mb": total}
    except Exception:
        return None
