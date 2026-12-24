#!/bin/bash
# extras.sh: the few pictures at full size that the joins need beside the films (joins.py, cutter.sh). Each is drawn when there is room for it; the lanes make way for the two that need a whole place.
# What exists is skipped, so it can be started again at any time.
cd "$(dirname "$0")"; W=$PWD; export ONE=/tmp/claude-1000/extras.lock LOCK=/tmp/claude-1000/blender-extras.lock LIMIT=43200; log=out/films/extras.log
say() { echo "$(date +%H:%M) $*"; }
room() { until [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge "$1" ]; do sleep 5; done; }
count() { ls "$1" 2>/dev/null | grep -c '^[0-9]*\.png$'; }
left() { local n=0 k; for ((k = $2; k <= $3; k += 2)); do [ -s "crew/$1/$(printf %04d "$k").png" ] || n=$((n + 1)); done; echo "$n"; }
lane() { rm -f out/making-way; systemd-run --user --collect --unit="blender-films$1" -p MemoryMax=14G --setenv=LANE="$1" --setenv=PATH="$PATH" --working-directory="$W" bash -c "./films.sh >> out/films$1.log 2>&1"; }
# 1, in the second lane, after the intro's flights: the lake from below and the blossom (small scenes, but a third film beside two others is more than the card can hold), then Futures' first camera place all round and its mountain through two long lenses, for the drop of rain
if [ "$(count crew/passage/plunge-big-all)" -lt 222 ] || [ "$(count crew/passage/blossom-big-all)" -lt 65 ] || [ ! -s crew/passage/drop-near-60.big ]; then
  until [ "$(left intro/film-leave 989 1367)" = 0 ] && [ "$(left intro/film-home 91 631)" = 0 ] && [ "$(left intro/film-beacons 989 1589)" = 0 ]; do sleep 5; done; say "the second lane makes way"; echo 2 > out/making-way; systemctl --user stop blender-films2; sleep 5; mkdir -p crew/passage/plunge-big-all crew/passage/blossom-big-all
  for try in 1 2 3 4; do [ "$(count crew/passage/plunge-big-all)" -ge 222 ] && break; room 5; CAP=6 ./box.sh crew/passage plunge.py 1 222 --w 2560 --s 40 --out plunge-big-all >> "$log" 2>&1; say "under water: $(count crew/passage/plunge-big-all) of 222"; done
  for try in 1 2 3 4; do [ "$(count crew/passage/blossom-big-all)" -ge 65 ] && break; room 5; CAP=6 ./box.sh crew/passage blossom.py 45 109 --w 2560 --s 40 --out blossom-big-all >> "$log" 2>&1; say "blossom: $(count crew/passage/blossom-big-all) of 65"; done
  for try in 1 2 3; do [ -s crew/passage/drop-near-60.big ] && break; room 8
    LIMIT=3000 CAP=11 ./box.sh crew/futures futures.py tele 1 --lenses 24,60 --aim -13.6,15.2 --telew 3840 pano 1 --panow 6144 --way in --w 2560 --s 24 --out drop-big >> "$log" 2>&1
    if [ -s crew/futures/drop-big-60.png ] && [ -s crew/futures/drop-big.png ]; then for l in 24 60; do cp crew/futures/drop-big-$l.png crew/passage/drop-near-$l.png; done; cp crew/futures/drop-big.png crew/passage/drop-winter.png; date > crew/passage/drop-near-60.big; say "the winter in the drop is drawn"; else say "the winter in the drop did not work, see $log"; fi; done
  lane 2 > /dev/null 2>&1; fi
# 2, what glints on the drop: the gorge all round it. Before Cysense in the first lane
if [ ! -s crew/passage/drop-gorge.big ]; then n=$(~/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13 -c "import glide; print(len(glide.ways('jane')['out']))")
  until [ "$(left jane/way-out 1 "$n")" = 0 ]; do sleep 10; done; say "the first lane makes way for the gorge round the drop"; echo 1 > out/making-way; systemctl --user stop blender-films; room 11
  LIMIT=3000 CAP=14 ./box.sh crew/cysense cysense.py pano 691 --panow 4096 --at 17.8,10.2,15. --way out --w 2560 --s 24 --out drop-big >> "$log" 2>&1
  if [ -s crew/cysense/drop-big.png ]; then cp crew/cysense/drop-big.png crew/passage/drop-gorge.png; date > crew/passage/drop-gorge.big; say "the gorge round the drop is drawn"; else say "the gorge round the drop did not work, see $log"; fi; lane "" > /dev/null 2>&1; fi
say "extras done"
