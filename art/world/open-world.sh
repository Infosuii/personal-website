#!/bin/bash
# open-world.sh [PLACE]: opens Blender at one place of the world (Jane Avenue if none is named) with the World tab ready.
cd "$(dirname "$0")" || exit 1; f="$PWD/shores/${1:-jane}.blend"; [ -s "$f" ] || { echo "not built yet: $1"; exit 1; }
exec systemd-run --user --collect --unit="blender-world" -p MemoryMax=16G -p MemorySwapMax=4G --setenv=PYTHONUNBUFFERED=1 --setenv=DISPLAY="$DISPLAY" \
  --setenv=WAYLAND_DISPLAY="$WAYLAND_DISPLAY" --setenv=XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" "$HOME/.local/bin/blender" "$f" --python "$PWD/open_world.py"
