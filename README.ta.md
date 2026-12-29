# BEGIN CUT (பிகின் கட்) — தமிழ் வழிகாட்டி

> **ஒரே திறன். ஒவ்வொரு கதையும். எல்லையில்லா படைப்பாற்றல்.**

**உருவாக்கியவர்:** Joel New Begin T · **பதிப்பு:** 1.0.0 · **அனுமதி:** MIT

## BEGIN CUT என்றால் என்ன?

BEGIN CUT என்பது உங்கள் கணினியிலேயே (Local-first, **\$0 API செலவு**) வீடியோ உருவாக்கவும் எடிட் செய்யவும் உதவும் **ஒரே மாஸ்டர் AI திறன் (Master Skill)** ஆகும்.

நீங்கள் தமிழ், ஆங்கிலம் அல்லது தங்கிலீஷ் மொழியில் உங்களுக்குத் தேவையான வீடியோவை விவரித்தால் போதும் — BEGIN CUT தானாகவே:
- கதையின் மொழி, வகை, பாணி மற்றும் கணினி திறனைக் கண்டறியும்.
- காட்சித் திட்டம் (storyboard), `timeline.json`, கதாபாத்திர வழிகாட்டி ஆகியவற்றை உருவாக்கும்.
- **HarfBuzz/raqm** மூலம் தமிழ் எழுத்துக்களும் உயிர்மெய் குறியீடுகளும் (`கொ`, `கோ`, `க்ஷ`, `ஸ்ரீ`) உடையாமல் தெளிவான தமிழ் டைப்போகிராபி மற்றும் துணை எழுத்துக்களை (`.srt`, `.ass`, `.vtt`) அமைக்கும்.
- 48kHz ஒலி விளைவுகள் மற்றும் பின்னணி இசையை உருவாக்கும்.
- FFprobe மூலம் தரச் சோதனை (QA) செய்து playable MP4 வீடியோவை வழங்கும்.

## நிறுவுதல்

```bash
bash installers/install.sh
begin-cut doctor
```

## பயன்படுத்தும் முறை

```bash
begin-cut create "கடந்த இரவின் மர்மம் — 15 விநாடி தமிழ் த்ரில்லர் கதை" --language ta --duration 15
begin-cut edit --input video.mp4 --color-preset cool_thriller --aspect 9:16
begin-cut examples
begin-cut remix example-001 --language ta
begin-cut studio
```

## சிறப்பு அம்சங்கள்
- 40 காட்சிப் பாணிகள் (Paper collage, Torn newspaper, Stickman, 3D Isometric, Shadow puppetry, Traditional Tamil artwork...)
- 25 மாற்ற விளைவுகள் (Transitions) மற்றும் 20 காட்சி விளைவுகள் (Rain, Fog, Golden particles...)
- 19 சினிமா கேமரா அசைவுகள் மற்றும் 10 வண்ணத் தரப்படுத்தல் (Color grading) presets
- முழுமையாகத் தமிழ், ஆங்கிலம், தங்கிலீஷ், இந்தி, தெலுங்கு, மலையாளம், கன்னடம் ஆதரவு.

அனைத்து உரிம விவரங்களும் `THIRD_PARTY_NOTICES.md` மற்றும் `SOURCE_MANIFEST.json` கோப்புகளில் பதிவு செய்யப்பட்டுள்ளன.

## AI குரல் ஸ்டுடியோ (AI Voice Over Studio)
- **Edge TTS (இலவசம் — ₹0):** 309 குரல்கள், 142 மொழிகள்; 8 தமிழ் வட்டாரக் குரல்கள் (`ta-IN`, `ta-LK`, `ta-MY`, `ta-SG`) மற்றும் உண்மையான சொல்-அளவிலான (`WordBoundary`) நேரக்குறியீடுகள்.
- **Indic Parler-TTS & Indic-TTS:** விருப்பத்தேர்வு உள்ளூர் இந்திய மொழி மாதிரிகள் (பஞ்சாபி, அசாமிய, ஒடியா, சமஸ்கிருதம் உட்பட).
- **ElevenLabs:** அனுமதி மற்றும் API விசை இருந்தால் மட்டுமே இயங்கும் கட்டண விருப்பத்தேர்வு.
- 30 சினிமா குரல் Presets, AI Voice Director, Tanglish → தமிழ் மாற்றம், பல கதாபாத்திர உரையாடல், `-14 LUFS` ஆடியோ மாஸ்டரிங் மற்றும் பன்மொழி டப்பிங்.

```bash
begin-cut voice presets
begin-cut voice speak "கடந்த இரவின் மர்மம்" --preset dark-psychological-thriller
begin-cut voice tanglish "Vanakkam makkale intha oru marma kathai"
begin-cut voice sync --script story.txt --style dark-psychological-thriller --out out.mp4
```
