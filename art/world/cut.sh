#!/bin/bash
# cut.sh rest PLACE | flight FROM TO | home | beacons | first : finished frames to the clips the site plays. The frames nobody drew come from RIFE.
# A place's film: arrive 1 to 374, rest 374 to 823, leave 824 to 1199, sixty a second. The intro has its own folders.
set -e; cd "$(dirname "$0")"; W=$PWD; NEW=${NEW:-$W/out/web}; mkdir -p "$NEW"; R=$HOME/.local/opt/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-ubuntu; case $1 in flight|first) CRF=${CRF:-40};; *) CRF=${CRF:-36};; esac; PRE=${PRE:-5}
between() { # FOLDER FIRST LAST: every frame from FIRST to LAST in FOLDER-all. FIRST is odd, and so is the last one drawn.
  local f=$1 a=$2 b=$3 T k n=0; exec 7>"$f.lock"; flock 7; mkdir -p "$f-all"
  local miss=; for ((k = a; k <= b; k++)); do [ -s "$f-all/$(printf %04d $k).png" ] || { miss=1; break; }; done; [ -z "$miss" ] && return
  T=$(mktemp -d "$f-mid.XXXX"); mkdir "$T/odd" "$T/mid"
  for ((k = a; k <= b + 1; k += 2)); do [ -s "$f/$(printf %04d $k).png" ] || continue; n=$((n + 1)); ln "$f/$(printf %04d $k).png" "$T/odd/$(printf %08d $n).png"; done
  for try in 1 2 3 4 5 6 7 8; do       # it crashes when the films fill the card's memory, so it waits for room and tries again
    for ((k = 0; k < 60; k++)); do [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits)" -gt 2200 ] && break; sleep 2; done
    (cd "$R" && ./rife-ncnn-vulkan -i "$W/$T/odd" -o "$W/$T/mid" -m rife-v2.3 -j 3:2:4 > /dev/null 2>&1) || true
    [ "$(ls "$T/mid" | wc -l)" -ge $((n * 2 - 1)) ] && ! find "$T/mid" -size 0 | grep -q . && break; rm -f "$T/mid"/*; sleep 5
  done
  for ((k = a; k <= b; k++)); do local s="$f/$(printf %04d $k).png" d="$f-all/$(printf %04d $k).png"; [ -s "$d" ] && continue; if [ -s "$s" ]; then ln "$s" "$d"; else mv "$T/mid/$(printf %08d $((k - a + 1))).png" "$d"; fi; done; rm -rf "$T"; }
export SVT_LOG=1; AV=(-c:v libsvtav1 -preset "$PRE" -crf "$CRF" -g 60 -svtav1-params tune=0:film-grain=0 -pix_fmt yuv420p10le -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart); TO="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le"
go() { nice -n 8 ffmpeg -y -v error "$@"; }
one() { go -framerate 60 -start_number "$2" -i "$1/%04d.png" -frames:v "$3" -vf "$TO" "${AV[@]}" "$4"; }                       # FOLDER FIRST COUNT OUT
two() { local d=${FADE:-0.5}; go -framerate 60 -start_number "$2" -t "$(bc -l <<< "$3/60")" -i "$1/%04d.png" -framerate 60 -start_number "$5" -t "$(bc -l <<< "$6/60")" -i "$4/%04d.png" \
  -filter_complex "[0]format=gbrp[a];[1]format=gbrp[b];[a][b]xfade=transition=fade:duration=$d:offset=$(printf %.4f "$(bc -l <<< "$3/60-$d")"),$TO" "${AV[@]}" "$7"; }    # A FIRST COUNT, B FIRST COUNT, OUT
pic() { go -i "$1" -frames:v 1 -c:v libwebp -quality 88 "$2"; }
arrive() { between "crew/$1/film" 1 435; }; leave() { if [ "$1" = intro ]; then between crew/intro/film-leave 989 1367; else between "crew/$1/film" 823 1199; fi; }
case $1 in
  rest) between "crew/$2/film" 373 823; one "crew/$2/film-all" 374 450 "$NEW/$2.mp4"; pic "crew/$2/film-all/0374.png" "$NEW/$2.webp";;
  flight) leave "$2"; arrive "$3"; if [ "$2" = intro ]; then two crew/intro/film-leave-all 989 378 "crew/$3/film-all" 1 434 "$NEW/$2-$3.mp4"; else two "crew/$2/film-all" 824 376 "crew/$3/film-all" 1 434 "$NEW/$2-$3.mp4"; fi;;
  home) between crew/intro/film-home 91 631; one crew/intro/film-home-all 91 541 "$NEW/home.mp4"; pic crew/intro/film-home-all/0091.png "$NEW/home.webp";;
  beacons) between crew/intro/film-beacons 989 1589; between crew/intro/film-flight 929 989; for k in $(seq 929 988); do ln -f "crew/intro/film-flight-all/0$k.png" "crew/intro/film-beacons-all/0$k.png"; done; one crew/intro/film-beacons-all 929 661 "$NEW/beacons.mp4"; pic crew/intro/film-beacons-all/0947.png "$NEW/beacons.webp";;
  frames) between "crew/$2" "$3" "$4";;                                       # any stretch of a folder, such as more/film 1 201
  first) between crew/intro/film-flight 1 989; one crew/intro/film-flight-all 31 959 "$NEW/home-beacons.mp4";;
esac
ls -l "$NEW" | awk '{printf "%.1f MB %s\n", $5/1e6, $9}' | tail -n +2
