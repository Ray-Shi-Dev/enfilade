#!/bin/sh
# Opens the enfilade interface with a Python that is already on this computer (macOS, Linux).
DIR="$(cd "$(dirname "$0")" && pwd)"
for PY in python3 "$HOME/ladybug_tools/python/bin/python3" python; do
  if command -v "$PY" >/dev/null 2>&1; then exec "$PY" "$DIR/enfilade.pyz"; fi
done
echo "No Python 3.9 or later was found. enfilade needs one."; read -r _
