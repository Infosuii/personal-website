#!/bin/bash
# tour-cut.sh OUT CLIP...: joins finished flights into one film, each dissolving into the next while both stand still at the same place. W (1280) and Q (20) set its size and quality.
set -e; out=$1; shift; W=${W:-1280}; D=${D:-.4}; in=(); f=; n=0; at=0; last=
for c in "$@"; do in+=(-i "$c"); f+="[$n]fps=60,scale=$W:-2:flags=lanczos,format=yuv420p,settb=1/60,setpts=PTS-STARTPTS[v$n];"; long=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$c")
  if [ $n = 0 ]; then last=v0; at=$long; else at=$(bc -l <<< "$at-$D"); f+="[$last][v$n]xfade=transition=fade:duration=$D:offset=$(printf %.4f "$at")[x$n];"; last=x$n; at=$(bc -l <<< "$at+$long"); fi; n=$((n + 1)); done
ffmpeg -y -v error "${in[@]}" -filter_complex "${f%;}" -map "[$last]" -c:v libx264 -preset "${PRE:-fast}" -crf "${Q:-20}" -pix_fmt yuv420p -movflags +faststart "$out"; printf '%s: %.1f s, %.1f MB\n' "$out" "$at" "$(bc -l <<< "$(stat -c %s "$out")/1000000")"
