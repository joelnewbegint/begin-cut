# Beginner Tutorial — Your First Video in 2 Minutes

## 1. Check Your System
```bash
begin-cut doctor
```
Look for `[OK] ffmpeg`, `[OK] python_procedural`, and `[OK] pillow_harfbuzz_raqm` for Tamil shaping.

## 2. Create Your First Video
```bash
begin-cut create "Create a 12-second paper collage explainer about ocean currents" --duration 12 --mode ECO
```

## 3. Create a Tamil Mystery Video
```bash
begin-cut create "கடந்த இரவின் மர்மம் — 15 விநாடி தமிழ் த்ரில்லர்" --language ta --style dark-psychological-thriller --duration 15 --mode ECO
```

## 4. Open Begin Cut Studio in Your Browser
```bash
begin-cut studio
```
Open `http://127.0.0.1:8787` to browse all 30 example videos, drag the live Before/After editing comparison slider, preview 25 transitions & 20 effects, remix templates, and queue renders with live progress.

## 5. Edit Existing Footage (Non-Destructive)
```bash
begin-cut edit --input raw.mp4 --color-preset teal_and_orange --aspect 9:16 --out reel.mp4
```
Your original `raw.mp4` is never modified.
