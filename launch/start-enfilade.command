#!/bin/sh
# Opens the enfilade interface with a Python that is already on this computer (macOS, Linux).
# Nothing is installed and nothing leaves this computer.
DIR="$(cd "$(dirname "$0")" && pwd)"
for PY in python3 "$HOME/ladybug_tools/python/bin/python3" /Applications/ladybug_tools/python/bin/python3 python; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
    exec "$PY" "$DIR/enfilade.pyz"
  fi
done
echo "No Python 3.9 or later was found on this computer. enfilade needs one and does not install anything itself."
echo "這台電腦上找不到 Python 3.9 以上的版本。enfilade 需要它，而且自己不會安裝任何東西。"
read -r _
