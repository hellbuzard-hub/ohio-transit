#!/bin/bash
# spots.sh <hours> <place> ...   every named view of these places, at these hours in turn. ONLY="air crane": just these views
cd "$(dirname "$0")/../.."; h=$1; shift; for p in "$@"; do A=(); while read -r l; do n=${l#s-}; n=${n%%|*}; if [ -z "$ONLY" ] || [[ " $ONLY " == *" $n "* ]]; then A+=("$l"); fi; done < <(node work/model3d-places/spots.js "$p" "$h"); W=${W:-1200} H=${H:-690} bash work/model3d-places/look.sh "$p" "${A[@]}"; done
