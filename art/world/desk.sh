#!/bin/bash
# desk.sh: draws previews on the graphics card for builders whose sandboxes can't reach it.
# A builder's draw.sh leaves a note in its own .ask/ folder. Each one is drawn in a box that can read Blender and the
# workshop, can write only that builder's folder, and has no network. Stop the desk before a long render.
cd "$(dirname "$0")"; F="$PWD"; P="$(cd ../.. && pwd)/public/work"; L="${LOCK:-/tmp/claude-1000/blender.lock}"; O="/var/tmp/OptixCache_$USER"; T="${TABLES:-4}"; touch "$L"; mkdir -p "$O"
trap 'rm -f desk.open' EXIT
free_() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }
draw() {
  local j="$1" b="${1%.now}" d a; d="$F/$(dirname "$(dirname "$1")")"; mapfile -t -d '' a < "$j"
  until [ "$(free_)" -gt "${FREE:-6500}" ]; do sleep 1; done
  systemd-run --user --scope --quiet -p MemoryMax=9G -p MemorySwapMax=1G nice -n 10 choom -n 900 -- \
    bwrap --unshare-all --die-with-parent --new-session --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/bin /sbin --symlink usr/lib /lib --symlink usr/lib /lib64 \
      --ro-bind /etc /etc --ro-bind /sys /sys --proc /proc --dev /dev --dev-bind /dev/nvidia0 /dev/nvidia0 --dev-bind /dev/nvidiactl /dev/nvidiactl \
      --dev-bind /dev/nvidia-uvm /dev/nvidia-uvm --dev-bind /dev/nvidia-uvm-tools /dev/nvidia-uvm-tools --tmpfs /tmp --tmpfs /home --tmpfs /var --bind "$O" "$O" \
      --ro-bind "$HOME/.local/opt" "$HOME/.local/opt" --ro-bind "$F" "$F" --ro-bind "$P" "$P" --bind "$d" "$d" --ro-bind "$L" "$L" --chdir "$d" \
      --setenv FORGE "$F" --setenv SHOP "$d" --setenv GPU_LOCK "$L" --setenv PATH "$(dirname "$(readlink -f "$HOME/.local/bin/blender")"):/usr/bin" \
      timeout "${LIMIT:-900}" blender -b --factory-startup --python-exit-code 1 -P "${a[0]}" -- "${a[@]:1}" > "$b.log" 2>&1
  echo "exit $?" >> "$b.log"; mv "$j" "$b.done"
}
while :; do
  touch desk.open
  for j in crew/*/.ask/*.job; do
    [ -f "$j" ] || continue; [ "$(jobs -rp | wc -l)" -lt "$T" ] || break
    mv "$j" "${j%.job}.now"; draw "${j%.job}.now" &
  done; sleep .4
done
