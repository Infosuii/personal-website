#!/bin/bash
# audit.sh REGION [frames ...]: a contact sheet along the flight, and the camera's path. Sixteen frames unless told otherwise.
cd "$(dirname "$0")"; r=$1; shift; f=("$@"); [ ${#f[@]} -eq 0 ] && f=(1 12 24 40 56 72 88 104 120 136 345 365 390 420 450 476)
v=""; for i in "${f[@]}"; do v="$v;f$i||||$i"; done
C=${C:-4} G=${G:-480} W=${W:-640} N=${N:-12} CAP=${CAP:-13} LIMIT=${LIMIT:-280} T=${T:-1} ./try.sh "$r" "${v#;}" path
grep -E "fastest" "${LOG:-/tmp/world-logs/$r.log}" | tail -n 1 | cut -c1-170
