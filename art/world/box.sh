#!/bin/bash
# box.sh DIR SCRIPT ARGS...: runs a Blender script from DIR in a box that can read Blender and the workshop, can write only DIR, and has no network.
W="$(cd "$(dirname "$0")" && pwd)"; P="$(cd "$W/../.." && pwd)/public/work"; d="$(cd "$1" && pwd)"; s="$2"; shift 2
L="${LOCK:-/tmp/claude-1000/blender.lock}"; O="/var/tmp/OptixCache_$USER"; touch "$L"; mkdir -p "$O"
ONE="${ONE:-/tmp/claude-1000/one.lock}"; touch "$ONE"       # one preview at a time; a film has its own lock, so previews can go on beside it
exec flock "$ONE" systemd-run --user --scope --quiet -p MemoryMax="${CAP:-9}G" -p MemorySwapMax=1G nice -n 10 choom -n 900 -- \
  bwrap --unshare-all --die-with-parent --new-session --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/bin /sbin --symlink usr/lib /lib --symlink usr/lib /lib64 \
    --ro-bind /etc /etc --ro-bind /sys /sys --proc /proc --dev /dev --dev-bind /dev/nvidia0 /dev/nvidia0 --dev-bind /dev/nvidiactl /dev/nvidiactl \
    --dev-bind /dev/nvidia-uvm /dev/nvidia-uvm --dev-bind /dev/nvidia-uvm-tools /dev/nvidia-uvm-tools --tmpfs /tmp --tmpfs /home --tmpfs /var --bind "$O" "$O" \
    --ro-bind "$HOME/.local/opt" "$HOME/.local/opt" --ro-bind "$W" "$W" --ro-bind "$P" "$P" --bind "$d" "$d" --ro-bind "$L" "$L" --chdir "$d" \
    --setenv FORGE "$W" --setenv SHOP "$d" --setenv GPU_LOCK "$L" --setenv PATH "$(dirname "$(readlink -f "$HOME/.local/bin/blender")"):/usr/bin" \
    timeout "${LIMIT:-900}" blender -b --factory-startup ${BL:-} --python-exit-code 1 -P "$s" -- "$@"
