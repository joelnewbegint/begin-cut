"""100% original procedural 48kHz stereo sound design & BGM synthesizer.

Zero external sample packs or API calls required. Uses NumPy (and SciPy if
installed) to craft crisp foley SFX and atmospheric musical beds.
"""

from __future__ import annotations

import math
import os
import wave
from typing import Any, Dict, List, Optional

import numpy as np

SR = 48000


def _pan_stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    p = max(-1.0, min(1.0, float(pan)))
    left = math.cos((p + 1.0) * math.pi / 4.0)
    right = math.sin((p + 1.0) * math.pi / 4.0)
    return np.column_stack((mono * left, mono * right))


def _moving_avg(x: np.ndarray, win: int) -> np.ndarray:
    w = max(1, int(win))
    kernel = np.ones(w, dtype=np.float64) / w
    return np.convolve(x, kernel, mode="same")


def _band_limit(x: np.ndarray, low_hz: float = 100.0, high_hz: float = 6000.0) -> np.ndarray:
    try:
        from scipy import signal

        nyq = SR * 0.5
        lo = max(0.002, min(0.95, low_hz / nyq))
        hi = max(lo + 0.01, min(0.98, high_hz / nyq))
        sos = signal.butter(3, [lo, hi], btype="bandpass", output="sos")
        return signal.sosfilt(sos, x)
    except Exception:
        # Pure NumPy FFT fallback
        spec = np.fft.rfft(x)
        freqs = np.fft.rfftfreq(len(x), d=1.0 / SR)
        mask = (freqs >= low_hz) & (freqs <= high_hz)
        return np.fft.irfft(spec * mask, n=len(x))


