#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BC_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PYTHON_BIN="python3"
if [ -x "${BC_ROOT}/.venv/bin/python" ]; then
  PYTHON_BIN="${BC_ROOT}/.venv/bin/python"
fi
echo "=== BEGIN CUT v1.0.0 Installer ==="
"$PYTHON_BIN" "${SCRIPT_DIR}/install.py" "$@"
"$PYTHON_BIN" "${BC_ROOT}/begin_cut.py" setup
