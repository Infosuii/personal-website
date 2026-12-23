#!/bin/bash
# publish.sh: puts every finished clip, still and camera path where the site finds them. The site calls the places by their shores.
cd "$(dirname "$0")"; to=$(cd ../../src/film/clips && pwd); web=out/web; declare -A S=([intro]=beacons [claudhino]=scaffold [gambit]=capital [jane]=terraces [cysense]=riders [futures]=peaks [more]=college [about]=about); order=(intro claudhino gambit jane cysense futures more about)
put() { [ -s "$1" ] && ! cmp -s "$1" "$2" && cp "$1" "$2" && echo "${2##*/}"; }
for i in "${!order[@]}"; do a=${order[$i]}; b=${order[$((i + 1))]}
  [ "$a" != intro ] && for e in .webp .json -near.webp .mp4; do put "$web/$a$e" "$to/${S[$a]}$e"; done
  [ -n "$b" ] && [ -s "$web/$a-$b.mp4" ] && for e in .mp4 .json; do put "$web/$a-$b$e" "$to/${S[$a]}-${S[$b]}$e"; done
done
[ -s "$web/again/home.mp4" ] && [ -s "$web/again/home-beacons.mp4" ] && [ -s "$web/again/beacons.mp4" ] && for f in home.mp4 home.webp home-beacons.mp4 beacons.mp4 beacons.webp; do put "$web/again/$f" "$to/$f"; done     # all three at once, so they match
have='"home", "beacons"'; for r in "${order[@]:1}"; do s=${S[$r]}; [ -s "$to/$s.webp" ] && [ -s "$to/$s.json" ] && have="$have, \"$s\""; done
sed -i "s/filmed: readonly string\[\] = \[.*\]/filmed: readonly string[] = [$have]/" "$to/../on.ts"; tail -n 1 "$to/../on.ts"; du -sh "$to" | cut -f1
