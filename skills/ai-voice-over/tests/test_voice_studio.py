"""Comprehensive test suite for BEGIN CUT AI Voice Over Studio."""

from __future__ import annotations

import importlib
import os
import sys
import tempfile

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.join(ROOT, "skills") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "skills"))

engines = importlib.import_module("ai-voice-over.engines")
base = importlib.import_module("ai-voice-over.engines.base")
lang_det = importlib.import_module("ai-voice-over.language_detection")
pron = importlib.import_module("ai-voice-over.pronunciation")
presets = importlib.import_module("ai-voice-over.presets")
director = importlib.import_module("ai-voice-over.voice_director")
chars = importlib.import_module("ai-voice-over.character_voices")
audio_proc = importlib.import_module("ai-voice-over.audio_processing")
subs_mod = importlib.import_module("ai-voice-over.subtitles")
trans = importlib.import_module("ai-voice-over.translation")


def test_presets_count_and_disclosure():
    all_p = presets.list_presets()
    assert len(all_p) >= 30
    for p in all_p:
        assert "voice_id" in p and "rate" in p and "pitch" in p
        assert p["emotion_mode"] == "simulated_prosody"


def test_language_and_tanglish_detection():
    assert lang_det.detect_script_and_language("இரவு மணி பன்னிரண்டு")["language"] == "ta"
    assert lang_det.detect_script_and_language("आधी रात हो चुकी थी")["language"] == "hi"
    assert lang_det.detect_script_and_language("అర్ధరాత్రి అయింది")["language"] == "te"
    assert lang_det.detect_script_and_language("അർദ്ധരാത്രിയായി")["language"] == "ml"
    assert lang_det.detect_script_and_language("ಮಧ್ಯರಾತ್ರಿಯಾಯಿತು")["language"] == "kn"
    assert lang_det.detect_script_and_language("Vanakkam makkale intha oru marma kathai")["is_tanglish"] is True
    conv = pron.tanglish_to_tamil("Vanakkam makkale intha oru marma kathai")
    assert "வணக்கம்" in conv and "கதை" in conv
    verbal = pron.normalize_numbers_currency_dates("Price ₹500 on 2026-12-29 at 15%", language="ta")
    assert "ரூபாய்" in verbal and "சதவீதம்" in verbal


def test_paid_engine_blocked_without_permission():
    router = engines.VoiceEngineRouter()
    req = base.VoiceRequest(text="Hello", language="en", allow_paid=False)
    with pytest.raises(PermissionError):
        router.select_engine(req, preferred="elevenlabs")


def test_unsupported_language_never_silently_replaced():
    router = engines.VoiceEngineRouter()
    req = base.VoiceRequest(text="Test", language="zz_fake_lang", allow_paid=False)
    with pytest.raises(ValueError) as exc:
        router.select_engine(req)
    assert "Active alternatives" in str(exc.value)


def test_voice_director_and_character_consent():
    lines = ["இரவு மணி பன்னிரண்டு. அந்த அறையில் ஒரு நிழல் நகர்ந்தது.", "Finally the truth was revealed!"]
    dirs = director.direct_script(lines)
    assert dirs[0]["mood"] == "suspense"
    assert dirs[1]["mood"] == "climax"
    with pytest.raises(PermissionError):
        chars.save_character("UnauthorizedClone", {"voice_id": "x", "cloned": True, "consent_verified": False})


def test_speaker_parsing_and_authentic_subtitle_honesty():
    turns = chars.parse_dialogue_script("Narrator: Hello\nMeera: வணக்கம்!")
    assert len(turns) == 2 and turns[1][0] == "Meera"
    cues_fake = subs_mod.build_cues_from_schedule([{"start_s": 0, "end_s": 2, "text": "No real word ts", "words": [], "timestamps_authentic": False}])
    assert cues_fake[0]["words"] == [] and cues_fake[0]["timestamps_authentic"] is False


def test_live_edge_tts_tamil_english_and_mastering():
    router = engines.VoiceEngineRouter()
    with tempfile.TemporaryDirectory() as tmp:
        ta_wav = os.path.join(tmp, "ta.wav")
        res = router.synthesize(base.VoiceRequest(text="வணக்கம் நண்பர்களே.", language="ta", gender="male", output_path=ta_wav, output_format="wav", use_cache=False))
        assert os.path.exists(ta_wav) and res.duration_s > 0.3
        assert res.timestamps_authentic is True and len(res.words) >= 1

        master_wav = os.path.join(tmp, "ta_master.wav")
        m_info = audio_proc.master_voice_audio(ta_wav, master_wav, eq_profile="cinematic_deep", target_lufs=-14.0, true_peak=-1.0)
        assert os.path.exists(master_wav) and m_info["sample_rate"] == 48000
        assert abs(m_info["measured"].get("input_lufs", -99) - (-14.0)) < 3.5


def test_translation_honesty():
    r = trans.translate_text("இரவு", "ta", "en")
    assert r["translated"] is True
    unk = trans.translate_text("x" * 300, "en", "xx")
    assert unk["translated"] is False and unk["method"] == "unavailable"