def write_wav_stereo(path: str, audio: np.ndarray, sr: int = SR) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    arr = np.asarray(audio, dtype=np.float64)
    if arr.ndim == 1:
        arr = np.column_stack((arr, arr))
    arr = np.clip(arr, -0.99, 0.99)
    pcm = (arr * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return os.path.abspath(path)


def synth_sfx(name: str, seed: int = 42, pan: float = 0.0, duration: Optional[float] = None) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n_name = (name or "whoosh").lower()

    if n_name == "whoosh":
        d = duration or 0.45
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        noise = rng.standard_normal(n)
        env = np.sin(math.pi * np.linspace(0, 1, n)) ** 1.6
        mono = _band_limit(noise, 220, 2600) * env * 0.8
    elif n_name == "paper_tear":
        d = duration or 0.42
        n = int(d * SR)
        noise = rng.standard_normal(n)
        crackle = (rng.random(n) > 0.96).astype(np.float64) * 3.0
        env = np.exp(-np.linspace(0, 3.2, n)) * (0.5 + 0.5 * np.sin(np.linspace(0, 22 * math.pi, n)))
        mono = _band_limit(noise * 0.7 + crackle, 900, 7500) * env * 0.65
    elif n_name == "page_turn":
        d = duration or 0.35
        n = int(d * SR)
        noise = rng.standard_normal(n)
        env = np.sin(math.pi * np.linspace(0, 1, n)) ** 2.2
        mono = _band_limit(noise, 500, 4200) * env * 0.55
    elif n_name == "typewriter":
        d = duration or 0.08
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        click = np.sin(2 * math.pi * 1650 * t) * np.exp(-t * 90)
        thump = _band_limit(rng.standard_normal(n), 250, 2400) * np.exp(-t * 70)
        mono = (click * 0.4 + thump * 0.6) * 0.7
    elif n_name in ("boom", "impact"):
        d = duration or 0.95
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        freq = 120.0 * np.exp(-t * 3.5) + 38.0
        phase = 2 * math.pi * np.cumsum(freq) / SR
        sub = np.sin(phase) * np.exp(-t * 3.2)
        hit = _band_limit(rng.standard_normal(n), 60, 900) * np.exp(-t * 14.0) * 0.5
        mono = np.tanh((sub + hit) * 1.3) * 0.78
    elif n_name == "heartbeat":
        d = duration or 0.85
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        beat1 = np.sin(2 * math.pi * 55 * t) * np.exp(-((t - 0.12) ** 2) / 0.0025)
        beat2 = np.sin(2 * math.pi * 48 * t) * np.exp(-((t - 0.36) ** 2) / 0.0032) * 0.72
        mono = np.tanh((beat1 + beat2) * 1.8) * 0.75
    elif n_name == "chime":
        d = duration or 0.9
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        mono = (np.sin(2 * math.pi * 880 * t) + 0.45 * np.sin(2 * math.pi * 1320 * t) + 0.25 * np.sin(2 * math.pi * 1760 * t)) * np.exp(-t * 4.0) * 0.32
    elif n_name == "pop":
        d = duration or 0.12
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        freq = 280.0 + 480.0 * np.exp(-t * 45.0)
        mono = np.sin(2 * math.pi * np.cumsum(freq) / SR) * np.exp(-t * 32.0) * 0.65
    elif n_name == "shutter":
        d = duration or 0.16
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        mono = _band_limit(rng.standard_normal(n), 1200, 9000) * (np.exp(-((t - 0.02) ** 2) / 0.00018) + 0.7 * np.exp(-((t - 0.09) ** 2) / 0.00022)) * 0.7
    elif n_name == "glitch":
        d = duration or 0.24
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        sq = np.sign(np.sin(2 * math.pi * (180 + 900 * ((t * 40).astype(int) % 3)) * t))
        mono = (sq * 0.3 + rng.standard_normal(n) * 0.2) * np.sin(math.pi * np.linspace(0, 1, n)) * 0.42
    elif n_name == "riser":
        d = duration or 1.4
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        freq = 120.0 * (2.0 ** (t / d * 3.0))
        tone = np.sin(2 * math.pi * np.cumsum(freq) / SR) * 0.28
        rush = _band_limit(rng.standard_normal(n), 400, 5200) * 0.3
        env = (t / d) ** 1.9
        mono = (tone + rush) * env * 0.75
    elif n_name == "rain":
        d = duration or 2.5
        n = int(d * SR)
        noise = rng.standard_normal(n)
        drops = (rng.random(n) > 0.996).astype(np.float64) * rng.uniform(0.3, 1.0, n)
        mono = (_band_limit(noise, 700, 6500) * 0.22 + _band_limit(drops, 1200, 7500) * 0.4)
    elif n_name == "thunder":
        d = duration or 2.2
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        env = np.exp(-t * 1.4) * (0.6 + 0.4 * np.sin(2 * math.pi * 3.2 * t))
        mono = _band_limit(rng.standard_normal(n), 35, 320) * env * 1.1
    elif n_name == "railway_horn":
        d = duration or 1.6
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        env = np.minimum(1.0, t / 0.18) * np.minimum(1.0, (d - t) / 0.35)
        chord = np.sin(2 * math.pi * 246.94 * t) + 0.85 * np.sin(2 * math.pi * 311.13 * t) + 0.55 * np.sin(2 * math.pi * 369.99 * t)
        mono = np.tanh(chord * 0.6) * env * 0.36
    elif n_name == "footstep":
        d = duration or 0.18
        n = int(d * SR)
        t = np.linspace(0, d, n, endpoint=False)
        mono = _band_limit(rng.standard_normal(n), 110, 1200) * np.exp(-t * 28.0) * 0.72
    else:
        return synth_sfx("whoosh", seed=seed, pan=pan, duration=duration)

    return _pan_stereo(np.clip(mono, -0.95, 0.95), pan=pan)


def synth_bgm(style: str, duration: float, seed: int = 7) -> np.ndarray:
    """Synthesize smooth looping ambient BGM underscore beds."""
    rng = np.random.default_rng(seed)
    n = max(1, int(duration * SR))
    t = np.linspace(0, duration, n, endpoint=False)
    st = (style or "editorial_pulse").lower()

    if st == "suspense_pulse":
        drone = np.sin(2 * math.pi * 55.0 * t) * 0.30 + np.sin(2 * math.pi * 82.41 * t) * 0.16
        pulse = (0.5 + 0.5 * np.sin(2 * math.pi * 1.45 * t)) ** 3
        shimmer = _band_limit(rng.standard_normal(n), 280, 1400) * 0.04 * pulse
        left = drone * (0.6 + 0.4 * pulse) + shimmer
        right = drone * (0.6 + 0.4 * np.roll(pulse, int(0.08 * SR))) + shimmer
        out = np.column_stack((left, right))
    elif st == "docu_ambient":
        chords = [146.83, 174.61, 220.0, 261.63]
        pad = sum(np.sin(2 * math.pi * f * t + i) * 0.10 for i, f in enumerate(chords))
        lfo = 0.7 + 0.3 * np.sin(2 * math.pi * 0.18 * t)
        out = np.column_stack((pad * lfo, pad * np.roll(lfo, int(0.4 * SR))))
    elif st == "playful_bounce":
        bpm = 112.0
        beat_idx = (t * (bpm / 60.0)).astype(int)
        beat_frac = (t * (bpm / 60.0)) % 1.0
        notes = np.array([261.63, 329.63, 392.00, 329.63, 293.66, 349.23, 440.00, 392.00])
        freqs = notes[beat_idx % len(notes)]
        pluck = np.sin(2 * math.pi * np.cumsum(freqs) / SR) * np.exp(-beat_frac * 5.2) * 0.22
        bass = np.sin(2 * math.pi * (freqs * 0.5) * t) * np.exp(-beat_frac * 3.0) * 0.12
        out = _pan_stereo(pluck + bass, 0.0)
    elif st == "tech_minimal":
        bpm = 118.0
        bfrac = (t * (bpm / 60.0)) % 1.0
        kick = np.sin(2 * math.pi * (95.0 * np.exp(-bfrac * 9.0) + 42.0) * bfrac) * np.exp(-bfrac * 8.0) * 0.22
        arp_notes = np.array([220.0, 261.63, 329.63, 440.0])
        arp_f = arp_notes[(t * (bpm / 15.0)).astype(int) % 4]
        arp = np.sin(2 * math.pi * np.cumsum(arp_f) / SR) * 0.09
        out = np.column_stack((kick + arp, kick + np.roll(arp, int(0.12 * SR))))
    elif st == "warm_drone":
        pad = (
            np.sin(2 * math.pi * 130.81 * t) * 0.18
            + np.sin(2 * math.pi * 196.00 * t) * 0.12
            + np.sin(2 * math.pi * 246.94 * t) * 0.08
            + np.sin(2 * math.pi * 329.63 * t) * 0.05
        )
        swell = 0.72 + 0.28 * np.sin(2 * math.pi * 0.14 * t)
        out = np.column_stack((pad * swell, pad * swell * 0.96))
    else:  # editorial_pulse
        bpm = 104.0
        bfrac = (t * (bpm / 60.0)) % 1.0
        bass = np.sin(2 * math.pi * 110.0 * t) * (0.4 + 0.6 * np.exp(-bfrac * 6.0)) * 0.14
        marimba_f = np.array([220.0, 329.63, 293.66, 261.63])[(t * (bpm / 30.0)).astype(int) % 4]
        marimba = np.sin(2 * math.pi * np.cumsum(marimba_f) / SR) * np.exp(-((t * (bpm / 30.0)) % 1.0) * 6.5) * 0.16
        out = np.column_stack((bass + marimba, bass + np.roll(marimba, int(0.14 * SR))))

    # Smooth fade in & fade out
    fi = min(n // 4, int(0.5 * SR))
    fo = min(n // 4, int(0.8 * SR))
    if fi > 0:
        out[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    if fo > 0:
        out[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return np.clip(out, -0.95, 0.95)


def mix_soundtrack(
    duration: float,
    out_wav: str,
    bgm_style: str = "editorial_pulse",
    bgm_gain: float = 0.32,
    events: Optional[List[Dict[str, Any]]] = None,
    voice_wav: Optional[str] = None,
    ambience: Optional[str] = None,
    ambience_gain: float = 0.18,
) -> str:
    """Mix BGM + optional ambience + SFX events + optional ducked voice track."""
    total_n = max(1, int(duration * SR))
    mix = np.zeros((total_n, 2), dtype=np.float64)

    if bgm_style and bgm_style != "none":
        mix += synth_bgm(bgm_style, duration) * bgm_gain

    if ambience:
        amb = synth_sfx(ambience, duration=duration, seed=99) * ambience_gain
        mix[: min(total_n, len(amb))] += amb[:total_n]

    for idx, ev in enumerate(events or []):
        t0 = max(0.0, float(ev.get("t", 0.0)))
        sfx_name = str(ev.get("sfx", "whoosh"))
        gain = float(ev.get("gain", 0.65))
        pan = float(ev.get("pan", 0.0))
        clip = synth_sfx(sfx_name, seed=100 + idx * 13, pan=pan, duration=ev.get("duration")) * gain
        s = int(t0 * SR)
        k = min(len(clip), total_n - s)
        if k > 0:
            mix[s : s + k] += clip[:k]

    if voice_wav and os.path.exists(voice_wav):
        import subprocess, tempfile

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            norm_p = tf.name
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", voice_wav, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", norm_p],
                check=True,
            )
            with wave.open(norm_p, "rb") as wf:
                raw = wf.readframes(wf.getnframes())
            v = np.frombuffer(raw, dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768.0
            vlen = min(len(v), total_n)
            level = _moving_avg(np.max(np.abs(v[:vlen]), axis=1), int(0.12 * SR))
            duck = 1.0 - 0.62 * np.clip(_moving_avg((level > 0.015).astype(np.float64), int(0.22 * SR)) * 1.4, 0.0, 1.0)
            mix[:vlen] = mix[:vlen] * duck[:, None] + v[:vlen] * 0.96
        finally:
            if os.path.exists(norm_p):
                os.unlink(norm_p)

    peak = float(np.max(np.abs(mix)))
    if peak > 0.92:
        mix *= 0.88 / peak
    return write_wav_stereo(out_wav, mix)
