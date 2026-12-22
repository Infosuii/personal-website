#!/bin/bash
# guard.sh: if free memory gets low, stops the largest preview drawing (never a long render or anyone else's Blender).
# draw.sh and desk.sh mark theirs with an out-of-memory score of 900.
while :; do
  if [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt "${LOW:-1900}" ]; then
    p="$(for q in $(pgrep -x blender); do [ "$(cat /proc/$q/oom_score_adj 2>/dev/null)" = 900 ] && echo "$(awk '/VmRSS/{print $2}' /proc/$q/status) $q"; done | sort -rn | head -n 1 | cut -d' ' -f2)"
    [ -n "$p" ] && { echo "$(date +%T) stopped drawing $p, memory low"; kill -9 "$p"; sleep 3; }
  fi; sleep 1
done
