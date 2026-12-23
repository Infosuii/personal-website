#!/bin/bash
# fill.sh NAME TIMES: the frames between those drawn of a film in this folder; TIMES 1 = every second one was drawn, 2 = every fourth -> NAME-all
set -e; cd "$(dirname "$0")"; W=$PWD; n=$1; R=$HOME/.local/opt/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-ubuntu; P=$HOME/.local/opt/blender-5.3.1-linux-x64/5.3/python/bin/python3.13; T=$(mktemp -d "$W/fill.XXXX"); rm -rf "$n-all"; $P fill.py split "$n" "$T"; m=$(ls "$T/c0" | wc -l)
for q in c a; do for ((s = 0; s < $2; s++)); do mkdir -p "$T/$q$((s + 1))"; for try in 1 2 3 4 5; do (cd "$R" && ./rife-ncnn-vulkan -i "$T/$q$s" -o "$T/$q$((s + 1))" -m rife-v2.3 -j 3:2:4 > /dev/null 2>&1) || true; [ "$(ls "$T/$q$((s + 1))" | wc -l)" -ge $(( $(ls "$T/$q$s" | wc -l) * 2 - 1 )) ] && break; sleep 3; done; done; mv "$T/$q$2" "$T/$q"; done
$P fill.py merge "$n" "$T" $(( (m - 1) * (1 << $2) + 1 )); rm -rf "$T"; echo "$n: $(ls "$n-all" | wc -l) frames"
