// Triangles, names and size of every scale model on the page, without a browser. node work/model3d-design/tools/count.js [fixed=1]
'use strict';
process.argv.splice(2, 0, 'none'); const { load, build, gather } = require('./look.js'), ctx = load(), rows = [];
for (const k of Object.keys(ctx.SCENES)) { const { S, d, root } = build(ctx, k), mv = d.movers ? gather(d.movers, true).n : 0; rows.push([k, root.tris + mv, root.tris, mv, d.labels.length, d.box.join(' x '), S.view.join(' '), (S.tall || []).join(' '), S.name]); }
rows.sort((a, b) => b[1] - a[1]); for (const r of rows) console.log(String(r[1]).padStart(8), r[0].padEnd(15), `still ${r[2]}, moving ${r[3]}, ${r[4]} names, ${r[5]} ft, view ${r[6]}${r[7] ? ', phone ' + r[7] : ''}  "${r[8]}"`);
