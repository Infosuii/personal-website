#!/bin/bash
# draft-cut.sh FROM TO: a quick film of one flight out of the draft frames, with its transition -> out/web/FROM-TO.draft.mp4, eight times as many frames by RIFE.  draft-cut.sh in|out PLACE: one half alone
set -e; cd "$(dirname "$0")"; W=$PWD; R=$HOME/.local/opt/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-ubuntu; P=$HOME/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13; mkdir -p out/draft out/web; T=$(mktemp -d out/draft/cut.XXXX); a=$1; b=$2; code=(-c:v libx264 -preset fast -crf 19 -g 30 -movflags +faststart)
four() { # FOLDER OUT LENGTH: 1, 9, 17 ... become 1, 2, 3, 4 ... LENGTH, where the last drawn frame stands in for the few after it
  mkdir -p "$T/$2-0" "$T/$2-1" "$T/$2-2" "$T/$2-3" "$T/$2"; local n=0 k=0 f; for f in $(ls "$1" | grep -E '^[0-9]+\.png$' | sort -n); do n=$((n + 1)); ln "$1/$f" "$T/$2-0/$(printf %08d $n).png"; done
  for s in 0 1 2; do for try in 1 2 3 4 5; do (cd "$R" && ./rife-ncnn-vulkan -i "$W/$T/$2-$s" -o "$W/$T/$2-$((s + 1))" -m rife-v2.3 -j 3:2:4 > /dev/null 2>&1) || true; [ "$(ls "$T/$2-$((s + 1))" | wc -l)" -ge $(( $(ls "$T/$2-$s" | wc -l) * 2 - 1 )) ] && break; sleep 3; done; done
  N=$((n * 8 - 7)); for ((k = 1; k <= N; k++)); do mv "$T/$2-3/$(printf %08d $k).png" "$T/$2/$(printf %04d $k).png"; done; rm -rf "$T/$2"-?
  [ $N -ge $(($3 - 7)) ] || echo "$1 is not finished: $N of $3 frames"; for ((k = N + 1; k <= $3; k++)); do ln "$T/$2/$(printf %04d $N).png" "$T/$2/$(printf %04d $k).png"; done; N=$3; }
length() { $P -c "import glide; print(len(glide.ways('$1')['$2']))"; }
if [ $a = in ] || [ $a = out ]; then
  four crew/$b/draft-$a B "$(length $b $a)"; ffmpeg -y -v error -framerate 60 -i "$T/B/%04d.png" -vf "scale=${OW:-1280}:-2:flags=lanczos,format=yuv420p" "${code[@]}" "out/web/$b-$a.draft.mp4"; rm -rf "$T"; ls -la "out/web/$b-$a.draft.mp4" | cut -c20-; exit; fi
read -r LONG A_ B_ NA NB < <($P -c "import json; j = json.load(open('out/joins.json'))['$a-$b']; print(j['long'], j['a'], j['b'], j['out'], j['in'])")
if [ $a = intro ]; then four crew/intro/draft-leave A $NA; else four crew/$a/draft-out A $NA; fi; four crew/$b/draft-in B $NB
# a stretch that was drawn more densely (crew/PLACE/dense-in or dense-out, every second frame: dense.sh) takes the place of the guesses
thick() { local d=$1 to=$2 T2 f k i=0 fs; [ -d "$d" ] || return 0; T2="$T/thick"; mkdir "$T2" "$T2-2"; fs=($(ls "$d" | grep -E '^[0-9]+\.png$' | sort)); for f in "${fs[@]}"; do i=$((i + 1)); ln "$d/$f" "$T2/$(printf %08d $i).png"; done
  for try in 1 2 3 4 5; do (cd "$R" && ./rife-ncnn-vulkan -i "$W/$T2" -o "$W/$T2-2" -m rife-v2.3 -j 3:2:4 > /dev/null 2>&1) || true; [ "$(ls "$T2-2" | wc -l)" -ge $((i * 2 - 1)) ] && break; sleep 3; done
  k=$((10#${fs[0]%.png})); for ((j = 1; j < i * 2; j++)); do mv -f "$T2-2/$(printf %08d $j).png" "$to/$(printf %04d $((k + j - 1))).png"; done; rm -rf "$T2" "$T2-2"; echo "$d: $i frames drawn"; }
[ $a = intro ] || thick "crew/$a/dense-out" "$T/A"; thick "crew/$b/dense-in" "$T/B"
W_=$(identify -format %w "$T/B/0001.png"); $P joins.py $a $b "$T/A" $NA "$T/B" "$T/J" --w $W_ --jobs ${JOBS:-6} --draft
mkdir "$T/film"; n=0; put() { n=$((n + 1)); ln "$1" "$T/film/$(printf %05d $n).png"; }
for ((k = 1; k <= NA - A_; k++)); do put "$T/A/$(printf %04d $k).png"; done; for ((k = 1; k <= LONG; k++)); do put "$T/J/$(printf %04d $k).png"; done; for ((k = LONG - B_ + 1; k <= NB; k++)); do put "$T/B/$(printf %04d $k).png"; done; for ((k = 0; k < 60; k++)); do put "$T/B/$(printf %04d $NB).png"; done
ffmpeg -y -v error -framerate 60 -i "$T/film/%05d.png" -vf "scale=${OW:-1280}:-2:flags=lanczos,format=yuv420p" "${code[@]}" "out/web/$a-$b.draft.mp4"; rm -rf "$T"; ls -la "out/web/$a-$b.draft.mp4" | cut -c20-; echo "$NA + $NB frames, joined over $LONG: $n in all"
