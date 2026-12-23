#!/bin/bash
# wait.sh FILE: returns when out/web/FILE exists, or as soon as something goes wrong: a clip that can't be cut, a place that won't draw, or ten minutes without a new frame.
cd "$(dirname "$0")"; bad0=$(grep -c "could not cut" out/follow.log); fail0=$(grep -cE ": ([0-9]+) left" out/films.log); f0=$(wc -l < out/films.log)
while :; do
  [ -s "out/web/$1" ] && { echo "$1 is ready"; break; }
  [ "$(grep -c "could not cut" out/follow.log)" -gt "$bad0" ] && { echo "a clip could not be cut"; tail -n 3 out/follow.log; tail -n 2 out/films/cut.log | cut -c1-200; break; }
  tail -n +$((f0 + 1)) out/films.log | grep -E ": [1-9][0-9]* left" && { echo "a place stopped early"; break; }
  new=$(find crew/*/film* -maxdepth 1 -name '[0-9]*.png' -mmin -10 2>/dev/null | head -n 1); [ -z "$new" ] && { echo "no new frame for ten minutes"; systemctl --user is-active blender-films; tail -n 3 out/films.log; break; }
  sleep 15
done; date +%H:%M; tail -n 2 out/films.log; tail -n 3 out/follow.log; free -m | awk 'NR==2{print "free",$7}'; df -h --output=avail /home | tail -n 1
