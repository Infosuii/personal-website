# whole.sh, read by cutter.sh and cut.sh: is a film ready to be cut?
whole() { # PLACE FOLDER FIRST LAST: every odd frame is drawn, the film has been looked through for places where a guess would smear (weak.sh), and the frames ordered for those are drawn as well
  local d="crew/$1/$2" k r a b c o more; for ((k = $3; k <= $4; k += 2)); do [ -s "$d/$(printf %04d "$k").png" ] || return 1; done; [ -s "$d-weak.npy" ] || return 1
  while read -r r a b c o more; do [ "$r/$o" = "$1/$2" ] || continue; for ((k = a; k <= b; k++)); do [ -s "$d/$(printf %04d "$k").png" ] || return 1; done; done < extra.txt; }
