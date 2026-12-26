#!/bin/sh
# real-browser pictures through work/lead/shots.js, one browser at a time and only when 500 MB is free
# sh work/model3d-design/tools/edge.sh <out folder> "name|s=scene&at=..|width|height" ...     (run from the project's main folder)
out=$1; shift; root=$(pwd -W); sh work/model3d-design/tools/free.sh || exit 1
for j in "$@"; do set -- "$@" "${j%%|*}|file:///$root/work/model3d-design/test.html?${j#*|}"; shift; done
node work/lead/shots.js "$out" "$@"
