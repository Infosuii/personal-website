#!/bin/bash
# dense.sh PLACE in|out FIRST LAST: every second frame of a stretch of a calm way at draft size, where every eighth is not enough to judge something small and quick (draft-cut.sh uses it) -> crew/PLACE/dense-in or dense-out
cd "$(dirname "$0")"; export ONE=${ONE:-/tmp/claude-1000/dense-$1.lock} LOCK=${LOCK:-/tmp/claude-1000/blender3.lock}
LIMIT=2400 CAP=11 ./box.sh "crew/$1" "$1.py" film 1 9999 --picks "$2:$(seq -s, "$3" 2 "$4")" --w 960 --s "${SPP:-10}" --out dense > "out/draft/$1-dense.log" 2>&1; echo "$(date +%H:%M) $1 dense-$2: $(ls "crew/$1/dense-$2" | grep -c '^[0-9]')"
