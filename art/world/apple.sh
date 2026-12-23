#!/bin/bash
# apple.sh: gives every finished clip a copy in HEVC, for Safari on Macs and iPads whose chips can't play AV1. Run it once the clips are final (all of them, or only the ones you name: ./apple.sh capital riders); it skips copies that are up to date.
cd "$(dirname "$0")/../.."; from=src/film/clips; to=$from/hevc; mkdir -p "$to"
one() { local f=$1 n q s m; n=$(basename "$f"); q=21; [[ $n = *-* ]] && q=23      # a flight is all movement, so a little less is enough
  [ "$to/$n" -nt "$f" ] && return
  s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); m=$((188000 / (${s%.*} + 2))); [ "$m" -gt 16000 ] && m=16000      # kbit/s: no file may grow past 25 MB, the most Cloudflare Pages takes
  nice -n 15 ffmpeg -v error -y -i "$f" -an -c:v libx265 -preset slow -crf "${CRF:-$q}" -pix_fmt yuv420p10le -color_primaries bt709 -color_trc bt709 -colorspace bt709 -tag:v hvc1 -x265-params "log-level=error:pools=8:keyint=120:aq-mode=3:vbv-maxrate=$m:vbv-bufsize=$((m * 2))" -movflags +faststart "$to/.$n" && mv "$to/.$n" "$to/$n" && echo "$n $(stat -c %s "$f") -> $(stat -c %s "$to/$n")"; }
export -f one; export from to CRF; for f in "$from"/*.mp4; do [ $# -eq 0 ] || [[ " $* " = *" $(basename "$f" .mp4) "* ]] && echo "$f"; done | xargs -d '\n' -P 2 -I{} bash -c 'one "$1"' _ {}
for f in "$to"/*.mp4; do [ -e "$from/$(basename "$f")" ] || rm "$f"; done
