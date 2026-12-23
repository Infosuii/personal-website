#!/bin/bash
# films.sh: films the finished places one after another. films.txt holds one job a line: NAME FIRST LAST MEMORY [FOLDER [ARGS ...]]. Add lines while it runs; "end" on the last line lets it stop.
# Frames that exist are skipped, so it can be stopped at any time and started again. Only odd frames are drawn: cut.sh makes the ones in between.
# "--step 60" draws a few frames along the way first, to judge at full quality; the line without it fills in the rest later.
# LANE=2 ./films.sh reads films2.txt beside the first one: the card has room for two places at once, and spends half its time waiting for one.
cd "$(dirname "$0")"; lane=${LANE:-}; list=films$lane.txt; export ONE=/tmp/film$lane.lock LOCK=/tmp/blender$lane.lock LIMIT=43200; logs=out/films; mkdir -p "$logs"; declare -A fails
left() { local n=0 k; for ((k = $2; k <= $3; k += $5)); do [ -f "crew/$1/$4/$(printf %04d "$k").png" ] || n=$((n + 1)); done; echo "$n"; }
while :; do
  busy=; while read -r r a b cap out more; do
    [ -z "$r" ] || [ "${r:0:1}" = "#" ] && continue; [ "$r" = end ] && continue; out=${out:-film}; step=2; [[ "$more" =~ --step\ ([0-9]+) ]] && step=${BASH_REMATCH[1]}; id="$r/$out/$step"
    n=$(left "$r" "$a" "$b" "$out" "$step"); [ "$n" -eq 0 ] && continue; [ "${fails[$id]:-0}" -ge 4 ] && continue
    busy=1; [[ "$more" = *--fps* ]] || more="--fps 60 $more"; [[ "$more" = *--step* ]] || more="--step 2 $more"
    until [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge $(( ${cap:-11} * 4 / 5 )) ]; do sleep 3; done; echo "$(date +%H:%M) $id: $n frames to draw"
    # shellcheck disable=SC2086
    CAP=${cap:-11} ./box.sh "crew/$r" "$r.py" film "$a" "$b" --w "${W:-1600}" --s "${N:-32}" --out "$out" $more >> "$logs/$r.log" 2>&1 < /dev/null
    m=$(left "$r" "$a" "$b" "$out" "$step"); echo "$(date +%H:%M) $id: $m left"; [ "$m" -ge "$n" ] && { fails[$id]=$((${fails[$id]:-0} + 1)); sleep 20; }; break
  done < "$list"
  [ -z "$busy" ] && { grep -q '^end' "$list" && { echo "$(date +%H:%M) all filmed"; exit 0; }; sleep 10; }
done
