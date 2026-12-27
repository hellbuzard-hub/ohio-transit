#!/bin/bash
# try.sh <place> ...   builds the places in a light page and prints the counts or the full error
cd "$(dirname "$0")/../.."; L=$(printf "'%s'," "$@"); cat > work/model3d-places/try.js <<J
(async () => { while (!window.READY) await new Promise(r => setTimeout(r, 200)); const o = []; for (const n of [$L]) { try { const t = performance.now(), r = ASSET[n](L.M, L, { px: 256 }); for (const s of [0, 1.7, 63, 5000]) r.tick(s); o.push(n + ' ' + r.tris + ' far ' + r.farTris + ' calls ' + r.calls + ' ms ' + Math.round(performance.now() - t)); r.free(); } catch (e) { o.push(n + ' ERR ' + (e.stack || e.message).slice(0, 900)); } } return o.join(' ## '); })()
J
W=500 H=300 N=2 bash work/model3d-places/look.sh water "try|0,20,200|0,0,0|hour=10.5|@work/model3d-places/try.js" | head -5
