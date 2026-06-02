#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
VENV_DIR="${VENV_DIR:-$SKILL_DIR/.venv}"
PIP_INDEX_URL="${PIP_INDEX_URL:-https://pypi.org/simple}"

find_python() {
  local candidate
  for candidate in "${PYTHON:-}" python3.12 python3.11 python3.10 python3; do
    if [[ -n "$candidate" ]] && command -v "$candidate" >/dev/null 2>&1; then
      if "$candidate" -c 'import sys; raise SystemExit(0 if (3, 10) <= sys.version_info[:2] <= (3, 12) else 1)'; then
        printf '%s\n' "$candidate"
        return 0
      fi
    fi
  done
  return 1
}

PYTHON_BIN="$(find_python || true)"
if [[ -z "$PYTHON_BIN" ]]; then
  printf '%s\n' "Python 3.10, 3.11, or 3.12 is required." >&2
  exit 1
fi

printf 'Using %s\n' "$("$PYTHON_BIN" --version)"
printf 'Creating virtual environment at %s\n' "$VENV_DIR"
"$PYTHON_BIN" -m venv "$VENV_DIR"
"$VENV_DIR/bin/python" -m pip install --index-url "$PIP_INDEX_URL" --upgrade pip
"$VENV_DIR/bin/python" -m pip install --index-url "$PIP_INDEX_URL" "clip-interrogator==0.6.0"
"$VENV_DIR/bin/python" "$SCRIPT_DIR/interrogate.py" --check

printf '\nRuntime is ready. First inference will download model files.\n'
