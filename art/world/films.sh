#!/bin/bash
# films.sh: films the finished places one after another. films.txt holds one job a line: NAME FIRST LAST MEMORY [FOLDER [ARGS ...]]. Add lines while it runs; "end" on the last line lets it stop.
# Frames that exist are skipped, so it can be stopped at any time and started again. Only odd frames are drawn: cut.sh makes the ones in between.
# "--step 60" draws a few frames along the way first, to judge at full quality; the line without it fills in the rest later.
# LANE=2 ./films.sh reads films2.txt beside the first one: the card has room for two places at once, and spends half its time waiting for one.
cd "$(dirname "$0")"; lane=${LANE:-}; list=films$lane.txt; export ONE=/tmp/claude-1000/film$lane.lock LOCK=/tmp/claude-1000/blender$lane.lock LIMIT=43200; logs=out/films; mkdir -p "$logs"; declare -A fails told
# A film never mixes two versions of a model: the folder keeps a fingerprint of the scripts it came from, and a job whose scripts have changed since then is skipped until the folder is cleared (or FORCE=1 says that the change cannot be seen).
print() { cat "crew/$1"/*.py part_*.py forge.py forge_picture.py glide.py ways_calm.py $(ls crew/passage/thicket.blend 2>/dev/null) 2>/dev/null | sha256sum | cut -c1-16; }
same() { local f="crew/$1/$2/from.txt" now; now=$(print "$1"); mkdir -p "crew/$1/$2"; [ -f "$f" ] && ls "crew/$1/$2" | grep -q png || echo "$now" > "$f"; [ "$(cat "$f")" = "$now" ] || [ -n "$FORCE" ]; }
left() { local n=0 k; for ((k = $2; k <= $3; k += $5)); do [ -f "crew/$1/$4/$(printf %04d "$k").png" ] || n=$((n + 1)); done; echo "$n"; }
while :; do
  busy=; while read -r r a b cap out more; do
    [ -z "$r" ] || [ "${r:0:1}" = "#" ] && continue; [ "$r" = end ] && continue; out=${out:-film}; step=2; [[ "$more" =~ --step\ ([0-9]+) ]] && step=${BASH_REMATCH[1]}; id="$r/$out/$step"
    n=$(left "$r" "$a" "$b" "$out" "$step"); [ "$n" -eq 0 ] && continue; [ "${fails[$id]:-0}" -ge 4 ] && continue
    same "$r" "$out" || { [ -n "${told[$id]}" ] || echo "$(date +%H:%M) $id: its scripts have changed since its first frame, so it waits"; told[$id]=1; continue; }
    busy=1; [[ "$more" = *--fps* ]] || more="--fps 60 $more"; [[ "$more" = *--step* ]] || more="--step 2 $more"
    until [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge $(( ${cap:-11} * 4 / 5 )) ]; do sleep 3; done; echo "$(date +%H:%M) $id: $n frames to draw"
    # shellcheck disable=SC2086
    CAP=${cap:-11} ./box.sh "crew/$r" "$r.py" film "$a" "$b" --w "${W:-2560}" --s "${N:-20}" --out "$out" $more >> "$logs/$r.log" 2>&1 < /dev/null
    m=$(left "$r" "$a" "$b" "$out" "$step"); echo "$(date +%H:%M) $id: $m left"
    [ "$m" -eq 0 ] && [ "$step" = 2 ] && { ./weak.sh all; ~/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13 plan.py; } >> "$logs/weak.log" 2>&1 < /dev/null      # where a guessed frame in between would smear, it joins the list
    [ "$m" -eq 0 ] && ./cut.sh guess >> "$logs/guess.log" 2>&1 < /dev/null      # RIFE makes the frames in between now, while this lane's place is off the card: two places fill it, and there is no room for a third program
    [ "$m" -ge "$n" ] && { fails[$id]=$((${fails[$id]:-0} + 1)); sleep 20; }; break
  done < "$list"
  [ -z "$busy" ] && { grep -q '^end' "$list" && { echo "$(date +%H:%M) all filmed"; exit 0; }; sleep 10; }
done
