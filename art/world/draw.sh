#!/bin/bash
# One preview picture on the processor: ./draw.sh scene.py still 240 --w 900 --s 24 [--at x,y,z --to x,y,z --lens 40 --tag name]
# Waits for one of the machine's few drawing slots and for free memory, then draws. Works inside a builder's own folder.
FORGE="${FORGE:-$(cd "$(dirname "$0")" && pwd)}"; export FORGE; export SHOP="${SHOP:-$PWD}"
f="$1"; [ -f "$f" ] || f="$1.py"; [ -f "$f" ] || { echo "No scene file $1"; exit 1; }
exec 8<"$FORGE/slots/turn"; flock 8                                            # first come, first served
while :; do
  for i in 1 2 3; do
    exec 9<"$FORGE/slots/$i"; if flock -n 9; then got=$i; break 2; fi
  done; sleep 1
done
until [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -gt "${FREE:-6000}" ]; do sleep 2; done
exec 8<&-
export OMP_NUM_THREADS=8
nice -n 12 choom -n 900 -- timeout "${LIMIT:-900}" blender -b --factory-startup --python-exit-code 1 -P "$f" -- "${@:2}" --cpu --threads "${THREADS:-8}" 2>&1 \
  | grep -v 'HIPEW\|links.new(r\|^Blender\|^$\|use_nodes\|^Fra\|Saved\|^Read' | cut -c1-300 | tail -n "${LINES_:-14}"
