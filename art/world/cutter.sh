#!/bin/bash
# cutter.sh: cuts each clip as soon as every frame it needs has been drawn (films.sh) and lays it out for the site (publish.sh). Runs until all fifteen are cut. out/cut/done/NAME remembers what is finished: move that file aside to have a clip cut again.
cd "$(dirname "$0")"; W=$PWD; P=$HOME/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13; did=out/cut/done; mkdir -p "$did" out/web/again/full; places=(claudhino gambit jane cysense futures more about); declare -A told
say() { echo "$(date +%H:%M) $*"; }
free() { awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo; }
long() { $P -c "import glide; print(len(glide.ways('$1')['$2']))"; }
whole() { # PLACE FOLDER FIRST LAST: every odd frame is drawn, the film has been looked through for places where a guess would smear (weak.sh), and the frames ordered for those are drawn as well
  local d="crew/$1/$2" k r a b c o more; for ((k = $3; k <= $4; k += 2)); do [ -s "$d/$(printf %04d "$k").png" ] || return 1; done; [ -s "$d-weak.npy" ] || return 1
  while read -r r a b c o more; do [ "$r/$o" = "$1/$2" ] || continue; for ((k = a; k <= b; k++)); do [ -s "$d/$(printf %04d "$k").png" ] || return 1; done; done < extra.txt; }
way() { whole "$1" "way-$2" 1 "$(long "$1" "$2")"; }
count() { ls "$1" 2>/dev/null | grep -c '^[0-9]*\.[a-z]*$'; }
ready() {
  case $1 in
    home) whole intro film-home 91 631;;
    home-beacons) whole intro film-flight 1 989;;
    beacons) whole intro film-beacons 989 1589 && whole intro film-flight 1 989;;
    *-*) local a=${1%-*} b=${1#*-}; whole "$b" film 373 823 && way "$b" in || return 1; if [ "$a" = intro ]; then whole intro film-leave 989 1367; else way "$a" out; fi || return 1
      [ "$1" != jane-cysense ] || [ "$(count crew/passage/plunge-big-all)" -ge 222 ] || return 1
      [ "$1" != more-about ] || [ "$(count crew/passage/blossom-big-all)" -ge 65 ] || return 1
      [ "$1" != cysense-futures ] || [ -f crew/passage/drop-near-60.png ] || return 1;;
    *) whole "$1" film 373 823;;
  esac; }
clips=(home-beacons home beacons intro-claudhino); for i in "${!places[@]}"; do clips+=("${places[$i]}"); [ -n "${places[$((i + 1))]}" ] && clips+=("${places[$i]}-${places[$((i + 1))]}"); done
while :; do
  todo=0; for c in "${clips[@]}"; do
    [ -e "$did/$c" ] && continue; todo=$((todo + 1)); ready "$c" || continue
    until [ "$(free)" -ge "${NEED:-7}" ]; do [ -n "${told[$c]}" ] || say "$c is filmed and waits for memory"; told[$c]=1; sleep 5; done; say "cutting $c"
    case $c in home) NEW=$W/out/web/again ./cut.sh home;; home-beacons) NEW=$W/out/web/again ./cut.sh first;; beacons) NEW=$W/out/web/again ./cut.sh beacons;; *-*) ./cut.sh flight "${c%-*}" "${c#*-}";; *) ./cut.sh rest "$c";; esac > "out/cut/$c.log" 2>&1 && { touch "$did/$c"; say "$c is cut"; node legs.mjs > /dev/null; ./publish.sh 2>&1 | tail -n 4; } || { say "$c did not work: $(tail -n 1 "out/cut/$c.log" | cut -c1-160)"; sleep 60; }
  done; [ $todo = 0 ] && { say "all cut"; exit 0; }; sleep 20
done
