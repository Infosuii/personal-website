#!/bin/bash
# cut.sh rest PLACE | flight FROM TO | home | beacons | first : finished frames to the clips the site plays. The frames nobody drew come from RIFE.
# A place has three films: way-in (its last frame is the resting place), film (373 to 823: at rest) and way-out (its first frame is the resting place). The intro has its own folders.
# Every clip is made twice: NEW/full/NAME.0, .1 ... is all but indistinguishable from the frames, cut into parts a host will take (under 25 MB each); NEW/NAME.mp4 is the light copy.
set -e; cd "$(dirname "$0")"; W=$PWD; NEW=${NEW:-$W/out/web}; mkdir -p "$NEW/full"; R=$HOME/.local/opt/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-ubuntu; FULL=${FULL:-31}; CRF=${CRF:-37}; PRE=${PRE:-4}; LW=${LW:-1920}
between() { # FOLDER FIRST LAST: every frame from FIRST to LAST in FOLDER-all. FIRST is odd, and so is the last one drawn.
  local f=$1 a=$2 b=$3 T k n=0 s o; exec 7>"$f.lock"; flock 7; mkdir -p "$f-all"
  local miss=; for ((k = a; k <= b; k++)); do [ -s "$f-all/$(printf %04d $k).png" ] || { miss=1; break; }; done; [ -z "$miss" ] && return
  # forty drawn frames at a time: at this size a whole flight of in-between frames would not fit on the disk twice
  for ((s = a; s < b; s += 80)); do
    T=$(mktemp -d "$f-mid.XXXX"); mkdir "$T/odd" "$T/mid"; n=0
    for ((k = s; k <= s + 80 && k <= b + 1; k += 2)); do [ -s "$f/$(printf %04d $k).png" ] || continue; n=$((n + 1)); ln "$f/$(printf %04d $k).png" "$T/odd/$(printf %08d $n).png"; done
    if [ $n -gt 1 ]; then
      while [ -e out/here ] && [ $(($(date +%s) - $(stat -c %Y out/here))) -lt 20 ]; do sleep 2; done       # somebody is looking at the page
      for try in 1 2 3 4 5 6 7 8; do       # it crashes when the films fill the card's memory, so it waits for room and tries again
        for ((k = 0; k < 90; k++)); do [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits)" -gt "${ROOM:-3900}" ] && break; sleep 2; done
        (cd "$R" && ./rife-ncnn-vulkan -i "$W/$T/odd" -o "$W/$T/mid" -m rife-v2.3 -j "${THREADS:-4:1:8}" > /dev/null 2>&1) || true
        [ "$(ls "$T/mid" | wc -l)" -ge $((n * 2 - 1)) ] && ! find "$T/mid" -size 0 | grep -q . && break; rm -f "$T/mid"/*; sleep 5
      done; fi
    for ((k = s; k <= s + 80 && k <= b; k++)); do local p="$f/$(printf %04d $k).png" d="$f-all/$(printf %04d $k).png"; [ -s "$d" ] && continue; if [ -s "$p" ]; then ln "$p" "$d"; else mv "$T/mid/$(printf %08d $((k - s + 1))).png" "$d"; fi; done; rm -rf "$T"
  done; }
export SVT_LOG=1; INFO=(-pix_fmt yuv420p10le -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart); TO="out_color_matrix=bt709:out_range=tv,format=yuv420p10le"
LABEL=(-bsf:v av1_metadata=color_primaries=1:transfer_characteristics=1:matrix_coefficients=1)      # or Chrome takes the wrong colours
good=("${LABEL[@]}" -c:v libsvtav1 -preset "$PRE" -crf "$FULL" -g 60 -svtav1-params tune=0:film-grain=0:enable-variance-boost=1 "${INFO[@]}"); light=("${LABEL[@]}" -c:v libsvtav1 -preset "$PRE" -crf "$CRF" -g 60 -svtav1-params tune=0:film-grain=0:enable-variance-boost=1 "${INFO[@]}")
go() { nice -n 8 ffmpeg -y -v error "$@"; }
# A host takes files up to 25 MB. A light copy over that is made again from the full one, a little rougher each time, until it fits.
fit() { local q=$((CRF + 7)) rough=("${light[@]}"); while [ "$(stat -c %s "$NEW/$1.mp4")" -gt 24500000 ] && [ $q -le 60 ]; do rough[7]=$q; go -i "$2" -vf "scale=$LW:-2:flags=lanczos,format=yuv420p10le" "${rough[@]}" "$NEW/$1.new.mp4"; mv "$NEW/$1.new.mp4" "$NEW/$1.mp4"; q=$((q + 3)); done; }          # NAME FULL-COPY
parts() { rm -f "$NEW/full/$1".[0-9]; split -b 24000000 -d -a 1 "$2" "$NEW/full/$1."; rm "$2"; }          # NAME FILE
# For scrolling, a flight is packed in short closed groups of frames, so that the page can unpack it from anywhere and run it both ways (src/film/unwind.ts): WOUND=1 cut.sh flight FROM TO.
# The graphics card packs it. On these films it does so as well as the processor and in a fraction of the time: at QP 60 Cysense's rain is 43.2 dB from the drawn frames, where the clip with long groups was 40.9.
wind() { local d=$W/out/wound n="out_color_matrix=bt709:out_range=tv,format=p010le" c=(-c:v av1_nvenc -preset p7 -tune hq -rc constqp -g 16 -bf 7 -b_ref_mode each -strict_gop 1 -no-scenecut 1 -forced-idr 1 "${INFO[@]:2:8}" "${LABEL[@]}"); mkdir -p "$d"
  go -threads 4 -framerate 60 -start_number "$2" -i "$1/%04d.png" -filter_complex "[0]split[a][b];[a]scale=$n[f];[b]scale=$LW:-2:flags=lanczos:$n[l]" \
    -map "[f]" -frames:v "$3" "${c[@]}" -qp "${QP:-60}" -f ivf "$d/$4.full.new" -map "[l]" -frames:v "$3" "${c[@]}" -qp "${LQP:-115}" -f ivf "$d/$4.light.new"; mv "$d/$4.light.new" "$d/$4.light"; mv "$d/$4.full.new" "$d/$4.full"; }                       # FOLDER FIRST COUNT NAME
one() { [ -z "$WOUND" ] || { wind "$@"; return; }; local t; t=$(mktemp "$NEW/full/$4.XXXX.mp4"); go -framerate 60 -start_number "$2" -i "$1/%04d.png" -filter_complex "[0]split[a][b];[a]scale=$TO[f];[b]scale=$LW:-2:flags=lanczos:$TO[l]" -map "[f]" -frames:v "$3" "${good[@]}" "$t" -map "[l]" -frames:v "$3" "${light[@]}" "$NEW/$4.mp4"; fit "$4" "$t"; parts "$4" "$t"; }                       # FOLDER FIRST COUNT NAME
# A flight is the first place's way out, the join (joins.py paints it, from out/joins.json) and the second place's way in with its first second of rest, all as one row of numbered links.
flight() { # FROM TO NAME
  local a=$1 b=$2 d=out/cut/$1-$2 long at start na nb k n=0; python=$HOME/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13; $python glide.py > /dev/null; read -r long at start na nb < <($python -c "import json; j = json.load(open('out/joins.json'))['$a-$b']; print(j['long'], j['a'], j['b'], j['out'], j['in'])")
  leave "$a"; arrive "$b"; rm -rf "$d"; mkdir -p "$d/film" "out/joins/$a-$b"; local miss=; for ((k = 1; k <= long; k++)); do [ -s "out/joins/$a-$b/$(printf %04d $k).png" ] || miss=1; done
  [ -z "$miss" ] || $python joins.py "$a" "$b" "$FROM" $((FIRST + na - 1)) "crew/$b/into" "out/joins/$a-$b" --jobs "${JOBS:-3}"
  put() { n=$((n + 1)); ln "$1" "$d/film/$(printf %04d $n).png"; }
  for ((k = 0; k < na - at; k++)); do put "$FROM/$(printf %04d $((FIRST + k))).png"; done; for ((k = 1; k <= long; k++)); do put "out/joins/$a-$b/$(printf %04d $k).png"; done; for ((k = long - start + 1; k <= IN; k++)); do put "crew/$b/into/$(printf %04d $k).png"; done
  one "$d/film" 1 $n "$3"; rm -rf "$d" "crew/$b/into"; echo "$3: $n frames"; }
pic() { go -i "$1" -frames:v 1 -c:v libwebp -quality 92 "$2"; }
long() { ~/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13 -c "import glide; print(len(glide.ways('$1')['$2']))"; }                                     # how many frames a way has
arrive() { local n; n=$(long "$1" in); between "crew/$1/way-in" 1 "$n"; between "crew/$1/film" 373 435; rm -rf "crew/$1/into"; mkdir "crew/$1/into"; for ((k = 1; k <= n; k++)); do ln "crew/$1/way-in-all/$(printf %04d $k).png" "crew/$1/into/$(printf %04d $k).png"; done; for ((k = 375; k <= 434; k++)); do ln "crew/$1/film-all/$(printf %04d $k).png" "crew/$1/into/$(printf %04d $((n + k - 374))).png"; done; IN=$((n + 60)); }
leave() { if [ "$1" = intro ]; then between crew/intro/film-leave 989 1367; OUT=378 FIRST=989 FROM=crew/intro/film-leave-all; else OUT=$(long "$1" out) FIRST=1 FROM="crew/$1/way-out-all"; between "crew/$1/way-out" 1 "$OUT"; fi; }
case $1 in
  rest) between "crew/$2/film" 373 823; one "crew/$2/film-all" 374 450 "$2"; pic "crew/$2/film-all/0374.png" "$NEW/$2.webp";;
  flight) flight "$2" "$3" "$2-$3";;
  home) between crew/intro/film-home 91 631; one crew/intro/film-home-all 91 541 home; pic crew/intro/film-home-all/0091.png "$NEW/home.webp";;
  beacons) between crew/intro/film-beacons 989 1589; between crew/intro/film-flight 929 989; for k in $(seq 929 988); do ln -f "crew/intro/film-flight-all/0$k.png" "crew/intro/film-beacons-all/0$k.png"; done; one crew/intro/film-beacons-all 929 661 beacons; pic crew/intro/film-beacons-all/0947.png "$NEW/beacons.webp";;
  guess) . ./whole.sh; grep -hv '^#\|^end\|--step 1' films.txt films2.txt | while read -r r a b _ out _; do { [ -n "$r" ] && [ ! -e "crew/$r/${out:-film}.cut" ] && whole "$r" "${out:-film}" "$a" "$b" && between "crew/$r/${out:-film}" "$a" "$b"; } < /dev/null || true; done; exit 0;;       # the frames in between for every film that is finished. A film whose clips are cut has FOLDER.cut beside it once its frames in between were cleared away: they'd only be made again
  frames) between "crew/$2" "$3" "$4";;                                       # any stretch of a folder, such as more/film 1 201
  first) between crew/intro/film-flight 1 989; one crew/intro/film-flight-all 31 959 home-beacons;;
esac
ls -l "$NEW" "$NEW/full" | awk 'NF > 8 {printf "%.1f MB %s\n", $5/1e6, $9}'
