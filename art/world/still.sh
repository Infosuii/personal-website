#!/bin/bash
# One finished picture of a region for the site:  ./still.sh gambit 240 [--w 2560 --s 128 --at x,y,z --to x,y,z --lens N]
# Builds beside other work and takes the graphics card only while it draws. Writes out/web/<region>.webp.
cd "$(dirname "$0")"; n=$1; f=${2:-240}; shift 2 || shift $#; dir=${FROM:-.}; export SHOP="$PWD" FORGE="$PWD" GPU_LOCK=/tmp/claude-1000/blender.lock
until [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -gt "${FREE:-7000}" ]; do sleep 1; done
(cd "$dir" && systemd-run --user --scope --quiet -p MemoryMax=${CAP:-11}G -p MemorySwapMax=0 nice -n 8 blender -b --factory-startup --python-exit-code 1 -P "$n.py" -- still "$f" --w 2560 --s 128 --tag site "$@" 2>&1) \
  | grep -v 'HIPEW\|links.new(r\|^Blender\|^$\|use_nodes\|^Fra\|Saved\|^Read\|^00:' | cut -c1-240 | tail -n 6
[ -f "out/$n/site-$f.jpg" ] || { echo "No picture of $n"; exit 1; }
mkdir -p out/web; ffmpeg -y -v error -i "out/$n/site-$f.jpg" -c:v libwebp -quality 86 "out/web/$n.webp"; ls -la "out/web/$n.webp" | awk '{print $5}'
