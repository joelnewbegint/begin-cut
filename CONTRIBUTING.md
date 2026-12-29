# Contributing to BEGIN CUT

Thank you for contributing to BEGIN CUT!

1. Fork the repository and create a feature branch.
2. Keep third-party license compliance strict: never add code or media without an explicit redistributable license recorded in `SOURCE_MANIFEST.json` and `THIRD_PARTY_NOTICES.md`.
3. Never commit secrets, API keys, or copyrighted footage.
4. Preserve Tamil grapheme-cluster safety (`modules.typography.engine.split_graphemes`) when adding typography or subtitle animations.
5. Run `pytest -q` and `python3 begin_cut.py doctor` before opening a pull request.
