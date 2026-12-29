# Security Policy

- **No Private Credentials:** BEGIN CUT never stores, bundles, or requires private API keys inside the repository.
- **Local-First Privacy:** User audio, video, and scripts stay strictly local unless the user explicitly enables an optional external provider or online TTS.
- **Safe Subprocess Calls:** External FFmpeg/FFprobe calls use argument lists rather than shell interpolation.
- **Reporting:** Report security concerns privately via repository security advisories before public disclosure.
