#!/bin/bash
# web.sh flight|home|beacons: finished frames to the clips the site plays. Even frames nobody drew come from RIFE.
set -e; cd "$(dirname "$0")/out"; C=$(cd ../../../src/film/clips && pwd); NEW=${NEW:-$PWD/web}; mkdir -p "$NEW"; R=$HOME/.local/opt/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-ubuntu
av1() { nice -n 5 ffmpeg -y -v error -framerate 60 -start_number "$2" -i "$1/%04d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le" -c:v libsvtav1 -preset 6 -crf "$4" -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart "$3"; }
between() { # FOLDER FIRST LAST: every frame into FOLDER-all
  local f=$1 a=$2 b=$3 T n=0 k; T=$(mktemp -d "$PWD/.loop.XXXX"); mkdir -p "$T/odd" "$T/mid" "$f-all"; rm -f "$f-all"/*
  for ((k = a; k <= b; k += 2)); do n=$((n + 1)); ln "$f/$(printf %04d $k).png" "$T/odd/$(printf %08d $n).png"; done
  (cd "$R" && ./rife-ncnn-vulkan -i "$T/odd" -o "$T/mid" -m rife-v2.3 -j 4:4:6 >/dev/null 2>&1)
  for ((k = a; k <= b; k++)); do local s="$f/$(printf %04d $k).png" d="$f-all/$(printf %04d $k).png"; if [ -f "$s" ]; then ln "$s" "$d"; else mv "$T/mid/$(printf %08d $((k - a + 1))).png" "$d"; fi; done; rm -rf "$T"; }
case $1 in
  flight) NOWEAK=1 ../fill.sh film-60; av1 film-60-all 31 "$NEW/home-beacons.mp4" 33;;
  home) between rest-home 91 631; av1 rest-home-all 91 "$NEW/home.mp4" 34; ffmpeg -y -v error -i rest-home-all/0091.png -q:v 90 "$NEW/home.webp";;
  beacons) between rest-beacons 989 1589; for k in $(seq 929 988); do ln "film-60-all/0$k.png" "rest-beacons-all/0$k.png"; done; av1 rest-beacons-all 929 "$NEW/beacons.mp4" 34; ffmpeg -y -v error -i rest-beacons-all/0947.png -q:v 90 "$NEW/beacons.webp";;
esac
ls -l "$NEW"
