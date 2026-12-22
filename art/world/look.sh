#!/bin/bash
# look.sh REGION "views" [args]: builds a region once and draws several looks into one contact sheet, out/check/<region>.jpg
cd "$(dirname "$0")"; n=$1; v=$2; shift 2; dir=crew/$n
CAP=${CAP:-11} LIMIT=${LIMIT:-160} ./box.sh "$dir" "$n.py" none --views "$v" --w "${W:-1000}" --s "${N:-24}" "$@" 2>&1 | grep -vE "HIPEW|HIP " | grep -E "Error|Traceback|drawn|line [0-9]+|flight|deg|path|joins" | tail -n "${T:-3}" | cut -c1-220
l=(); IFS=';' read -ra q <<< "$v"; for i in "${q[@]}"; do l+=("$dir/out/$n/${i%%|*}.jpg"); done
[ ${#l[@]} -gt 1 ] && montage "${l[@]}" -tile "${C:-2}x" -geometry "${G:-760}x+4+4" -background black "out/check/$n.jpg"
