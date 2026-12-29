#!/usr/bin/env python3
"""Generate BEGIN CUT AI Voice Over Studio sample library, dialogue demo,
before/after audio mastering demo, multilingual samples, and 30-second
narration-first Tamil thriller demonstration video.
"""

from __future__ import annotations

import importlib
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "skills"))

engines_mod = importlib.import_module("ai-voice-over.engines")
base_mod = importlib.import_module("ai-voice-over.engines.base")
presets_mod = importlib.import_module("ai-voice-over.presets")
audio_mod = importlib.import_module("ai-voice-over.audio_processing")
chars_mod = importlib.import_module("ai-voice-over.character_voices")
sync_mod = importlib.import_module("ai-voice-over.synchronization")
dub_mod = importlib.import_module("ai-voice-over.dubbing")
pron_mod = importlib.import_module("ai-voice-over.pronunciation")

SAMPLES_DIR = os.path.join(ROOT, "assets", "voices", "samples")
EXAMPLES_DIR = os.path.join(ROOT, "skills", "ai-voice-over", "examples")
os.makedirs(SAMPLES_DIR, exist_ok=True)
os.makedirs(EXAMPLES_DIR, exist_ok=True)

SAMPLE_TEXTS = {
    "ta": "இரவு மணி பன்னிரண்டு. அந்த அமைதியான அறையில் ஒரு ரகசியம் காத்திருந்தது.",
    "en": "Midnight arrived silently. Every hidden clue pointed toward one unforgettable truth.",
    "hi": "आधी रात हो चुकी थी। हर सुराग एक छिपे हुए सच की ओर इशारा कर रहा था।",
    "te": "అర్ధరాత్రి అయింది. ప్రతి ఆధారం దాగి ఉన్న నిజాన్ని చూపిస్తోంది.",
    "ml": "അർദ്ധരാത്രിയായി. ഓരോ തെളിവും മറഞ്ഞിരിക്കുന്ന സത്യത്തിലേക്ക് വിരൽ ചൂണ്ടി.",
    "kn": "ಮಧ್ಯರಾತ್ರಿಯಾಯಿತು. ಪ್ರತಿಯೊಂದು ಸುಳಿವು ಅಡಗಿರುವ ಸತ್ಯವನ್ನು ತೋರಿಸುತ್ತಿತ್ತು.",
    "bn": "মধ্যরাত হয়ে গেছে। প্রতিটি সূত্র একটি গোপন সত্যের দিকে ইঙ্গিত করছিল।",
    "mr": "मध्यरात्र झाली होती. प्रत्येक पुरावा एका दडलेल्या सत्याकडे बोट दाखवत होता.",
    "fr": "Minuit approchait. Un secret oublié attendait dans le silence.",
    "es": "Llegó la medianoche. Una verdad oculta esperaba en la sombra.",
    "ja": "真夜中が訪れた。静かな部屋に一つの秘密が隠されていた。",
}


def _gen_preset_sample(preset: Dict[str, Any]) -> Dict[str, Any]:
    router = engines_mod.VoiceEngineRouter()
    out_mp3 = os.path.join(SAMPLES_DIR, f"preset_{preset['num']:02d}_{preset['id']}.mp3")
    text = SAMPLE_TEXTS.get(preset["language"], SAMPLE_TEXTS["en"])
    if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 4096:
        return {"id": preset["id"], "name": preset["name"], "language": preset["language"], "file": os.path.relpath(out_mp3, ROOT), "cached": True}
    req = base_mod.VoiceRequest(
        text=text, language=preset["language"], voice_id=preset["voice_id"],
        gender=preset["gender"], rate=preset["rate"], pitch=preset["pitch"],
        volume=preset["volume"], emotion=preset["delivery"],
        output_path=out_mp3, output_format="mp3", sample_rate=48000,
    )
    res = router.synthesize(req)
    return {
        "id": preset["id"], "num": preset["num"], "name": preset["name"],
        "language": preset["language"], "voice_id": res.voice_id,
        "duration_s": res.duration_s, "emotion_mode": preset["emotion_mode"],
        "timestamps_authentic": res.timestamps_authentic,
        "word_count": len(res.words),
        "file": os.path.relpath(out_mp3, ROOT),
    }


