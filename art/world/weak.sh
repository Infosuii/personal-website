#!/bin/bash
# weak.sh JOB-LINE: once a film has all its odd frames, finds the stretches where something brushes past so close that RIFE would smear it, and orders the frames in between as well (extra.txt, which plan.py puts into the lists).
# weak.sh all: does that for every line of the two lists whose film is complete and has not been looked at yet.
cd "$(dirname "$0")"; exec 9> /tmp/claude-1000/weak.lock; flock 9; P=$HOME/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13; touch extra.txt
look() { local r=$1 a=$2 b=$3 cap=$4 out=$5; shift 5; local d="crew/$r/$out" k; [ -s "$d-weak.npy" ] && return; for ((k = a; k <= b; k += 2)); do [ -s "$d/$(printf %04d "$k").png" ] || return; done
  $P weak.py "$d" "$a" "$b" | while read -r x y; do [ "$x" = "#" ] && { echo "$y"; continue; }; echo "$r $x $y $cap $out $* --step 1" >> extra.txt; echo "  $r/$out $x to $y"; done; }
if [ "$1" = all ]; then grep -hv '^#' films.txt films2.txt | grep -v -- '--step 1' | while read -r l; do [ -n "$l" ] && [ "$l" != end ] && look $l < /dev/null; done; else look "$@"; fi
