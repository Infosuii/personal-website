#!/bin/bash
# draft-page.sh [FROM TO ...]: cuts the drafts of these flights (or of all there are) and puts them on the page, where localhost shows them in place of the full film
cd "$(dirname "$0")"; declare -A S=([intro]=beacons [claudhino]=scaffold [gambit]=capital [jane]=terraces [cysense]=riders [futures]=peaks [more]=college [about]=about); order=(intro claudhino gambit jane cysense futures more about)
F=../../src/film/full; C=../../src/film/clips; mkdir -p $F out/draft/legs; NEW=$PWD/out/draft/legs/ node legs.mjs
pairs=("$@"); [ $# = 0 ] && for i in 0 1 2 3 4 5 6; do pairs+=("${order[$i]}" "${order[$((i + 1))]}"); done
for ((i = 0; i < ${#pairs[@]}; i += 2)); do a=${pairs[$i]}; b=${pairs[$((i + 1))]}
  [ $a = intro ] || [ -d crew/$a/draft-out ] || { echo "no draft out of $a"; continue; }; [ -d crew/$b/draft-in ] || { echo "no draft into $b"; continue; }
  ./draft-cut.sh $a $b && cp out/web/$a-$b.draft.mp4 "$F/${S[$a]}-${S[$b]}.0" && cp out/draft/legs/$a-$b.json "$C/${S[$a]}-${S[$b]}.json"; done
