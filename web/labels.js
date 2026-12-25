// Names round a 3D model. Each has a dot on its part, a thin line, and a name that keeps off the model and off the other names.
'use strict';
window.makeLabels = function (host) {
  const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), wrap = document.createElement('div');
  svg.setAttribute('class', 'leads'); svg.setAttribute('aria-hidden', 'true'); wrap.className = 'names'; host.append(svg, wrap);
  let list = [], stamp = 0, last = '', keep = [];
  const near = (a, r) => [Math.max(r[0], Math.min(r[0] + r[2], a[0])), Math.max(r[1], Math.min(r[1] + r[3], a[1]))];
  const cross = (a, b, c, d) => { const s = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return s(a, b, c) * s(a, b, d) < 0 && s(c, d, a) * s(c, d, b) < 0; };
  function hull(ps) { // the outline of the model on the screen
    ps = ps.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const half = q => { const o = []; for (const p of q) { while (o.length > 1 && (o[o.length - 1][0] - o[o.length - 2][0]) * (p[1] - o[o.length - 2][1]) - (o[o.length - 1][1] - o[o.length - 2][1]) * (p[0] - o[o.length - 2][0]) <= 0) o.pop(); o.push(p); } o.pop(); return o; };
    return half(ps).concat(half(ps.reverse()));
  }
  const depth = (h, x, y) => { let m = 1e9; for (let i = 0; i < h.length; i++) { const a = h[i], b = h[(i + 1) % h.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; m = Math.min(m, ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / l); } return m; }; // over 0: inside, in pixels
  const api = {
    close: false, // true when the camera is near one part: names then sit by their parts, not round the model
    set(items) {
      wrap.textContent = ''; svg.textContent = ''; stamp = 0; last = '';
      list = items.map(q => {
        const e = document.createElement(q.tap ? 'button' : 'span'); e.className = q.pin ? 'tag pin' : 'tag'; e.textContent = q.text; if (q.tap) e.addEventListener('click', () => { list.forEach(o => o.e.classList.toggle('on', o.e === e)); q.tap(); });
        const line = document.createElementNS(NS, 'path'), dot = document.createElementNS(NS, 'circle'); dot.setAttribute('r', 3.2); svg.append(line, dot); wrap.append(e);
        return { ...q, e, line, dot, w: 0 };
      });
    },
    clear() { api.set([]); },
    avoid(els) { const o = host.getBoundingClientRect(); keep = els.map(e => { const r = e.getBoundingClientRect(); return [r.left - o.left, r.top - o.top, r.width, r.height]; }); last = ''; }, // buttons on the stage
    mark(t) { list.forEach(o => o.e.classList.toggle('on', o.text === t)); },
    get count() { return list.length; },
    // cam: the camera. corners: points round the model, so names keep off it. Returns true while names still glide
    update(cam, corners, quick) {
      if (!list.length) return false;
      const W = host.clientWidth, H = host.clientHeight, px = v => { const p = v.clone().project(cam); return [(p.x * .5 + .5) * W, (-p.y * .5 + .5) * H, p.z]; };
      const sig = list.map(q => { q.a = px(q.at); return Math.round(q.a[0]) + ',' + Math.round(q.a[1]); }).join() + W + H, now = performance.now();
      if (sig !== last && (now - stamp > 140 || quick)) {
        last = sig; stamp = now; const h = hull(corners.map(px));
        for (const q of list) if (!q.w) { q.w = q.e.offsetWidth; q.h = q.e.offsetHeight; }
        const cy = h.reduce((s, p) => s + p[1], 0) / h.length;
        const price = (q, x, y, stop) => { // how good a spot is: near its part, off the model, off other names and lines
          const r = [x, y, q.w, q.h], n = near(q.a, r); let c = Math.hypot(n[0] - q.a[0], n[1] - q.a[1]) * .8;
          if (keep.some(k => x < k[0] + k[2] + 6 && k[0] < x + q.w + 6 && y < k[1] + k[3] + 6 && k[1] < y + q.h + 6)) return 1e9; if (c < 14) c += 60; if (q.to) c += .3 * Math.min(100, Math.hypot(x - q.to[0], y - q.to[1])); if (c >= stop) return c;
          const over = api.close ? 0 : 10 + Math.max(depth(h, x, y), depth(h, x + q.w, y), depth(h, x, y + q.h), depth(h, x + q.w, y + q.h), depth(h, x + q.w / 2, y + q.h / 2)); if (over > 0) c += 60 + over * 6; if (c >= stop) return c;
          for (const o of list) if (o !== q) {
            if (o.a[0] > x - 5 && o.a[0] < x + q.w + 5 && o.a[1] > y - 5 && o.a[1] < y + q.h + 5) c += 70;
            const d = o.at2; if (!d) continue; const e = d.r; if (x < e[0] + e[2] + 6 && e[0] < x + q.w + 6 && y < e[1] + e[3] + 5 && e[1] < y + q.h + 5) return 1e9;
            if (cross(q.a, n, o.a, d.n)) c += 70; const thru = (p, m, t) => cross(p, m, [t[0], t[1]], [t[0] + t[2], t[1] + t[3]]) || cross(p, m, [t[0], t[1] + t[3]], [t[0] + t[2], t[1]]);
            if (thru(q.a, n, e)) c += 130; if (thru(o.a, d.n, r)) c += 130; if (c >= stop) return c;
          }
          return c;
        };
        for (const q of list) q.out = q.a[0] < 0 || q.a[0] > W || q.a[1] < 0 || q.a[1] > H; const order = list.filter(q => !q.pin && !q.out).sort((a, b) => Math.abs(b.a[1] - cy) - Math.abs(a.a[1] - cy)); if (quick) for (const q of list) q.at2 = null; for (const q of list) if (q.out) q.at2 = null; else if (q.pin) { const r = [Math.max(4, Math.min(W - q.w - 4, q.a[0] - q.w / 2)), Math.max(4, q.a[1] - q.h - 9), q.w, q.h]; q.at2 = { r, n: near(q.a, r) }; } // a pinned name stands right over its place
        for (let pass = 0; pass < 3; pass++) for (const q of order) {
          let best = 1e9, at = null;
          if (q.at2 && pass) { best = price(q, q.at2.r[0], q.at2.r[1], 1e9); at = q.at2; }
          for (let y = 6; y <= H - q.h - 6; y += 11) for (let x = 6; x <= W - q.w - 6; x += 16) { const c = price(q, x, y, best); if (c < best) { best = c; const r = [x, y, q.w, q.h]; at = { r, n: near(q.a, r) }; } }
          q.at2 = at;
        }
        for (const q of list) { q.off = !q.at2; if (q.at2) { q.to = [q.at2.r[0], q.at2.r[1]]; if (!q.p || quick) q.p = q.to.slice(); } }
      }
      let moving = false;
      for (const q of list) {
        const show = !q.off && q.p && q.a[2] < 1; q.e.style.visibility = show ? '' : 'hidden'; q.line.style.display = q.dot.style.display = show ? '' : 'none'; if (!show) continue;
        for (const i of [0, 1]) { const d = q.to[i] - q.p[i]; if (Math.abs(d) > .4) moving = true; q.p[i] += d * .22; }
        q.e.style.transform = `translate(${q.p[0].toFixed(1)}px,${q.p[1].toFixed(1)}px)`; const n = near(q.a, [q.p[0], q.p[1], q.w, q.h]);
        q.line.setAttribute('d', `M${q.a[0].toFixed(1)} ${q.a[1].toFixed(1)}L${n[0].toFixed(1)} ${n[1].toFixed(1)}`); q.dot.setAttribute('cx', q.a[0].toFixed(1)); q.dot.setAttribute('cy', q.a[1].toFixed(1));
      }
      return moving || performance.now() - stamp < 200 && sig !== last;
    },
  };
  return api;
};
