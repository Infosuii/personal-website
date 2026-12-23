#!/bin/bash
# films.sh: films the finished places one after another. films.txt holds one job a line: NAME FIRST LAST MEMORY [FOLDER [ARGS ...]]. Add lines while it runs; "end" on the last line lets it stop.
# Frames that exist are skipped, so it can be stopped at any time and started again. Only odd frames are drawn: between.sh makes the ones in between.
cd "$(dirname "$0")"; export ONE=/tmp/claude-1000/film.lock LIMIT=43200; logs=out/films; mkdir -p "$logs"; declare -A fails
left() { local n=0 k; for ((k = $2; k <= $3; k += 2)); do [ -f "crew/$1/$4/$(printf %04d "$k").png" ] || n=$((n + 1)); done; echo "$n"; }
while :; do
  busy=; while read -r r a b cap out more; do
    [ -z "$r" ] || [ "${r:0:1}" = "#" ] && continue; [ "$r" = end ] && continue; out=${out:-film}; id="$r/$out"
    n=$(left "$r" "$a" "$b" "$out"); [ "$n" -eq 0 ] && continue; [ "${fails[$id]:-0}" -ge 4 ] && continue
    busy=1; echo "$(date +%H:%M) $id: $n frames to draw"; [[ "$more" = *--fps* ]] || more="--fps 60 $more"
    # shellcheck disable=SC2086
    CAP=${cap:-11} ./box.sh "crew/$r" "$r.py" film "$a" "$b" --step 2 --w "${W:-1600}" --s "${N:-32}" --out "$out" $more >> "$logs/$r.log" 2>&1 < /dev/null
    m=$(left "$r" "$a" "$b" "$out"); echo "$(date +%H:%M) $id: $m left"; [ "$m" -ge "$n" ] && { fails[$id]=$((${fails[$id]:-0} + 1)); sleep 20; }; break
  done < films.txt
  [ -z "$busy" ] && { grep -q '^end' films.txt && { echo "$(date +%H:%M) all filmed"; exit 0; }; sleep 10; }
done
