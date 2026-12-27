// The big plants on the real land, each beside its stop. The spots come from work/lead/world/find_pads.js: level land with few roads and houses. Nobody has asked the owners; these are first picks.
// Needs places.js to places-3.js, land.js (W.level, W.keep) and way.js. A plant is only built when somebody looks at it or the cart passes by.
'use strict';
window.PLANTS = [
  // id, what, line, meter of the middle, side of the line (+1 right of increasing meters), distance from the line to the near edge, size along and away from the line
  { id: 'steel', what: 'millyard', line: 'first', m: 66937, sd: -1, gap: 200, w: 1460, d: 940 },
  { id: 'cartworks', what: 'carworks', line: 'first', m: 68937, sd: 1, gap: 40, w: 1100, d: 660 },
  { id: 'power', what: 'converter', line: 'first', m: 66817, sd: 1, gap: 104, w: 400, d: 320 },
  { id: 'lab', what: 'research', line: 'first', m: 72000, sd: -1, gap: 40, w: 680, d: 660 },
  { id: 'factorypark', what: 'factorypark', line: 'first', m: 44844, sd: -1, gap: 360, w: 1520, d: 640 },
  { id: 'hub', what: 'trainyard', line: 'first', m: 129316, sd: 1, gap: 40, w: 1260, d: 300 },
  { id: 'railhub', what: 'railhub', line: 'first', m: 125920, sd: -1, gap: 200, w: 1300, d: 330 },
  { id: 'parcels', what: 'warehouse', line: 'first', m: 131476, sd: -1, gap: 424, w: 1180, d: 740 },
  { id: 'chips', what: 'chips', line: 'first', m: 191856, sd: 1, gap: 40, w: 1420, d: 960 },
  { id: 'nuclear', what: 'nuclear', line: 'shore', m: 3580, sd: -1, gap: 85, w: 1520, d: 1120, h: 175.5, opt: { lake: false, track: false }, drop: ['port'] },
  { id: 'water', what: 'water', line: 'first', m: 193040, sd: -1, gap: 360, w: 880, d: 500 },
  { id: 'washers', what: 'appliance', line: 'toledo', m: 101035, sd: -1, gap: 40, w: 1440, d: 1020 },
  { id: 'hangar', what: 'defense', line: 'toledo', m: 142580, sd: 1, gap: 40, w: 900, d: 700 },
];
window.makePlants = function (L, W, sc, opt) {
  opt = opt || {}; const T = THREE, Q = W.quality, O = W.O, live = new Map(); W.keep = W.keep || [];
  const old = W.load, ready = new Set(), pad = p => { if (p.e != null) return p; const P = W.lines[p.line]; if (!P || P.e[Math.floor(p.m / 40)] === undefined || P.e[Math.floor(p.m / 40) + 2] === undefined) return null; const c = W.at(p.line, p.m), o = p.gap + p.d / 2; Object.assign(p, { te: c.te, tn: c.tn, e: c.e + c.tn * p.sd * o, n: c.n - c.te * p.sd * o, a: p.w / 2, b: p.d / 2 }); return p; };
  // the ground of a pad is as high as the middle of the land there, but never far from the rails
  const height = p => { const H = []; for (let u = -.9; u <= .91; u += .3) for (let v = -.9; v <= .91; v += .3) { const g = W.ground(p.e + p.te * u * p.a + p.tn * v * p.b, p.n + p.tn * u * p.a - p.te * v * p.b); if (g != null) H.push(g); } if (H.length < 40) return null; H.sort((a, b) => a - b); return H[H.length >> 1] + .2; };
  W.load = async (line, m) => { await old(line, m); const mine = []; for (const p of PLANTS) { if (p.line !== line || Math.abs(p.m - m) > 30000 || !pad(p)) continue; if (p.h == null) p.h = height(p); if (p.h == null) continue; mine.push(p); if (!ready.has(p)) { ready.add(p); W.keep.push({ e: p.e, n: p.n, te: p.te, tn: p.tn, box: [p.a + 14, p.b + 14], r: Math.hypot(p.a, p.b) + 30 }); } } if (mine.length) W.level(line, mine); };
  const build = p => { const r = ASSET[p.what](L.M, L, Object.assign({ px: Q ? 2048 : 1024 }, p.opt || {})), g = new T.Group(); for (const k of p.drop || []) if (r.spots) delete r.spots[k]; g.add(r.group); if (r.far) g.add(r.far); g.rotation.y = Math.atan2(p.tn, p.te) + (p.sd < 0 ? Math.PI : 0); g.userData.e = p.e; g.userData.n = p.n; g.position.set(p.e - O.e, p.h + .06, -(p.n - O.n)); W.root.add(g); g.updateMatrixWorld(true); if (L.near && Q) L.near(r.group); return Object.assign(r, { g, p }); };
  // make ready every plant within reach of a spot; full: the one that has to be there in full detail. Those left behind are cleared away
  W.plants = (line, m, reach, full) => { const out = []; for (const p of PLANTS) { const s = live.get(p.id), d = p.line === line ? Math.abs(p.m - m) : 1e9; if (d < (reach || 3000) && p.h != null) { const q = s || build(p); live.set(p.id, q); out.push(q); q.full = Q > 0 || p === full || p.id === full; } else if (s && d > 9000) { W.root.remove(s.g); if (s.free) s.free(); live.delete(p.id); } } return out; };
  W.plantOf = id => live.get(id);
  const t0 = W.tick; W.tick = (t, dt, cam, at, m, line) => { if (t0) t0(t, dt, cam, at, m, line); for (const s of live.values()) { const d = Math.hypot(s.g.position.x - cam.position.x, s.g.position.z - cam.position.z) - Math.max(s.p.a, s.p.b), near = s.full && d < [500, 900, 1500][Q]; s.group.visible = near; if (s.far) s.far.visible = !near && d < 7000; if (near && s.tick) s.tick(t); } };
  return W;
};
