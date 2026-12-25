#!/usr/bin/env bash
# Build a C file into a program Node can run. This laptop has no gcc, so this borrows the C compiler inside Unity.
# Use:  bash work/lead/cc.sh in.c out.js     then:  node out.js 400
# It reads and writes files relative to the folder you run it from, like a normal program. About 15 seconds to build.
[ -f "$1" ] && [ -n "$2" ] || { echo "use: bash work/lead/cc.sh in.c out.js"; exit 2; }
base="C:/Program Files/Unity/Hub/Editor/6000.6.12f1/Editor/Data/PlaybackEngines/WebGLSupport/BuildTools/Emscripten"
[ -f "$base/emscripten/emcc.py" ] || { echo "Unity's compiler is not at $base"; exit 1; }
cfg="$(mktemp -d)"; trap 'rm -rf "$cfg"' EXIT
# FROZEN_CACHE keeps it from writing anything into the Unity folder
printf "LLVM_ROOT = r'%s/llvm'\nBINARYEN_ROOT = r'%s/binaryen'\nNODE_JS = r'C:/Program Files/nodejs/node.exe'\nCACHE = r'%s/emscripten/cache'\nFROZEN_CACHE = True\n" "$base" "$base" "$base" > "$cfg/em.py"
EM_CONFIG="$(cygpath -m "$cfg/em.py")" EMCC_SKIP_SANITY_CHECK=1 PYTHONDONTWRITEBYTECODE=1 \
  "$base/python/python.exe" -E "$base/emscripten/emcc.py" "$1" -O3 -sNODERAWFS=1 -sALLOW_MEMORY_GROWTH=1 -sEXIT_RUNTIME=1 -o "$2" \
  && echo "built $2"
