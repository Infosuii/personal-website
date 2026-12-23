#!/bin/bash
# try.sh REGION "views" : like look.sh, but keeps the whole log and prints the error if there is one. One view at 1200 px by default.
cd "$(dirname "$0")"; n=$1; v=$2; shift 2; log=${LOG:-/tmp/world-logs/$n.log}
CAP=${CAP:-9} LIMIT=${LIMIT:-170} ./box.sh "crew/$n" "$n.py" none --views "$v" --w "${W:-1200}" --s "${N:-28}" "$@" > "$log" 2>&1; e=$?
grep -vE "HIPEW|HIP |Deprec|use_nodes" "$log" | grep -E "drawn|Error|flight|peak|objects" | tail -n "${T:-5}" | cut -c1-200
[ $e -ne 0 ] && { echo "exit $e"; grep -vE "HIPEW|HIP |Deprec|use_nodes" "$log" | tail -n 14 | cut -c1-260; }
l=(); IFS=';' read -ra q <<< "$v"; for i in "${q[@]}"; do l+=("crew/$n/out/$n/${i%%|*}.jpg"); done
[ ${#l[@]} -gt 1 ] && montage "${l[@]}" -tile "${C:-2}x" -geometry "${G:-760}x+4+4" -background black "out/check/$n.jpg"
exit 0
