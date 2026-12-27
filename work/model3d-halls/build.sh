#!/bin/bash
# joins the source pieces into the files the page loads. Run from the project root.
# no word: only halls-4.js (robot factory, control room). "all": the first three files too
S=work/model3d-halls/src
if [ "$1" = all ]; then
  cat $S/1-kit.js $S/2-parts.js $S/3-hall.js > web/real/halls.js
  cat $S/a-*.js > web/real/halls-2.js
  cat $S/b-*.js > web/real/halls-3.js
fi
cat $S/c-*.js > web/real/halls-4.js
for f in web/real/halls*.js; do node --check $f 2>&1 | head -5; done
wc -c web/real/halls*.js
