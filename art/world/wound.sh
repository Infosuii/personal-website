#!/bin/bash
# wound.sh: every flight once more from its frames, packed for scrolling, into out/wound (SHORES.full and SHORES.light). One hand has the frames in between made, the other packs. It can be stopped and started again.
cd "$(dirname "$0")"; P=$HOME/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13; export WOUND=1; mkdir -p out/wound; keep=out/wound/keep
declare -A S=([intro]=beacons [claudhino]=scaffold [gambit]=capital [jane]=terraces [cysense]=riders [futures]=peaks [more]=college [about]=about)
declare -A Q=([more-about]=75)       # so much grass and blossom that at 60 it would take 300 MB, and a flight has room for 240 (ten parts of 24)
[ -e $keep ] || ls -d crew/*/*-all > $keep 2>/dev/null       # folders that were here before stay
say() { echo "$(date +%H:%M:%S) $*"; }
long() { $P -c "import glide; print(len(glide.ways('$1')['$2']))"; }
all=${ALL:-"home-beacons intro-claudhino claudhino-gambit gambit-jane jane-cysense cysense-futures futures-more more-about"}
name() { [ "$1" = home-beacons ] && echo home-beacons || echo "${S[${1%-*}]}-${S[${1#*-}]}"; }
needs() { if [ "$1" = home-beacons ]; then echo "intro/film-flight 1 989"; else local a=${1%-*} b=${1#*-}; [ "$a" = intro ] && echo "intro/film-leave 989 1367" || echo "$a/way-out 1 $(long "$a" out)"; echo "$b/way-in 1 $(long "$b" in)"; echo "$b/film 373 435"; fi; }
clear_() { needs "$1" | while read -r f _; do grep -qx "crew/$f-all" $keep || rm -rf "crew/$f-all"; done; }
( for c in $all; do [ -s "out/wound/$(name "$c").full" ] && continue
    while [ "$(ls -d crew/*/*-all | grep -vxFf $keep | wc -l)" -gt 8 ]; do sleep 3; done       # never more than two flights ahead: they are large
    needs "$c" | while read -r f a b; do ./cut.sh frames "$f" "$a" "$b" < /dev/null; done; say "$c: frames in between"; touch "out/wound/$c.ready"; done ) & 
for c in $all; do n=$(name "$c"); [ -s "out/wound/$n.full" ] && continue
  until [ -e "out/wound/$c.ready" ]; do sleep 2; done
  if [ "$c" = home-beacons ]; then ./cut.sh first; else QP=${Q[$c]:-60} ./cut.sh flight "${c%-*}" "${c#*-}"; fi > "out/wound/$c.log" 2>&1 || { say "$c failed: $(tail -n 2 "out/wound/$c.log" | tr '\n' ' ')"; continue; }
  [ "$c" = home-beacons ] || { mv "out/wound/$c.light" "out/wound/$n.light"; mv "out/wound/$c.full" "out/wound/$n.full"; }
  clear_ "$c"; say "$n: $(du -m "out/wound/$n.full" | cut -f1) MB, light $(du -m "out/wound/$n.light" | cut -f1) MB"; done; wait; say "all flights are packed"
