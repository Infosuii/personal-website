#!/bin/bash
# fill.sh FOLDER [LAST]: odd frames are drawn at 60 a second's timing. RIFE makes the even ones, unless Blender drew them too.
# Leaves FOLDER-all/ (every frame) and FOLDER-weak.txt: how badly RIFE does there, worst first, judged by remaking frames we have.
set -e; cd "$(dirname "$0")/out"; f=$1; last=${2:-989}; R=$HOME/.local/opt/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-ubuntu; T=$(mktemp -d "$PWD/.fill.XXXX"); trap 'rm -rf "$T"' EXIT
# RIFE skips symbolic links, so these are hard links.
rife() { (cd "$R" && ./rife-ncnn-vulkan -i "$1" -o "$2" -m rife-v2.3 -j 4:4:6 >/dev/null 2>&1); }
mkdir -p "$T"/{odd,mid,a,b,ao,bo} "$f-all"; rm -f "$f-all"/*
n=0; for ((k = 1; k <= last; k += 2)); do s=$PWD/$f/$(printf %04d $k).png; [ -f "$s" ] || { echo "stops at $k"; break; }; n=$((n + 1)); ln "$s" "$T/odd/$(printf %08d $n).png"
  h=$(( (n - 1) / 2 + 1 )); [ $((n % 2)) = 1 ] && ln "$s" "$T/a/$(printf %08d $h).png" || ln "$s" "$T/b/$(printf %08d $h).png"; done
rife "$T/odd" "$T/mid"
for ((j = 1; j <= n; j++)); do ln "$T/odd/$(printf %08d $j).png" "$f-all/$(printf %04d $((2 * j - 1))).png"
  [ $j = $n ] && break; e=$(printf %04d $((2 * j))); if [ -f "$f/$e.png" ]; then ln "$PWD/$f/$e.png" "$f-all/$e.png"; else mv "$T/mid/$(printf %08d $((2 * j))).png" "$f-all/$e.png"; fi; done
[ -z "$NOWEAK" ] || exit 0
rife "$T/a" "$T/ao"; rife "$T/b" "$T/bo"
for ((j = 2; j < n; j++)); do d=$([ $((j % 2)) = 0 ] && echo ao || echo bo); echo "$j $(basename "$T")/odd/$(printf %08d $j).png $(basename "$T")/$d/$(printf %08d $((2 * (j / 2)))).png"; done |
  xargs -P 6 -L 1 bash -c 'echo "$((2 * $0 - 1)) $(magick compare -metric RMSE "$1" "$2" null: 2>&1 | sed "s/.*(\(.*\))/\1/")"' | sort -k2 -gr > "$f-weak.txt"
