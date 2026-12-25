// Finds track ends that stop short of the track they should join, on every 3D site. Runs inside web/worldtest.html:
// node work/lead/shots.js <out folder> "gaps|s=control&n=0|800|600|@work/lead/track_gaps.page.js"
(() => {
  const out = [];
  for (const key of Object.keys(SCENES)) {
    if (key === 'ohio') continue;
    const K = makeKit(THREE, 11), P = moreParts(K), lines = [], real = P.track, rails = P.rails;
    const take = kind => pts => lines.push({ kind, p: pts.map(q => { const w = K.px(q[0], q[1], 0); return [w[0], w[1]]; }) });
    P.track = (pts, o) => { take('ours')(pts); return real(pts, o); };
    P.rails = (pts, o) => { take('rail')(pts); return rails(pts, o); };
    let d; try { d = SCENES[key].build(K, P); } catch (e) { out.push(key + ': ' + e.message); continue; }
    const [lx, ly] = d.box, near = (q, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dy); };
    lines.forEach((L, i) => [L.p[0], L.p[L.p.length - 1]].forEach(q => {
      if (Math.abs(q[0]) > lx / 2 - 6 || Math.abs(q[1]) > ly / 2 - 6) return;                 // runs off the edge of the model: fine
      let best = 1e9; lines.forEach((M, j) => { if (j !== i && M.kind === L.kind) for (let k = 1; k < M.p.length; k++) best = Math.min(best, near(q, M.p[k - 1], M.p[k])); });
      if (best > .6) out.push(`${key} ${L.kind} end at ${q.map(v => Math.round(v))}: ${best > 9e8 ? 'no other track' : 'nearest track ' + best.toFixed(1) + ' ft away'}`);
    }));
  }
  return out.join('\n');
})()
