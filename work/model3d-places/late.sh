#!/bin/bash
# late.sh <hour> "<place> <view>" ...   one named view of each place at a late hour, saved as <place>-l-<view>.png
cd "$(dirname "$0")/../.."; h=$1; shift; J=(); B="http://localhost:8765/realtest.html?n=10&quiet=1&js=real/places.js&js=real/places-2.js&js=real/places-3.js&js=real/places-4.js&ground=grass&gy=-.25&dpr=1"
for a in "$@"; do read -r p v t <<< "$a"; l=$(node work/model3d-places/spots.js "$p" "$h" | grep "^s-$v|"); IFS="|" read -r n vv at m <<< "$l"; J+=("$p-l-$v|$B&thing=$p&view=$vv&at=$at&$m&t=${t:-9}|1200|690"); done
bash work/lead/world/shot.sh work/model3d-places/shots "${J[@]}"
