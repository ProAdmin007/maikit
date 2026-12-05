# shellcheck shell=bash
# Shared helpers for maikit entry points. Sourced by the scripts next to it.

maikit_python() {
  local candidate
  for candidate in "${MAIKIT_PYTHON:-}" python3 python; do
    [ -n "$candidate" ] || continue
    if command -v "$candidate" >/dev/null 2>&1 &&
      "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  {
    echo "maikit: Python 3.11 or newer is required but was not found."
    echo "  Fix: install Python 3.11+ and put 'python3' or 'python' on PATH,"
    echo "       or set MAIKIT_PYTHON to the interpreter to use."
  } >&2
  return 1
}

maikit_exec() {
  local here py
  here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  py="$(maikit_python)"
  exec "$py" "$here/lib/maikit_cli.py" "$@"
}
