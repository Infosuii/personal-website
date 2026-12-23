#!/bin/bash
# follow.sh: watches the finished frames, and as soon as a loop or a flight has all of its own, cuts the clip and gives it to the site.
# To redo one, delete its clip in out/web and the frames that changed (in film-all too).
cd "$(dirname "$0")"; web=out/web; part=$web/.part; mkdir -p "$part"; order=(intro claudhino gambit jane cysense futures more about)
all() { local k; for ((k = $2; k <= $3; k += 2)); do [ -s "crew/$1/$(printf %04d "$k").png" ] || return 1; done; }      # FOLDER FIRST LAST: every drawn frame is there
splice() { rm -f "$part"/*; if NEW="$PWD/$part" ./cut.sh "$@" > /dev/null 2>> out/films/cut.log && ls "$part"/*.mp4 > /dev/null 2>&1; then mkdir -p "$to"; mv "$part"/* "$to/"; echo "$(date +%H:%M) cut $* $(du -sh "$to" | cut -f1)"; new=1; else echo "$(date +%H:%M) could not cut $*"; bad="$bad|$*|"; fi; }
want() { [[ "$bad" != *"|$*|"* ]]; }; bad=
while :; do
  new=; to=$web
  for i in "${!order[@]}"; do r=${order[$i]}; n=${order[$((i + 1))]}
    if [ "$r" != intro ]; then [ ! -s "$web/$r.mp4" ] && [ -s "$web/$r-near.webp" ] && all "$r/film" 373 823 && want rest "$r" && splice rest "$r"; fi
    [ -z "$n" ] || [ -s "$web/$r-$n.mp4" ] && continue
    if [ "$r" = intro ]; then all intro/film-leave 989 1367 || continue; else all "$r/film" 823 1199 || continue; fi
    all "$n/film" 1 435 && want flight "$r" "$n" && splice flight "$r" "$n"
  done
  to=$web/again                                                       # the start of the site, filmed again with the new models
  [ ! -s "$to/home.mp4" ] && all intro/film-home 91 631 && want home && splice home
  [ ! -s "$to/home-beacons.mp4" ] && all intro/film-flight 1 989 && want first && splice first
  [ ! -s "$to/beacons.mp4" ] && all intro/film-flight 929 989 && all intro/film-beacons 989 1589 && want beacons && splice beacons
  [ -n "$new" ] && { node legs.mjs > out/films/legs.log 2>&1; ./publish.sh; }
  sleep 20
done
