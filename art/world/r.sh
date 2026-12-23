#!/bin/sh
# One Blender at a time, in its own box: past the limit only this render dies, never the desktop.
cd "$(dirname "$0")"; script=world.py; case "$1" in *.py) script=$1; shift;; esac
[ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt "$(( ${CAP:-10} + 3 ))" ] && { echo "Not enough free memory to start"; free -m; exit 1; }
flock -n /tmp/claude-1000/blender.lock systemd-run --user --scope --quiet -p MemoryMax=${CAP:-10}G -p MemorySwapMax=0 nice -n 10 \
  blender -b --factory-startup -P $script -- "$@" 2>&1 | grep -v "^00:\|^Blender\|^$\|Saved\|Fra:\|use_nodes\|^ *Time"
