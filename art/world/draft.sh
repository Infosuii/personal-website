#!/bin/bash
# draft.sh PLACE...: every eighth frame of the calm ways of a place, small and quick, to judge how the camera moves -> crew/PLACE/draft-in and draft-out
cd "$(dirname "$0")"; P=~/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13; export ONE=${ONE:-/tmp/claude-1000/three.lock} LOCK=${LOCK:-/tmp/claude-1000/blender3.lock}; mkdir -p out/draft
for p in "$@"; do
  $P glide.py $p > out/draft/$p.txt; [ -n "$KEEP" ] || rm -rf crew/$p/draft-in crew/$p/draft-out
  q=$($P -c "
import glide; W = glide.ways('$p'); print(';'.join(k + ':' + ','.join(str(v) for v in range(1, len(W[k]) + 1, ${STEP:-8})) for k in '${WAYS:-in out}'.split() if k in W))")
  case $p in jane) need=11;; cysense|claudhino) need=10;; more|about) need=8;; gambit) need=7;; *) need=6;; esac      # what it takes at its largest, and a little to spare
  until [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge ${NEED:-$need} ]; do sleep 2; done
  LIMIT=${LIMIT:-2400} CAP=${CAP:-11} ./box.sh crew/$p $p.py film 1 9999 --picks "$q" --w ${W:-960} --s ${SPP:-10} --out draft $X > out/draft/$p.log 2>&1
  echo "$(date +%H:%M) $p $(ls crew/$p/draft-in 2>/dev/null | grep -c png) in, $(ls crew/$p/draft-out 2>/dev/null | grep -c png) out"; grep -E "Error|rror:" out/draft/$p.log | grep -v HIP | head -n 3
done
