# Troubleshooting Guide

- **Tamil text appears disconnected / broken boxes**: Run `begin-cut doctor` and confirm `pillow_harfbuzz_raqm` is `OK` and `Tamil Unicode Font` shows >= 1 font. On Ubuntu/Mint run `sudo apt install fonts-noto-core libraqm-dev`.
- **FFmpeg reports no `h264_nvenc`**: Completely normal on static FFmpeg builds without CUDA libraries. BEGIN CUT automatically falls back to `libx264` CPU encoding.
- **Render feels slow on CPU**: Use `--mode ECO` (720p, 24fps, `veryfast`) for previews, then render the final export in `BALANCED` or `CINEMATIC`.
- **Studio UI won't start**: Install optional backend dependencies (`pip install fastapi uvicorn pydantic websockets`).
- **Missing `PIL` inside `.venv`**: Recreate `.venv` with the system Python interpreter (`uv venv --python /usr/bin/python3 --system-site-packages .venv`) or run `pip install -r requirements.txt`.
