#!/bin/bash
# puts the pieces of places-4.js together
cd "$(dirname "$0")"; cat p4-a.js p4-b.js p4-c.js $(ls p4-d.js p4-e.js p4-f.js p4-g.js 2>/dev/null) > ../../web/real/places-4.js; echo '})();' >> ../../web/real/places-4.js; cd ../..; node -e "new Function(require('fs').readFileSync('web/real/places-4.js','utf8'))" && wc -c web/real/places-4.js
