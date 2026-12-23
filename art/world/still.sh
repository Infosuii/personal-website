#!/bin/bash
# One finished picture of a region for the site:  ./still.sh gambit 240 [--w 2560 --s 128 --at x,y,z --to x,y,z --lens N]
# Builds beside other work and takes the graphics card only while it draws. FROM=crew/gambit uses a builder's folder.
# Writes out/web/<region>.webp, <region>-near.webp (how close everything is) and <region>.json (where the pictures and names sit on screen, and the camera).
cd "$(dirname "$0")"; n=$1; f=${2:-240}; shift 2 || shift $#; dir=${FROM:-.}
until [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -gt "${FREE:-7000}" ]; do sleep 1; done
rm -f "$dir/out/$n/site-$f.jpg"; mkdir -p "$dir/out/$n" out/web
CAP=${CAP:-11} ./box.sh "$dir" "$n.py" still "$f" --w "${W:-2560}" --s "${S:-128}" --tag site --depth "$@" 2>&1 \
  | grep -v 'HIPEW\|links.new(r\|^Blender\|^$\|use_nodes\|^Fra\|Saved\|^Read\|^00:' | cut -c1-240 | tail -n 6
p="$dir/out/$n/site-$f"; [ -f "$p.jpg" ] || { echo "No picture of $n"; exit 1; }
ffmpeg -y -v error -i "$p.jpg" -c:v libwebp -quality 86 "out/web/$n.webp"; ffmpeg -y -v error -i "$p.pgm" -c:v libwebp -quality 94 "out/web/$n-near.webp"; [ -f "$p.json" ] && cp "$p.json" "out/web/$n.json"; ls -la "out/web/$n.webp" | awk '{print $5}'