def main() -> int:
    t0 = time.time()
    router = engines_mod.VoiceEngineRouter()
    manifest: Dict[str, Any] = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "preset_samples": [], "multilingual_samples": [], "examples": []}

    # 1. Generate sample audio clips for ALL 30 cinematic voice presets!
    presets = presets_mod.list_presets()
    print(f"Generating {len(presets)} voice preset samples...")
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(_gen_preset_sample, p) for p in presets]
        for f in as_completed(futs):
            r = f.result()
            manifest["preset_samples"].append(r)
            print(f"  [PRESET] {r['id']} -> {r['file']}")
    manifest["preset_samples"].sort(key=lambda x: x["file"])

    # 2. Tamil Male & Female + Multilingual showcase clips
    print("Generating multilingual voice samples (ta M/F, hi, te, ml, kn, bn, mr, fr, es, ja)...")
    multi_specs = [
        ("tamil_male", "ta", "male", SAMPLE_TEXTS["ta"]),
        ("tamil_female", "ta", "female", "காலம் கடந்தாலும் அன்பும் உண்மையும் ஒருபோதும் மறையாது."),
        ("hindi", "hi", "male", SAMPLE_TEXTS["hi"]),
        ("telugu", "te", "male", SAMPLE_TEXTS["te"]),
        ("malayalam", "ml", "female", SAMPLE_TEXTS["ml"]),
        ("kannada", "kn", "male", SAMPLE_TEXTS["kn"]),
        ("bengali", "bn", "female", SAMPLE_TEXTS["bn"]),
        ("marathi", "mr", "male", SAMPLE_TEXTS["mr"]),
        ("french", "fr", "female", SAMPLE_TEXTS["fr"]),
        ("spanish", "es", "male", SAMPLE_TEXTS["es"]),
        ("japanese", "ja", "female", SAMPLE_TEXTS["ja"]),
    ]
    for slug, lang, gender, txt in multi_specs:
        out_p = os.path.join(SAMPLES_DIR, f"lang_{slug}.mp3")
        res = router.synthesize(base_mod.VoiceRequest(text=txt, language=lang, gender=gender, output_path=out_p, output_format="mp3"))
        manifest["multilingual_samples"].append({"id": slug, "language": lang, "gender": gender, "voice_id": res.voice_id, "duration_s": res.duration_s, "file": os.path.relpath(out_p, ROOT)})
        print(f"  [LANG] {slug} ({res.voice_id}) -> {res.duration_s}s")

    # 3. Before / After audio mastering demo (-14 LUFS, -1.0 dBTP, EQ, de-ess, compression)
    raw_vo = os.path.join(SAMPLES_DIR, "before_after_raw.wav")
    master_vo = os.path.join(SAMPLES_DIR, "before_after_mastered.wav")
    router.synthesize(base_mod.VoiceRequest(text=SAMPLE_TEXTS["en"], language="en", gender="male", output_path=raw_vo, output_format="wav"))
    before_stats = audio_mod.measure_loudness(raw_vo)
    after_info = audio_mod.master_voice_audio(raw_vo, master_vo, eq_profile="cinematic_deep", deess=True, target_lufs=-14.0, true_peak=-1.0)
    manifest["audio_before_after"] = {"raw": os.path.relpath(raw_vo, ROOT), "before": before_stats, "mastered": os.path.relpath(master_vo, ROOT), "after": after_info["measured"]}
    print(f"[MASTER] before={before_stats.get('input_lufs')} LUFS -> after={after_info['measured'].get('input_lufs')} LUFS")

    # 4. Multi-character dialogue demo (Tamil Narrator + Female Meera + Investigator)
    conv_script = (
        "Narrator: இரவு மணி பன்னிரண்டு. அந்த அறையில் ஒரு நிழல் நகர்ந்தது.\n"
        "Meera: யார் அங்கே? அந்த கடிதத்தை ஏன் மறைத்தீர்கள்?\n"
        "Narrator: பதிலாக ஒரு பழைய கடிகாரம் மட்டும் ஓடிக்கொண்டிருந்தது."
    )
    conv_dir = os.path.join(ROOT, "output", "dialogues", "demo_conversation")
    conv_res = chars_mod.synthesize_dialogue(conv_script, conv_dir, router=router)
    conv_joined = audio_mod.concat_tracks_with_pauses(conv_res["tracks"], os.path.join(conv_dir, "conversation_full.wav"))
    manifest["dialogue_demo"] = {"speakers": conv_res["speaker_count"], "duration_s": conv_joined["total_duration_s"], "wav": os.path.relpath(conv_joined["output"], ROOT), "tracks": len(conv_res["tracks"])}
    print(f"[DIALOGUE] {conv_res['speaker_count']} speakers, {conv_joined['total_duration_s']}s")

    # 5. Tanglish -> Spoken Tamil conversion test & voice synthesis
    tanglish_src = "Vanakkam makkale, intha iravu oru marma kathai solla pogiren!"
    tamil_conv = pron_mod.tanglish_to_tamil(tanglish_src)
    tan_wav = os.path.join(SAMPLES_DIR, "tanglish_converted_tamil.mp3")
    router.synthesize(base_mod.VoiceRequest(text=tamil_conv, language="ta", gender="male", output_path=tan_wav, output_format="mp3"))
    manifest["tanglish_demo"] = {"source": tanglish_src, "converted": tamil_conv, "file": os.path.relpath(tan_wav, ROOT)}
    print(f"[TANGLISH] {tanglish_src} -> {tamil_conv}")

    # 6. Full 30-SECOND VOICE-SYNCHRONIZED TAMIL THRILLER DEMO VIDEO (narration-first + BGM ducking + -14 LUFS + real WordBoundary subs!)
    thriller_lines = [
        "இரவு மணி பன்னிரண்டு. அந்த பழைய ரயில் நிலையத்தில் மழை பெய்து கொண்டிருந்தது.",
        "நான்காவது நடைமேடையில் யாரும் இல்லை. ஒரு பழைய தோல் பை மட்டும் அங்கே கிடந்தது.",
        "அதைத் திறந்தபோது உள்ளே இருந்த கடிதத்தில் ஒரு ரகசியப் பெயர் எழுதப்பட்டிருந்தது.",
        "பல ஆண்டுகளுக்கு முன் மறைந்த உண்மை இப்போது மீண்டும் உயிர்பெறத் தொடங்கியது.",
        "அடுத்த நொடி தூரத்தில் ரயில் விளக்கு ஒளிர்ந்தது. ஆனால் வந்தது ரயில் அல்ல.",
        "இருள் விலகும் முன் இந்த மர்மத்தின் முடிவு உங்கள் கண்முன்னே தெரியப்போகிறது.",
    ]
    demo30_mp4 = os.path.join(ROOT, "output", "rendered", "demo_30s_tamil_thriller_voiced.mp4")
    demo30_work = os.path.join(ROOT, "output", "previews", "demo_30s_tamil_thriller")
    d30 = sync_mod.generate_narration_first_video(
        lines=thriller_lines, out_mp4=demo30_mp4, work_dir=demo30_work,
        title="கடந்த இரவின் மர்மம் — Voice Synced Demo",
        style_id="dark-psychological-thriller", language="ta", gender="male",
        preferred_mood="suspense", width=1280, height=720, fps=20,
        effects=["rain", "cinematic_black_bars"],
    )
    manifest["examples"].append({"id": "tamil-thriller-30s-voiced", "video": os.path.relpath(demo30_mp4, ROOT), "duration_s": d30["total_duration_s"], "voice_id": d30["voice_id"], "qa_passed": d30["qa"]["passed"], "subtitles": d30["subtitles"]["srt"], "authentic_timestamps": d30["all_word_timestamps_authentic"]})
    print(f"[VIDEO 30s] Tamil Thriller -> {d30['total_duration_s']}s, QA={d30['qa']['passed']}, authentic_word_ts={d30['all_word_timestamps_authentic']}")

    # 7. Additional short voiced showcase examples (English Trailer, Hindi Commercial, Tamil Emotional, Multilingual Explainer, Collage Doc, Kinetic Typography)
    short_demos = [
        ("english-cinematic-trailer", "deep-cinematic-trailer", "en", "male", ["In a world ruled by silence.", "One voice awakens every story.", "BEGIN CUT. Create without limits."]),
        ("hindi-commercial-ad", "product-commercial", "hi", "male", ["तेज़, सटीक और पूरी तरह लोकल।", "बिगिन कट के साथ हर कहानी बने सिनेमा।"]),
        ("tamil-emotional-story", "dream-sequence", "ta", "female", ["மழை மாலையில் பழைய புத்தகம் திறந்தது.", "காலம் கடந்தாலும் அன்பு என்றும் மறையாது."]),
        ("collage-documentary-voiced", "paper-collage", "en", "male", ["History hides in torn paper margins.", "Every map line reveals a forgotten journey."]),
    ]
    for slug, style_id, lang, gender, lns in short_demos:
        out_m = os.path.join(ROOT, "output", "rendered", f"{slug}.mp4")
        wd = os.path.join(ROOT, "output", "previews", slug)
        r = sync_mod.generate_narration_first_video(lines=lns, out_mp4=out_m, work_dir=wd, title=slug.replace("-", " ").title(), style_id=style_id, language=lang, gender=gender, width=1280, height=720, fps=20)
        manifest["examples"].append({"id": slug, "video": os.path.relpath(out_m, ROOT), "duration_s": r["total_duration_s"], "voice_id": r["voice_id"], "qa_passed": r["qa"]["passed"], "subtitles": r["subtitles"]["srt"], "authentic_timestamps": r["all_word_timestamps_authentic"]})
        print(f"[VIDEO] {slug} -> {r['total_duration_s']}s, QA={r['qa']['passed']}")

    # Save index manifest
    idx_p = os.path.join(SAMPLES_DIR, "voice_library_index.json")
    with open(idx_p, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    print(f"[DONE] Complete AI Voice Over Studio library built in {time.time() - t0:.1f}s -> {idx_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
