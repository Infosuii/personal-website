#!/bin/bash
# shelve.sh REGION…: builds each place once and keeps it as a Blender file in shores/, for the World panel (places.py).
# Names joined with a comma are built side by side.
cd "$(dirname "$0")" || exit 1; mkdir -p shores; T="${LOGS:-/tmp}"
one() {
  rm -f "crew/$1/shores/$1.blend"; CAP="$2" LIMIT=420 ./box.sh "crew/$1" "$1.py" save > "$T/shelve-$1.log" 2>&1
  if [ -s "crew/$1/shores/$1.blend" ]; then mv "crew/$1/shores/$1.blend" "crew/$1/shores/$1.json" shores/; echo "$1 saved, $(du -h "shores/$1.blend" | cut -f1), $(grep -oE '\[ *[0-9.]+s [0-9./]+ GB\] saved' "$T/shelve-$1.log" | tail -n 1)"
  else echo "$1 FAILED: $(grep -E 'Error|error|Killed|line [0-9]+' "$T/shelve-$1.log" | tail -n 3 | cut -c1-200 | tr '\n' '|')"; fi
}
for g in "$@"; do n="$(tr ',' '\n' <<< "$g" | wc -l)"; for r in ${g//,/ }; do one "$r" "$([ "$n" = 1 ] && echo 15 || echo 10)" & done; wait; done
