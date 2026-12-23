#!/bin/bash
# strip.sh PLACE [FOLDER [STEP [FIRST [LAST]]]]: a contact sheet of the frames filmed so far -> out/check/film-PLACE.jpg
cd "$(dirname "$0")"; f=crew/$1/${2:-film}; k=${3:-48}; a=${4:-1}; b=${5:-1199}; l=(); for ((i = a; i <= b; i += k)); do n=$(printf %04d $i); [ -s "$f/$n.png" ] && l+=(-label "$i" "$f/$n.png"); done
montage "${l[@]}" -tile "${C:-5}x" -geometry "${G:-360}x+3+3" -background black -fill white -pointsize 12 "out/check/film-$1.jpg"; echo "$((${#l[@]} / 3)) frames"
