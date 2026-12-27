#!/bin/bash
# by.sh <place> ...   which parts use the most triangles
cd "$(dirname "$0")/../.."; for t in "$@"; do W=500 H=300 N=2 bash work/model3d-places/look.sh $t "by|0,20,900|0,0,0|hour=10.5&fov=46|@work/model3d-places/by.js"; done
