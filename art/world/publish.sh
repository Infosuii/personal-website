#!/bin/bash
# publish.sh: puts every finished clip, still and camera path where the site finds them. The site calls the places by their shores.
cd "$(dirname "$0")"; to=$(cd ../../src/film/clips && pwd); web=out/web; declare -A S=([intro]=beacons [claudhino]=scaffold [gambit]=capital [jane]=terraces [cysense]=riders [futures]=peaks [more]=college [about]=about); order=(intro claudhino gambit jane cysense futures more about)
cut() { [ -e "out/cut/done/$1" ]; }      # only what cutter.sh has cut from finished films goes up
start() { local f; for f in home home-beacons beacons intro-claudhino; do cut $f || return 1; done; }      # Home, the flight, DOOMSDAY and the way out go up together, so they match
full=$(cd "$to/.." && pwd)/full; mkdir -p "$full"
all() { local from="$web/${3:-full}"; [ -s "$from/$1.0" ] || return 0; cmp -s "$from/$1.0" "$full/$2.0" && [ "$(cat "$from/$1".[0-9] | wc -c)" = "$(cat "$full/$2".[0-9] | wc -c)" ] && return 0; rm -f "$full/$2".[0-9]; for p in "$from/$1".[0-9]; do cp "$p" "$full/$2.${p##*.}"; done; echo "$2 in full"; }      # every part of the copy that is as good as the frames
put() { [ -s "$1" ] && ! cmp -s "$1" "$2" && cp "$1" "$2" && echo "${2##*/}"; return 0; }      # nothing new is no failure: what follows it must still happen
for i in "${!order[@]}"; do a=${order[$i]}; b=${order[$((i + 1))]}
  [ "$a" != intro ] && cut "$a" && for e in .webp .json -near.webp .mp4; do put "$web/$a$e" "$to/${S[$a]}$e"; done && all "$a" "${S[$a]}"
  [ -n "$b" ] && cut "$a-$b" && { [ "$a" != intro ] || start; } && for e in .mp4 .json; do put "$web/$a-$b$e" "$to/${S[$a]}-${S[$b]}$e"; done && all "$a-$b" "${S[$a]}-${S[$b]}"
done
start && for f in home.mp4 home.webp home-beacons.mp4 beacons.mp4 beacons.webp; do put "$web/again/$f" "$to/$f"; done
start && for f in home home-beacons beacons; do all $f $f again/full; done
have='"home", "beacons"'; for r in "${order[@]:1}"; do s=${S[$r]}; [ -s "$to/$s.webp" ] && [ -s "$to/$s.json" ] && have="$have, \"$s\""; done
node skies.mjs      # the menu goes by how bright the sky behind it is
sed -i "s/filmed: readonly string\[\] = \[.*\]/filmed: readonly string[] = [$have]/" "$to/../on.ts"; tail -n 1 "$to/../on.ts"; du -sh "$to" | cut -f1
