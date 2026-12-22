#!/bin/bash
# Draws what is still missing, one Blender after another. World.py skips frames that exist, so this can be stopped and started.
cd "$(dirname "$0")"
draw() { local dir=$1 a=$2 b=$3 step=$4; shift 4; for try in 1 2 3 4; do [ -f "out/$dir/$(printf %04d "$b").png" ] && return; echo "== $dir $a-$b try $try"; ./r.sh film "$a" "$b" --step "$step" --fps 60 --w 1600 --s 32 --out "out/$dir" "$@"; sleep 3; done; }
for job in "$@"; do case $job in
  film) draw film-60 825 989 1;;
  home) draw rest-home 91 631 2 --rest home;;
  beacons) draw rest-beacons 989 1589 2 --rest beacons;;
esac; done
