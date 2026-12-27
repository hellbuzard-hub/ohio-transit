#!/bin/bash
# look.sh <thing> <name|view|at|more> ...   pictures of one place in the real light, into shots/
cd "$(dirname "$0")/../.."; t=$1; shift; J=(); B="http://localhost:8765/realtest.html?n=${N:-10}&quiet=1&js=real/places.js&js=real/places-2.js&js=real/places-3.js&js=real/places-4.js&thing=$t&ground=${GR:-grass}&gy=-.25&dpr=1"
for a in "$@"; do IFS="|" read -r n v at m js <<< "$a"; J+=("$t-$n|$B&view=$v&at=$at&$m|${W:-1400}|${H:-800}${js:+|$js}"); done
bash work/lead/world/shot.sh work/model3d-places/shots "${J[@]}"
