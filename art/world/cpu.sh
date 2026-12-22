#!/bin/bash
systemd-run --user --scope --quiet -p MemoryMax=5G -p MemorySwapMax=0 nice -n 12 blender -b --factory-startup --python-exit-code 1 -P "$1.py" -- "${@:2}" 2>&1 | grep -v '^Blender\|^$\|Read\|Warning\|use_nodes\|^Fra\|Saved' | cut -c1-240 | tail -8
