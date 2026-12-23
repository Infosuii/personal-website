#!/bin/bash
# pick.sh PLACE TAG FRAMES... : single film frames of a place, drawn beside the film -> pick-TAG.jpg (W N C G CAP X)
cd "$(dirname "$0")"; S=/tmp/world-logs; p=$1; tag=$2; shift 2; rm -rf "crew/$p/film-try"; F=$(IFS=,; echo "$*")
ONE=/tmp/three.lock LOCK=/tmp/blender3.lock CAP=${CAP:-10} LIMIT=${LIMIT:-285} ./box.sh crew/$p $p.py film 1 1199 --pick "$F" --w ${W:-1920} --s ${N:-24} --out film-try $X > $S/pick-$tag.log 2>&1
grep -E "Error|error:|Traceback|line |film" $S/pick-$tag.log | grep -vE "HIP|Saved" | cut -c1-200 | tail -n 9; grep -oE "[0-9.]+/[0-9.]+ GB" $S/pick-$tag.log | tail -n 1
l=(); for f in "$@"; do l+=("crew/$p/film-try/$(printf %04d $f).png"); done; montage "${l[@]}" -tile ${C:-2}x -geometry ${G:-960}x+4+4 -background black -quality 90 $S/pick-$tag.jpg
