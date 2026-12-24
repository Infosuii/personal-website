#!/bin/bash
# near.sh PLACE...: draws only how close everything is, without the picture: out/web/PLACE-near.webp, and PLACE.json with where the framed pictures and names sit in it.
cd "$(dirname "$0")"
for n in "$@"; do dir=crew/$n; [ -d "$dir" ] || dir=.; p="$dir/out/$n/reach-240"; rm -f "$p".*
  CAP=${CAP:-11} ./box.sh "$dir" "$n.py" still 240 --w 480 --s 1 --tag reach --depth > "out/near-$n.log" 2>&1; [ -f "$p.pgm" ] || { echo "no depth for $n"; tail -n 5 "out/near-$n.log" | cut -c1-200; continue; }
  ffmpeg -y -v error -i "$p.pgm" -c:v libwebp -quality 94 "out/web/$n-near.webp"; [ -f "$p.json" ] && cp "$p.json" "out/web/$n.json"; echo "$n $(stat -c %s "out/web/$n-near.webp") $(head -c 160 "out/web/$n.json")"
done
