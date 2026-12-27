// The Ohio Swarm Line cart and the 40 ft box it carries, drawn to be looked at from a few feet away. Plain script for three.js r128.
// window.CART = { build, mid, far, box, boxMid, pitch, seat }   see notes.md beside this file.
// Everything is drawn in inches (the box in millimeters) and turned into meters at the end. x along the track (+x forward), y up from the
// rail head, z across (+z is the right side). The engineers' sheets use x across, y along, z up: their (x, y, z) is my (z, x, y).
(function () {
  'use strict';
  const T = window.THREE, PI = Math.PI, RAD = PI / 180, IN = .0254;
  const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, ease = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
  const mat4 = () => new T.Matrix4(), move = (x, y, z) => mat4().makeTranslation(x, y, z), flip = (x, y, z) => mat4().makeScale(x, y, z), half = () => mat4().makeRotationY(PI);
  const turnAt = (axis, a, x, y, z) => { const r = axis === 'x' ? mat4().makeRotationX(a) : axis === 'y' ? mat4().makeRotationY(a) : mat4().makeRotationZ(a); return move(x, y, z).multiply(r).multiply(move(-x, -y, -z)); };

  // ============================================================ the kit: shapes go, already placed, into one list per part and material
  const faded = (hex, w = 0) => { const c = new T.Color(hex), g = c.r * .3 + c.g * .59 + c.b * .11; c.lerp(new T.Color(g * 1.03 + .05, g * 1.01 + .045, g * .97 + .04), .1 + .32 * w); return '#' + c.getHexString(); };   // sun and wash plants take the edge off a color
  const EDGE = { BODY: [1.12, 1.7, 2.3], BODYLOW: [1.05, 1.5, 1.9], [`paint:#ffffff`]: [.86, .83, .78], dark: [2.3, 2.2, 2.05], cast: [1.5, 1.45, 1.38], plastic: [1.7, 1.7, 1.7], BOX: [1.12, 1.12, 1.1] };
  function Kit(unit) {
    const sinks = new Map(), bones = [''], stack = []; let S = null, m = mat4(), bone = 0, flex = 0, dark = 1, tint = [1, 1, 1], seed = 7;
    const k = { sinks, bones, unit }, rnd = k.rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    k.to = (part, mat, node = '') => { const key = part + '|' + mat + '|' + node; S = sinks.get(key); if (!S) sinks.set(key, S = { part, mat, node, p: [], n: [], u: [], i: [], b: [], f: [], d: [], c: [], edge: EDGE[mat] || (/^paint:#[1-5]/.test(mat) ? EDGE.dark : null) }); return k; };
    const worn = fn => { const o = tint, e = S.edge; if (e) { const f = .45 + .8 * rnd(); tint = o.map((v, i) => v * (1 + (e[i] - 1) * f)); } fn(); tint = o; };
    k.at = (mm, fn) => { stack.push(m); m = mat4().multiplyMatrices(m, mm); fn(); m = stack.pop(); return k; };
    k.bone = (name, fn) => { const o = bone; let i = bones.indexOf(name); if (i < 0) i = bones.push(name) - 1; bone = i; fn(); bone = o; return k; };
    k.flex = (w, fn) => { const o = flex; flex = w; fn(); flex = o; return k; };      // 1: rides with the frame on its springs, 0: rides with the axle
    k.dark = (d, fn) => { const o = dark; dark = d; fn(); dark = o; return k; };
    k.tint = (hex, fn) => { const o = tint, c = new T.Color(hex).convertSRGBToLinear(); tint = [c.r, c.g, c.b]; fn(); tint = o; return k; };                // another color of paint inside one white mesh
    const vert = k.vert = (x, y, z, a, b, c, u, v, raw) => {
      const e = m.elements, nx = e[0] * a + e[4] * b + e[8] * c, ny = e[1] * a + e[5] * b + e[9] * c, nz = e[2] * a + e[6] * b + e[10] * c, l = Math.hypot(nx, ny, nz) || 1;
      S.p.push(e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]);
      S.n.push(nx / l, ny / l, nz / l); S.u.push(raw ? u : u * unit, raw ? v : v * unit); S.b.push(bone); S.f.push(typeof flex === 'function' ? flex(x, y, z) : flex); S.d.push(dark); S.c.push(tint[0], tint[1], tint[2]);
      return S.p.length / 3 - 1;
    };
    const tri = k.tri = (a, b, c) => {                                              // always turned to face the way its corners' normals point
      const p = S.p, n = S.n, A = a * 3, B = b * 3, C = c * 3, ux = p[B] - p[A], uy = p[B + 1] - p[A + 1], uz = p[B + 2] - p[A + 2], vx = p[C] - p[A], vy = p[C + 1] - p[A + 1], vz = p[C + 2] - p[A + 2];
      const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; if (x * x + y * y + z * z < 1e-10) return;
      if (x * (n[A] + n[B] + n[C]) + y * (n[A + 1] + n[B + 1] + n[C + 1]) + z * (n[A + 2] + n[B + 2] + n[C + 2]) >= 0) S.i.push(a, b, c); else S.i.push(a, c, b);
    };
    const four = k.four = (a, b, c, d) => { tri(a, b, c); tri(a, c, d); };
    // a flat face: four corners, one normal
    k.face = (q, n) => { const ax = Math.abs(n[0]) > .7 ? 0 : Math.abs(n[1]) > .7 ? 1 : 2, uv = p => ax === 0 ? [p[2], p[1]] : ax === 1 ? [p[0], p[2]] : [p[0], p[1]], i = q.map(p => vert(p[0], p[1], p[2], n[0], n[1], n[2], ...uv(p))); for (let j = 1; j < i.length - 1; j++) tri(i[0], i[j], i[j + 1]); return k; };
    // a box with its edges broken by b. The flat faces keep flat normals and the narrow edge blends between them, so it shines like a rounded edge. skip: faces nobody can see, x X y Y z Z for the low and high side
    k.box = (x0, x1, y0, y1, z0, z1, b = 0, skip = '') => {
      const lo = [Math.min(x0, x1), Math.min(y0, y1), Math.min(z0, z1)], hi = [Math.max(x0, x1), Math.max(y0, y1), Math.max(z0, z1)], has = (a, s) => !skip.includes('xXyYzZ'[a * 2 + s]);
      const I = [0, 1, 2].map(a => [lo[a] + (has(a, 0) ? b : 0), hi[a] - (has(a, 1) ? b : 0)]), put = (q, a, s, u, v) => vert(q[0], q[1], q[2], a === 0 ? (s ? 1 : -1) : 0, a === 1 ? (s ? 1 : -1) : 0, a === 2 ? (s ? 1 : -1) : 0, u, v);
      for (let a = 0; a < 3; a++) for (let s = 0; s < 2; s++) if (has(a, s)) {
        const p = (a + 1) % 3, q = (a + 2) % 3, c = (i, j) => { const t = [0, 0, 0]; t[a] = s ? hi[a] : lo[a]; t[p] = I[p][i]; t[q] = I[q][j]; return put(t, a, s, a === 0 ? t[2] : t[0], a === 1 ? t[2] : t[1]); };
        four(c(0, 0), c(1, 0), c(1, 1), c(0, 1));
      }
      if (b) worn(() => {
        for (const [a, p, q] of [[0, 1, 2], [1, 2, 0], [0, 2, 1]]) for (let s = 0; s < 2; s++) for (let t = 0; t < 2; t++) if (has(a, s) && has(p, t)) {
          const A = j => { const v = [0, 0, 0]; v[a] = s ? hi[a] : lo[a]; v[p] = I[p][t]; v[q] = I[q][j]; return put(v, a, s, v[q], 0); }, B = j => { const v = [0, 0, 0]; v[p] = t ? hi[p] : lo[p]; v[a] = I[a][s]; v[q] = I[q][j]; return put(v, p, t, v[q], b); };
          four(A(0), A(1), B(1), B(0));
        }
        for (let s = 0; s < 2; s++) for (let t = 0; t < 2; t++) for (let r = 0; r < 2; r++) if (has(0, s) && has(1, t) && has(2, r)) tri(put([s ? hi[0] : lo[0], I[1][t], I[2][r]], 0, s, 0, 0), put([I[0][s], t ? hi[1] : lo[1], I[2][r]], 1, t, b, 0), put([I[0][s], I[1][t], r ? hi[2] : lo[2]], 2, r, 0, b));
      });
      return k;
    };
    const area = r => r.reduce((s, p, i) => { const q = r[(i + 1) % r.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
    const edgeN = (p, q) => { const x = q[0] - p[0], y = q[1] - p[1], l = Math.hypot(x, y) || 1; return [y / l, -x / l]; };
    const inset = (r, d) => r.map((p, i) => { const a = edgeN(r[(i + r.length - 1) % r.length], p), b = edgeN(p, r[(i + 1) % r.length]), k2 = d / Math.max(.35, 1 + a[0] * b[0] + a[1] * b[1]); return [p[0] - (a[0] + b[0]) * k2, p[1] - (a[1] + b[1]) * k2]; });
    k.inset = (r, d) => inset(area(r) < 0 ? r.slice().reverse() : r, d);
    // a flat plate cut to an outline and made t0 to t1 thick. plane 'xy': points [x, y], thick along z. 'xz': points [x, z], thick along y. 'zy': points [z, y], thick along x
    k.plate = (pts, t0, t1, plane = 'xy', o = {}) => {
      const { b = 0, holes = [], sm = 0, caps = 3 } = o, P = plane === 'xy' ? (u, v, w) => [u, v, w] : plane === 'xz' ? (u, v, w) => [u, w, v] : (u, v, w) => [w, v, u];
      const put = (u, v, w, nu, nv, nw, s, t) => { const p = P(u, v, w), n = P(nu, nv, nw); return vert(p[0], p[1], p[2], n[0], n[1], n[2], s, t); }, cs = Math.cos(sm * RAD); if (t0 > t1) [t0, t1] = [t1, t0];
      const rings = [area(pts) < 0 ? pts.slice().reverse() : pts, ...holes.map(h => area(h) > 0 ? h.slice().reverse() : h)], ins = rings.map(r => b ? inset(r, b) : r), w0 = t0 + (caps & 1 ? b : 0), w1 = t1 - (caps & 2 ? b : 0);
      rings.forEach((r, ri) => {
        const n = r.length, E = r.map((p, i) => edgeN(p, r[(i + 1) % n])), at = i => { const a = E[(i + n - 1) % n], c = E[i], d = a[0] * c[0] + a[1] * c[1]; if (sm && d > cs) { const l = Math.hypot(a[0] + c[0], a[1] + c[1]); return [[(a[0] + c[0]) / l, (a[1] + c[1]) / l], [(a[0] + c[0]) / l, (a[1] + c[1]) / l]]; } return [a, c]; };
        let s = 0; const edges = []; for (let i = 0; i < n; i++) {
          const s0 = s, j = (i + 1) % n, p = r[i], q = r[j], A = at(i)[1], B = at(j)[0], l = Math.hypot(q[0] - p[0], q[1] - p[1]);
          four(put(p[0], p[1], w0, A[0], A[1], 0, s, w0), put(q[0], q[1], w0, B[0], B[1], 0, s + l, w0), put(q[0], q[1], w1, B[0], B[1], 0, s + l, w1), put(p[0], p[1], w1, A[0], A[1], 0, s, w1));
          if (b) for (const [on, w, e, d] of [[caps & 1, w0, t0, -1], [caps & 2, w1, t1, 1]]) if (on) edges.push(() => { const P2 = ins[ri][i], Q2 = ins[ri][j]; four(put(p[0], p[1], w, A[0], A[1], 0, s0, w), put(q[0], q[1], w, B[0], B[1], 0, s0 + l, w), put(Q2[0], Q2[1], e, 0, 0, d, s0 + l, e), put(P2[0], P2[1], e, 0, 0, d, s0, e)); });
          s += l;
        }
        if (edges.length) worn(() => edges.forEach(f => f()));
      });
      if (caps) { const V2 = r => r.map(p => new T.Vector2(p[0], p[1])), f = T.ShapeUtils.triangulateShape(V2(ins[0]), ins.slice(1).map(V2)), all = [].concat(...ins); for (const [on, w, d] of [[caps & 1, t0, -1], [caps & 2, t1, 1]]) if (on) { const id = all.map(p => put(p[0], p[1], w, 0, 0, d, p[0], p[1])); for (const t of f) tri(id[t[0]], id[t[1]], id[t[2]]); } }
      return k;
    };
    // a turned part. prof: [radius, along] going up the outside. Pieces shorter than soft are broken edges and blend into their neighbors
    k.lathe = (prof, o, axis = 'y', q = {}) => {
      const { seg = 20, sm = 38, soft = .24, a0 = 0, a1 = PI * 2 } = q, neg = axis[0] === '-', ax = 'xyz'.indexOf(neg ? axis[1] : axis), p1 = (ax + 1) % 3, p2 = (ax + 2) % 3, n = prof.length - 1, N = [], L = [], cs = Math.cos(sm * RAD);
      for (let i = 0; i < n; i++) { const r = prof[i + 1][0] - prof[i][0], h = prof[i + 1][1] - prof[i][1], l = Math.hypot(r, h) || 1; L.push(l); N.push([h / l, -r / l]); }
      const join = (i, j) => { const a = N[i], c = N[j]; if (!a) return [c, c]; if (!c) return [a, a]; const A = L[i] < soft, C = L[j] < soft; if (A !== C) return A ? [c, c] : [a, a]; const d = a[0] * c[0] + a[1] * c[1]; if (d > cs) { const l = Math.hypot(a[0] + c[0], a[1] + c[1]) || 1, v = [(a[0] + c[0]) / l, (a[1] + c[1]) / l]; return [v, v]; } return [a, c]; };
      const rm = Math.max(...prof.map(p => p[0])), row = (r, h, nr, nh, v) => { const id = []; for (let s = 0; s <= seg; s++) { const t = a0 + (a1 - a0) * s / seg, c = Math.cos(t), d = Math.sin(t), P = [0, 0, 0], M = [0, 0, 0]; P[ax] = o[ax] + (neg ? -h : h); P[p1] = o[p1] + r * c; P[p2] = o[p2] + r * d; M[ax] = neg ? -nh : nh; M[p1] = nr * c; M[p2] = nr * d; id.push(vert(P[0], P[1], P[2], M[0], M[1], M[2], t * rm, v)); } return id; };
      let len = 0; for (let i = 0; i < n; i++) { const a = join(i - 1, i)[1], c = join(i, i + 1)[0], A = row(prof[i][0], prof[i][1], a[0], a[1], len), C = row(prof[i + 1][0], prof[i + 1][1], c[0], c[1], len += L[i]); for (let s = 0; s < seg; s++) four(A[s], A[s + 1], C[s + 1], C[s]); }
      return k;
    };
    k.cyl = (o, axis, r, h0, h1, q = {}) => { const b = q.b || 0, c = q.caps == null ? 3 : q.caps, p = []; if (h0 > h1) [h0, h1] = [h1, h0]; if (c & 1) { p.push([0, h0]); if (b) p.push([r - b, h0], [r, h0 + b]); else p.push([r, h0]); } else p.push([r, h0]); if (c & 2) { if (b) p.push([r, h1 - b], [r - b, h1]); else p.push([r, h1]); p.push([0, h1]); } else p.push([r, h1]); return k.lathe(p, o, axis, q); };
    k.ring = (o, axis, ri, ro, h0, h1, q = {}) => { const b = q.b || 0; return k.lathe(b ? [[ri, h0], [ro - b, h0], [ro, h0 + b], [ro, h1 - b], [ro - b, h1], [ri, h1], [ri, h0]] : [[ri, h0], [ro, h0], [ro, h1], [ri, h1], [ri, h0]], o, axis, q); };
    // a hex bolt head standing on a face. axis: the way it points
    k.bolt = (x, y, z, axis = 'y', af = 1.1, h = .55, w = 0) => {
      const neg = axis[0] === '-', ax = 'xyz'.indexOf(neg ? axis[1] : axis), p1 = (ax + 1) % 3, p2 = (ax + 2) % 3, s = neg ? -1 : 1, R = af / 1.732, a = rnd() * PI, o = [x, y, z], pt = (i, hh, r = R) => { const P = o.slice(); P[ax] += s * hh; P[p1] += r * Math.cos(a + i * PI / 3); P[p2] += r * Math.sin(a + i * PI / 3); return P; };
      if (w) { k.cyl(o, axis, w, 0, .12, { seg: 10, caps: 2 }); }
      const top = []; for (let i = 0; i < 6; i++) { const N = [0, 0, 0]; N[p1] = Math.cos(a + (i + .5) * PI / 3); N[p2] = Math.sin(a + (i + .5) * PI / 3); const A = pt(i, 0), B = pt(i + 1, 0), C = pt(i + 1, h), D = pt(i, h), v = q => vert(q[0], q[1], q[2], N[0], N[1], N[2], q[p1], q[p2] + q[ax]); four(v(A), v(B), v(C), v(D)); const M = [0, 0, 0]; M[ax] = s; top.push(vert(D[0], D[1], D[2], M[0], M[1], M[2], D[p1], D[p2])); }
      for (let i = 1; i < 5; i++) tri(top[0], top[i], top[i + 1]); return k;
    };
    k.stud = (x, y, z, axis = 'y', w = .6, h = .35) => { const neg = axis[0] === '-', a = 'xyz'.indexOf(neg ? axis[1] : axis), lo = [x - w / 2, y - w / 2, z - w / 2], hi = [x + w / 2, y + w / 2, z + w / 2], o = [x, y, z][a]; lo[a] = neg ? o - h : o; hi[a] = neg ? o : o + h; return k.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], 0, 'xXyYzZ'[a * 2 + (neg ? 1 : 0)]); };
    // hoses, cables, bars: a round section pushed along a path. w: [start, end] share of the frame's movement on its springs
    k.sweep = (pts, r, q = {}) => {
      const { seg = 6, caps = 3, w = null, fr = null } = q, P = pts.map(p => new T.Vector3(p[0], p[1], p[2])), n = P.length, D = P.map((p, i) => new T.Vector3().subVectors(P[Math.min(n - 1, i + 1)], P[Math.max(0, i - 1)]).normalize()), L = [0]; for (let i = 1; i < n; i++) L.push(L[i - 1] + P[i].distanceTo(P[i - 1]));
      let u = new T.Vector3(0, 1, 0); if (Math.abs(D[0].y) > .9) u.set(1, 0, 0); u.addScaledVector(D[0], -u.dot(D[0])).normalize(); const rows = [], old = flex;
      for (let i = 0; i < n; i++) { u.addScaledVector(D[i], -u.dot(D[i])).normalize(); const v = new T.Vector3().crossVectors(D[i], u), t = L[i] / L[n - 1], R = typeof r === 'function' ? r(t) : r, id = []; if (w) flex = mix(w[0], w[1], t); for (let s = 0; s <= seg; s++) { const a = s / seg * PI * 2, c = Math.cos(a), d = Math.sin(a), x = u.x * c + v.x * d, y = u.y * c + v.y * d, z = u.z * c + v.z * d; id.push(vert(P[i].x + x * R, P[i].y + y * R, P[i].z + z * R, x, y, z, L[i], a * R)); } rows.push(id); }
      for (let i = 0; i < n - 1; i++) for (let s = 0; s < seg; s++) four(rows[i][s], rows[i][s + 1], rows[i + 1][s + 1], rows[i + 1][s]);
      for (const [on, i, d] of [[caps & 1, 0, -1], [caps & 2, n - 1, 1]]) if (on) { if (w) flex = w[i ? 1 : 0]; const N = D[i], p = S.p, id = rows[i].slice(0, seg).map(j => { const im = [p[j * 3], p[j * 3 + 1], p[j * 3 + 2]]; const q2 = S.p.length / 3; S.p.push(...im); const e = m.elements; S.n.push(d * (e[0] * N.x + e[4] * N.y + e[8] * N.z), d * (e[1] * N.x + e[5] * N.y + e[9] * N.z), d * (e[2] * N.x + e[6] * N.y + e[10] * N.z)); S.u.push(0, 0); S.b.push(bone); S.f.push(typeof flex === 'function' ? S.f[j] : flex); S.d.push(dark); S.c.push(tint[0], tint[1], tint[2]); return q2; }); for (let j = 1; j < seg - 1; j++) tri(id[0], id[j], id[j + 1]); }
      flex = old; return k;
    };
    const thin = (P, tol) => { const keep = new Set([0, P.length - 1]), cut = (a, b) => { if (b - a < 2) return; const A = P[a], d = P[b].clone().sub(A), L = d.length() || 1; d.divideScalar(L); let m = 0, at = -1; for (let i = a + 1; i < b; i++) { const v = P[i].clone().sub(A), h = v.addScaledVector(d, -v.dot(d)).length(); if (h > m) { m = h; at = i; } } if (m > tol) { keep.add(at); cut(a, at); cut(at, b); } }; cut(0, P.length - 1); return P.filter((_, i) => keep.has(i)); };
    k.cable = (pts, r, q = {}) => k.sweep(thin(new T.CatmullRomCurve3(pts.map(p => new T.Vector3(p[0], p[1], p[2])), false, 'centripetal').getPoints((pts.length - 1) * 8), q.tol || r * .55 + .12).map(p => [p.x, p.y, p.z]), r, Object.assign({ seg: 5 }, q));
    // bar or pipe with rounded bends
    k.pipe = (pts, r, R = 1.5, q = {}) => { const o = [pts[0]], V = p => new T.Vector3(p[0], p[1], p[2]); for (let i = 1; i < pts.length - 1; i++) { const b = V(pts[i]), a = V(pts[i - 1]).sub(b), c = V(pts[i + 1]).sub(b), d = Math.min(R, a.length() * .49, c.length() * .49); a.setLength(d).add(b); c.setLength(d).add(b); for (let j = 0; j <= (q.k || 3); j++) { const t = j / (q.k || 3), x = a.clone().multiplyScalar((1 - t) * (1 - t)).addScaledVector(b, 2 * t * (1 - t)).addScaledVector(c, t * t); o.push([x.x, x.y, x.z]); } } o.push(pts[pts.length - 1]); return k.sweep(o, r, q); };
    // coil spring standing up, ends ground flat
    k.coil = (x, y0, y1, z, R, wire, turns, q = {}) => { const { step = 9, seg = 5 } = q, n = Math.round(turns * step), o = [], h = y1 - y0 - wire; for (let i = 0; i <= n; i++) { const t = i / n, c = t * turns, live = clamp((c - .75) / (turns - 1.5)), y = y0 + wire / 2 + wire * .75 * Math.min(1, c / .75) * .55 + (h - wire * .83) * live + wire * .42 * clamp((c - turns + .75) / .75), a = c * PI * 2 + (q.a || 0); o.push([x + R * Math.cos(a), y, z + R * Math.sin(a)]); } return k.sweep(o, wire / 2, { seg }); };
    // a weld bead in the corner of two plates. p, q: the corner line; a, b: the two plates' normals
    k.weld = (p, q, a, b, s = .3) => { const row = r => [[b, a], [[(a[0] + b[0]) * .66, (a[1] + b[1]) * .66, (a[2] + b[2]) * .66], [a[0] + b[0], a[1] + b[1], a[2] + b[2]]], [a, b]].map(([o, n], i) => vert(r[0] + o[0] * s, r[1] + o[1] * s, r[2] + o[2] * s, n[0], n[1], n[2], r[0] + r[2] + r[1], i * s)), A = row(p), B = row(q); for (let i = 0; i < 2; i++) four(A[i], A[i + 1], B[i + 1], B[i]); return k; };
    // a sign or a line of paint: a flat picture from the sheet. at: middle, u: the way the words run, v: up the letters
    k.sign = (r, at, u, v, w, h) => { const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], c = [[-1, -1, r[0], r[3]], [1, -1, r[2], r[3]], [1, 1, r[2], r[1]], [-1, 1, r[0], r[1]]].map(([a, b, s, t]) => vert(at[0] + u[0] * a * w / 2 + v[0] * b * h / 2, at[1] + u[1] * a * w / 2 + v[1] * b * h / 2, at[2] + u[2] * a * w / 2 + v[2] * b * h / 2, n[0], n[1], n[2], s, t, true)); four(...c); return k; };
    return k;
  }

  // ============================================================ from lists to meshes. A mesh may hold small moving pieces (bones) and pieces that stretch with the springs (flex)
  function finish(k, mats, home, shade) {
    const rigs = [], unit = k.unit; let tris = 0, draws = 0;
    for (const S of k.sinks.values()) {
      const n = S.p.length / 3; if (!n) continue; let g = S.geo, p = S.pos, idx = S.idx; if (!p) { p = S.pos = new Float32Array(n * 3); idx = S.idx = []; } const c = g ? null : new Float32Array(n * 3);
      if (!g) for (let i = 0; i < n; i++) { const x = S.p[i * 3], y = S.p[i * 3 + 1], z = S.p[i * 3 + 2], s = clamp(shade(S.part, x, y, z, S.n[i * 3], S.n[i * 3 + 1], S.n[i * 3 + 2]) * S.d[i], .06, 1); p[i * 3] = x * unit; p[i * 3 + 1] = y * unit; p[i * 3 + 2] = z * unit; c[i * 3] = s * S.c[i * 3]; c[i * 3 + 1] = s * S.c[i * 3 + 1]; c[i * 3 + 2] = s * S.c[i * 3 + 2]; if (!S.done && (S.b[i] || S.f[i])) idx.push(i); }
      S.done = true; if (!g) { g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(idx.length ? p.slice() : p, 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(S.n), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(S.u), 2)); g.setAttribute('color', new T.BufferAttribute(c, 3));
      g.setIndex(new T.BufferAttribute(n > 65535 ? new Uint32Array(S.i) : new Uint16Array(S.i), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); if (idx.length) g.boundingSphere.radius += .15; else { S.geo = g; g.userData.kept = true; } }
      const mesh = new T.Mesh(g, mats(S.mat)); mesh.name = S.part + ' ' + S.mat; mesh.receiveShadow = true; mesh.castShadow = !/SIGNS|DIRT|GLOW/.test(S.mat); if (!mesh.castShadow) { mesh.userData.noShadow = true; mesh.renderOrder = S.mat === 'GLOW' ? 3 : S.mat === 'DIRT' ? 2 : 1; } tris += S.i.length / 3; draws++;
      home(S.part, S.node, S).add(mesh);
      if (idx.length) rigs.push({ mesh, idx, p, n: S.nor || (S.nor = new Float32Array(S.n)), b: S.b, f: S.f, sign: S.node === 'axle' ? 1 : 0, uses: new Set(idx.map(i => S.b[i])), flexes: idx.some(i => S.f[i]) });
    }
    const M = {}, v = new T.Vector3();
    return {
      tris, draws,
      // list: { bone: matrix in drawing units }, drop: how far the frame has moved on its springs, meters
      pose(list, drop) {
        const ch = new Set(); for (const [name, mm] of Object.entries(list)) { const i = k.bones.indexOf(name); if (i > 0) { const e = mm.clone(); e.elements[12] *= unit; e.elements[13] *= unit; e.elements[14] *= unit; M[i] = e; ch.add(i); } } if (drop != null) M.drop = drop;
        for (const r of rigs) {
          if (!(drop != null && r.flexes) && ![...ch].some(i => r.uses.has(i))) continue; const P = r.mesh.geometry.attributes.position, N = r.mesh.geometry.attributes.normal, D = M.drop || 0;
          for (const i of r.idx) { const j = i * 3, e = M[r.b[i]]; let x = r.p[j], y = r.p[j + 1], z = r.p[j + 2]; if (e) { v.set(x, y, z).applyMatrix4(e); x = v.x; y = v.y; z = v.z; v.set(r.n[j], r.n[j + 1], r.n[j + 2]).transformDirection(e); N.array[j] = v.x; N.array[j + 1] = v.y; N.array[j + 2] = v.z; } P.array[j] = x; P.array[j + 1] = y + (r.f[i] ? r.sign ? D * r.f[i] : -D * r.f[i] : 0); P.array[j + 2] = z; }
          P.needsUpdate = true; if (ch.size) N.needsUpdate = true;
        }
      },
    };
  }
  // r.sign: a piece that hangs on the axle and stretches toward the frame moves with the frame's drop; one drawn on the frame and tied to the axle moves against it

  const twins = new WeakMap(), copyOf = m => { const u = m.userData; m.userData = {}; const c = m.clone(); m.userData = u; c.userData = u; c.onBeforeCompile = m.onBeforeCompile; return c; };
  const shaded = m => { let c = twins.get(m); if (!c) { c = copyOf(m); c.vertexColors = true; twins.set(m, c); } return c; };

  // ============================================================ lettering
  const places = (w, h, regions) => { const R = {}; for (const [name, r] of Object.entries(regions)) R[name] = [(r[0] + 1) / w, 1 - (r[1] + 1) / h, (r[0] + r[2] - 1) / w, 1 - (r[1] + r[3] - 1) / h]; return R; };
  function sheet(w, h, regions, paint, wear, seedv = 3) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); let s = seedv; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
    const text = (t, X, Y, W, H, col, o = {}) => { x.save(); x.fillStyle = col; x.font = `${o.weight || 700} ${H}px "Helvetica Neue", Arial, "Liberation Sans", sans-serif`; x.textBaseline = 'middle'; const m = x.measureText(t).width, k = Math.min(o.max || 1.15, W / m), left = o.mid ? X + (W - m * k) / 2 : X; x.translate(left, Y + H * .54); x.scale(k, 1); x.fillText(t, 0, 0); x.restore(); return m * k; };
    for (const [name, r] of Object.entries(regions)) { x.save(); x.beginPath(); x.rect(r[0], r[1], r[2], r[3]); x.clip(); x.translate(r[0], r[1]); paint[name](x, r[2], r[3], text, rnd); x.restore(); }
    x.globalCompositeOperation = 'destination-out';                                   // years of grit: specks, thin scratches, faded patches
    for (let i = 0; i < 2600 * wear; i++) { x.globalAlpha = .25 + rnd() * .7; const X = rnd() * w, Y = rnd() * h, q = rnd() * rnd() * 3.2 + .4; x.fillRect(X, Y, q * (1 + rnd() * 2), q); }
    x.lineCap = 'round'; for (let i = 0; i < 90 * wear; i++) { x.globalAlpha = .15 + rnd() * .5; x.lineWidth = .5 + rnd() * 1.4; const X = rnd() * w, Y = rnd() * h; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + (rnd() - .3) * 130, Y + (rnd() - .5) * 24); x.stroke(); }
    for (let i = 0; i < 46 * wear; i++) { const X = rnd() * w, Y = rnd() * h, q = 14 + rnd() * 80, g = x.createRadialGradient(X, Y, 0, X, Y, q); g.addColorStop(0, `rgba(0,0,0,${.1 + .22 * wear})`); g.addColorStop(1, 'rgba(0,0,0,0)'); x.globalAlpha = 1; x.fillStyle = g; x.fillRect(X - q, Y - q, 2 * q, 2 * q); }
    const map = new T.CanvasTexture(c); map.encoding = T.sRGBEncoding; map.anisotropy = 8;
    const mat = new T.MeshStandardMaterial({ map, transparent: true, roughness: .62, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, depthWrite: false, vertexColors: true }); mat.name = 'signs'; return mat;
  }
  const bolt3 = (x, X, Y, s, col) => { x.fillStyle = col; x.beginPath(); for (const [a, b] of [[.1, -1], [-.42, .16], [-.06, .1], [-.3, 1], [.44, -.2], [.06, -.12], [.42, -1]]) x.lineTo(X + a * s, Y + b * s); x.fill(); };
  const danger = (x, w, h, text, l1, l2) => { x.fillStyle = '#f6f5ef'; x.fillRect(0, 0, w, h); x.fillStyle = '#e8b60c'; x.fillRect(5, 5, w - 10, h - 10); x.fillStyle = '#15130f'; x.beginPath(); x.moveTo(h * .5, h * .12); x.lineTo(h * .92, h * .84); x.lineTo(h * .08, h * .84); x.fill(); x.fillStyle = '#e8b60c'; x.beginPath(); x.moveTo(h * .5, h * .25); x.lineTo(h * .81, h * .775); x.lineTo(h * .19, h * .775); x.fill(); bolt3(x, h * .5, h * .56, h * .19, '#15130f'); text(l1, h, h * .16, w - h - 12, h * .3, '#15130f'); text(l2, h, h * .54, w - h - 12, h * .26, '#15130f'); };

  // ============================================================ THE CART. Sizes: work/lead/car2/build.py, work/car-engineer/car.py, work/lock-engineer/lock.py
  const AX = 168, WY = 16.5, WR = 16.5, HANG = [-132, -86, -46, 0, 46, 86, 132], SEATX = 235.93, SEATZ = 44.45, FLOOR = 46, PITCH = 524 * IN;
  const RISE = 1, SINK = 2.2, WHITE = 'paint:#ffffff', DARK = 'paint:#33373a', CASTING = 'paint:#575d61';   // box floor: 47 in with no box, 46 with an empty one, 43.8 under a full one
  // soft shade worked out from where a point sits: dim between the beams and under the frame, full light on the outside
  function shadeCart(part, x, y, z, nx, ny, nz) {
    const az = Math.abs(z), ax = Math.abs(x); let s = 1;
    if (ax > 240) s = y < 30 ? .88 : 1;
    else if (az < 35.7) s = mix(.5, .84, ease(28, 45.5, y)) * (ny < -.4 ? .8 : 1) + (ny > .5 && y > 38 ? .14 : 0) + ease(196, 240, ax) * .15;
    else if (y < 26) s = mix(.52, 1, ease(36, 46.6, az)) * (ny < -.4 ? .7 : 1);
    else s = Math.abs(nz) > .6 ? mix(.96, .72, ease(42, 44.6, y)) * mix(.88, 1, ease(26.4, 30, y)) : ny < -.4 ? .62 : 1;
    if (part.startsWith('axle')) s = mix(.6, 1, ease(20, 32, az)); return s;
  }
  const mir = (k, fn) => { for (const s of [1, -1]) k.at(flip(1, 1, s), () => fn(s)); }, ends = (k, fn) => { for (const s of [1, -1]) k.at(flip(s, 1, 1), () => fn(s)); }, spun = (k, fn) => { k.at(mat4(), () => fn(1)); k.at(half(), () => fn(-1)); };
  const fan = (n, r, fn, a0 = 0) => { for (let i = 0; i < n; i++) { const a = a0 + i * PI * 2 / n; fn(r * Math.cos(a), r * Math.sin(a), i); } };

  function drawFrame(k) {
    const top = () => k.to('frame', 'BODY', 'body'), under = () => k.to('frame', 'BODYLOW', 'body'), low = x => { const a = Math.abs(x); return a <= 186 ? 26 : 26 + (a - 186) / 54 * 10; };
    mir(k, () => {                                                                 // side beam: 12 x 19 in, 1/2 in flanges, 1/4 in webs 10 in apart
      top(); k.box(-240, 240, 44.5, 45, 35.5, 47.5, .13); k.plate([[-240, 36], [-186, 26], [186, 26], [240, 36], [240, 36.5], [186, 26.5], [-186, 26.5], [-240, 36.5]], 35.5, 47.5, 'xy', { b: .13 });
      const cols = [-239.6, -213, -186]; for (let i = 1; i < 28; i++) cols.push(-186 + i * 372 / 28); cols.push(186, 213, 239.6);
      // welded thin plate is never quite flat: it dishes a hair between the stiffeners inside
      const id = cols.map((x, i) => [0, .5, 1].map((t, j) => { const y0 = low(x) + .5, bow = i > 2 && i < 30 ? ((i % 2) ? 0 : (i % 4 ? .028 : -.028)) : 0; return k.vert(x, mix(y0, 44.5, t), 46.5, bow, (j - 1) * .02, 1, x, mix(y0, 44.5, t)); }));
      for (let i = 0; i < cols.length - 1; i++) for (let j = 0; j < 2; j++) k.four(id[i][j], id[i + 1][j], id[i + 1][j + 1], id[i][j + 1]);
      k.face([[-239.6, 36.5, 36.5], [-186, 26.5, 36.5], [186, 26.5, 36.5], [239.6, 36.5, 36.5], [239.6, 44.5, 36.5], [-239.6, 44.5, 36.5]], [0, 0, -1]);
      k.weld([-239.6, 44.5, 46.5], [239.6, 44.5, 46.5], [0, -1, 0], [0, 0, 1], .32); k.weld([-186, 26.5, 46.5], [186, 26.5, 46.5], [0, 1, 0], [0, 0, 1], .32); for (const s of [1, -1]) k.weld([s * 186, 26.5, 46.5], [s * 239.6, 36.42, 46.5], [-s * .18, .98, 0], [0, 0, 1], .32);
      ends(k, () => {
        top(); k.box(239.4, 240.15, 35.6, 44.6, 36, 47, .1, 'x');                   // end plate
        k.plate([[147, 27.4], [183, 27.4], [188.5, 28.4], [188.5, 41.6], [186, 43.2], [149, 43.2], [147, 41.6]], 46.5, 46.78, 'xy', { b: .12, caps: 2 });   // doubler over the springs
        k.lathe([[2.8, 46.4], [2.8, 47.05], [2.65, 47.2], [2.05, 47.2]], [99, 35.6, 0], 'z', { seg: 16 }); k.dark(.25, () => k.lathe([[2.05, 47.2], [2.05, 40]], [99, 35.6, 0], 'z', { seg: 12 }));                                                          // lifting eye: a pipe through the beam
        for (const [x, y] of [[143.4, 41.4], [101.8, 41.4]]) k.stud(x, y, 46.5, 'z', .7, .3);
        under(); k.box(118, 130, 25, 26, 37, 46, .16, 'Y');                         // jacking pad
        for (const x of [157, 179]) k.lathe([[2.2, 25.3], [4.5, 25.3], [4.5, 26]], [x, 0, 39.5], 'y', { seg: 10 });                                                              // upper spring seats
        for (const z of [37.3, 41.3]) k.plate([[134.6, 26], [146.4, 26], [142.4, 13.8], [141.6, 11.3], [139.4, 11.3], [138.2, 13.8]], z - .25, z + .25, 'xy'); k.box(137.5, 138, 15, 26, 37.3, 41.3, 0, 'YzZ'); k.cyl([140.5, 12.65, 0], 'z', .95, 41.5, 42.3, { seg: 10, caps: 2 }); k.bolt(140.5, 12.65, 42.3, 'z', 1.3, .5);     // bracket that takes the pull of the axle arm
        k.box(192, 196, 24.5, 28, 26.2, 29.8, 0, 'Y'); k.box(193, 196, 9, 25, 26.5, 29.5, .1, 'yY'); k.plate([[195.8, 27.6], [195.8, 14], [200.4, 14], [200.4, 16]], 27.7, 28.3);      // plow leg and its gusset
        k.plate([[207.4, 0], [199.02, 47.9], [198.57, 47.9], [206.9, 0]], 7.4, 16.6, 'xz', { b: .1 }); k.plate([[207.3, 0], [198.94, 47.8], [197.69, 47.2], [205.6, 0]], 16.2, 16.6, 'xz', { b: .08, caps: 2 }); k.plate([[208.1, 0], [199.71, 47.95], [199.04, 47.85], [207.4, 0]], 5.2, 9.2, 'xz', { b: .16 }); for (const z of [9, 25, 41]) k.stud(208.13 - z * .1753, 7.6, z, 'x', 1, .45);   // snow plow: two blades, 10 degrees swept, with a bolted wear strip
      });
      top(); for (const [x, d] of [[200, 1], [190, -1], [146, 1], [136, -1]]) for (const s of [1, -1]) k.plate([[s * x, 36.5], [s * (x + d * 9), 36.5], [s * (x + d * 9), 35.2], [s * (x + d * 1.4), 27.6], [s * x, 27.6]], 41.2, 41.7, 'xz');   // corner gussets between beams
      under(); for (const x of HANG) {                                              // hangers: posts down from the beams, a tube across the bottom
        k.box(x - 1.5, x + 1.5, 9.75, 39, 32.4, 35.4, 0, 'yY'); k.box(x - 3.6, x + 3.6, 29.5, 39.6, 35.4, 36.5, 0, 'Z'); k.plate([[32.4, 9.75], [27.4, 9.75], [32.4, 14.8]], x - .2, x + .2, 'zy');
        if (x === -86) { k.box(x - 2, x + 2, 6.75, 9.75, 27.1, 35.4, 0, 'zZ'); k.box(x - 3.2, x + 3.2, 5.95, 10.9, 26.6, 27.1); for (const [a, y] of [[-2.6, 6.6], [2.6, 6.6], [-2.6, 10.2], [2.6, 10.2]]) k.stud(x + a, y, 27.1, 'z', .9, .5); }
      }
      k.box(-47.8, 131, 9.75, 12.75, 16, 19);                                 // rails the machinery stands on
    });
    ends(k, () => {
      top(); k.box(190, 200, 28, 42, -36.4, 36.4, .22, 'zZ'); k.box(136, 146, 28, 42, -36.4, 36.4, .22, 'zZ'); k.box(146, 190, 28.5, 40.5, -6, 6, .2, 'xX');
      for (const z of [35.5, -35.5]) for (const x of [190, 200, 136, 146]) k.weld([x, 28.2, z > 0 ? 36.5 : -36.5], [x, 41.9, z > 0 ? 36.5 : -36.5], [x === 200 || x === 146 ? 1 : -1, 0, 0], [0, 0, -Math.sign(z)], .35);
      for (const z of [-9.4, 9.4]) k.plate([[199.9, 28.4], [204.2, 28.4], [199.9, 41]], z - .3, z + .3, 'xy');
    });
    top(); for (const x of [-86, -46, 0, 46, 86]) k.box(x - 3, x + 3, 39, 43, -36.4, 36.4, .16, 'zZ');
    under(); for (const x of HANG) if (x !== -86) k.box(x - 2, x + 2, 6.75, 9.75, -35.4, 35.4, .14, 'zZ');
    k.box(-94, -88, 18, 24, -46.6, -24.7, .1, 'Z'); k.box(2, 8, 18, 24, 24.7, 46.6, .1, 'z');   // ducts that let a burning pack's gas out at the side
  }

  function drawSprings(k) {
    ends(k, e => mir(k, s => k.at(move(AX, 0, 0), () => {
      k.to('springs', 'paint:#2b2f31', 'axle');
      k.tint('#d8cfc4', () => {                                                    // bearing housing and its arm, one casting
        k.lathe([[5.7, 36], [5.7, 42.2], [4.95, 43.5], [3.5, 43.5]], [0, WY, 0], 'z', { seg: 20 }); fan(6, 4.3, (a, b) => k.stud(a, WY + b, 43.5, 'z', .85, .4), .5);
        k.plate([[-15.4, 11.9], [-9, 11.3], [-5, 10.2], [5, 10.2], [9, 11.3], [15.4, 11.9], [15.4, 13.4], [7.2, 13.5], [5.9, 15.4], [5.6, 18], [4, 21], [1.6, 22.5], [-1.6, 22.5], [-4, 21], [-5.6, 18], [-5.9, 15.4], [-7.2, 13.5], [-15.4, 13.4]], 36.6, 41.9, 'xy', { b: .3, sm: 34, caps: 2 });
        for (const x of [11, -11]) k.lathe([[4.55, 13.2], [4.5, 13.95], [2.4, 14]], [x, 0, 39.5], 'y', { seg: 10 });
        k.cyl([-17, 12.65, 0], 'z', 1.9, 37.9, 40.9, { seg: 10, caps: 2 }); k.bolt(-17, 12.65, 40.9, 'z', 1.3, .5); k.box(-16.2, -14, 11.7, 13.6, 37.9, 40.9, 0, 'xX'); k.plate([[-20.4, 47], [-17.6, 47], [-13, 41.5], [-13, 38], [-20.4, 41.5]], 12.1, 12.7, 'xz');
        // the short link that pulls the frame along: a rubber eye at each end, one on the axle arm, one on the frame
        k.flex(x => clamp((-17 - x) / 10.5), () => { k.pipe([[-18.6, 12.65, 39.4], [-26, 12.65, 39.4]], .95, 1, { seg: 6, caps: 0 }); k.cyl([-27.5, 12.65, 0], 'z', 1.75, 38, 40.8, { seg: 10, caps: 2 }); });
        if (e * s > 0) { k.box(-4, 4, 8.7, 10.9, 38.5, 47, .18); for (const x of [-3.4, 3.4]) k.plate([[46.2, 8.6], [48.9, 8.6], [48.9, 10], [47.6, 11.4], [46.2, 10.9]], x - .35, x + .35, 'zy'); for (const x of [-2.6, 2.6]) k.bolt(x, 8.7, 41, '-y', 1, .5); }     // foot of the power shoe
      });
      for (const x of [11, -11]) k.flex((X, y) => clamp((y - 14.2) / 10.8), () => { k.coil(x, 13.9, 25.4, 39.5, 3.5, 1.08, 5.4, { step: 8, seg: 4, a: x }); k.dark(.4, () => k.lathe([[2.5, 13.9], [2.5, 25.4]], [x, 0, 39.5], 'y', { seg: 6 })); });
      k.tint('#b9bcbd', () => { k.flex(0, () => k.lathe([[1.12, 12.7], [1.12, 17]], [-19, 0, 45.4], 'y', { seg: 10 })); k.flex(1, () => { k.lathe([[1.5, 16.8], [1.5, 23.7], [.6, 24.2], [.6, 26]], [-19, 0, 45.4], 'y', { seg: 10 }); k.lathe([[1.4, 22.9], [2.6, 26]], [0, 0, 39.5], 'y', { seg: 8 }); }); });   // damper, bump stop
    })));
  }

  const FLANGE = [[16.6, 26.69], [17.46, 27.08], [16.7, 28.1]], TREAD = [[16.7, 28.1], [16.42, 31.8], [16.1, 32.3]], WEB_OUT = [[16.1, 32.3], [14.2, 32.4], [13.2, 31.1], [10, 29.55], [6.8, 30.3], [5.8, 33.1]], WEB_IN = [[4.05, 25.9], [5.8, 25.9], [6.4, 28.2], [12.2, 28.8], [14.3, 26.69], [16.6, 26.69]];
  function drawAxle(k, part) {                                                      // drawn about its own middle, so it can roll
    mir(k, () => {
      k.to(part, 'steel', 'spin'); k.lathe(TREAD, [0, 0, 0], 'z', { seg: 40 }); k.tint('#a3978b', () => k.lathe(FLANGE, [0, 0, 0], 'z', { seg: 40 })); k.lathe([[5.3, 9.03], [10.24, 9.03], [10.24, 9.98]], [0, 0, 0], 'z', { seg: 18, sm: 20 }); k.lathe([[10.24, 11.02], [10.24, 11.97], [5.3, 11.97]], [0, 0, 0], 'z', { seg: 18, sm: 20 });
      k.tint('#77736d', () => k.cyl([0, 0, 0], 'z', 3.15, 43.6, 44.75, { seg: 16, b: .16, caps: 2 })); k.tint('#b4afa6', () => fan(3, 1.75, (a, b) => k.bolt(a, b, 44.75, 'z', 1.45, .7)));
      k.to(part, 'cast', 'spin'); k.lathe(WEB_OUT, [0, 0, 0], 'z', { seg: 20 }); k.lathe(WEB_IN, [0, 0, 0], 'z', { seg: 16 });
      k.lathe([[3.63, 0], [3.63, 8], [5.3, 9.2], [5.3, 11.8], [4.1, 13.4], [4.1, 25.9]], [0, 0, 0], 'z', { seg: 10 }); k.lathe([[4.1, 33], [4.1, 36]], [0, 0, 0], 'z', { seg: 10 });
      for (let i = 0; i < 9; i++) k.at(mat4().makeRotationZ(i * PI / 4.5 + .1), () => k.box(5.2, 9.9, -.25, .25, 9.9, 11.1, 0, 'zZx'));                                 // cooling vanes inside the disc
    });
  }

  const CASE = [[9.4, 12.6], [9.4, 20.4], [8, 23], [4.4, 25.3], [-4.6, 25.4], [-20, 22.6], [-21.3, 21], [-21.3, 12], [-20, 10.8], [-9.4, 7.7], [-4.6, 7.3], [4.4, 7.4], [8, 9.6]];
  function drawMotor(k, part) {                                                     // about the axle: x out to the end of the cart, the motor sits 15.5 in toward the middle, 17 in up
    k.to(part, CASTING, 'axle'); const mx = -15.5, my = 17, c = [mx, my, 0];
    k.lathe([[1.8, 6], [4.6, 6], [5.6, 7.9], [5.6, 9.8], [5.1, 10], [5.1, 11.6], [5.6, 11.8], [5.6, 13.6], [5.1, 13.8], [5.1, 15.4], [5.6, 15.6], [5.6, 18.05]], c, 'z', { seg: 12, sm: 30, soft: .3 });
    k.lathe([[0, 4.75], [1.75, 4.75], [1.95, 6]], c, 'z', { seg: 8 });
    k.box(mx - 4.4, mx + 3.4, my + 4.4, my + 8.6, 7.6, 15.2, 0, 'yY'); k.box(mx - 4.7, mx + 3.7, my + 8.6, my + 8.95, 7.3, 15.5, 0); for (const z of [9.1, 11.4, 13.7]) k.cyl([0, my + 6.4, z], 'x', .85, mx - 5.6, mx - 4.3, { seg: 6, caps: 1 });   // terminal box and cable glands
    k.plate(CASE, 18, 24.6, 'xy', { b: .4, sm: 50, caps: 2 }); k.plate(CASE, 18, 18.1, 'xy', { caps: 1, sm: 50 }); k.plate(k.inset(CASE, -.95), 20.95, 21.75, 'xy', { sm: 50 });
    const fl = k.inset(CASE, -.45); fl.forEach((q, i) => { const n = fl[(i + 1) % fl.length], d = Math.hypot(n[0] - q[0], n[1] - q[1]); for (let j = 0; j < Math.round(d / 11); j++) { const t = (j + .5) / Math.round(d / 11); k.stud(mix(q[0], n[0], t), mix(q[1], n[1], t), 20.95, '-z', .62, .4); } });
    k.lathe([[4.2, 17.3], [5.9, 17.3], [5.9, 18.1]], [0, WY, 0], 'z', { seg: 14 }); k.lathe([[5.9, 24.5], [5.8, 25.4], [4.2, 25.5]], [0, WY, 0], 'z', { seg: 14 }); k.lathe([[3.4, 24.5], [3.3, 25.2], [0, 25.3]], [mx, my, 0], 'z', { seg: 10 }); k.lathe([[2.6, 24.5], [2.5, 25.1], [0, 25.2]], [-9.2, 16, 0], 'z', { seg: 8 });
    for (const y of [10.6, 22.2]) k.box(-18.6, 3, y - .25, y + .25, 24.5, 25, 0, 'z'); k.cyl([6, 0, 21.4], 'y', .7, 23.4, 26.1, { seg: 6, caps: 2 }); k.bolt(-15, 10, 24.6, 'z', 1.1, .5);
    k.flex((x, y) => clamp((y - 23) / 4.5), () => { k.pipe([[-18.4, 22.6, 21.3], [-23.4, 27.2, 21.3]], .75, 1, { seg: 6, caps: 0 }); k.box(-25.6, -22.2, 26.6, 28, 19.6, 23); }); k.box(-20, -17, 21.4, 23.8, 20, 22.6);   // link that stops the case turning
  }

  function drawBrakes(k) {
    k.to('brakes', 'paint:#2e3234', 'axle');
    ends(k, () => mir(k, () => k.at(move(AX, 0, 0), () => {                         // caliper: spring pot, two arms, pads on a 520 mm disc
      const arm = [[2.6, 12.8], [8, 11.4], [15, 11.6], [19.3, 14], [19.3, 20], [15, 22.4], [8, 22.6], [2.6, 21.2]];
      for (const [a, b] of [[6.1, 7.9], [13.1, 14.9]]) k.plate(arm, a, b, 'xy', { b: a < 10 ? .25 : 0, sm: 40, caps: a < 10 ? 1 : 2 }); k.tint('#d9b38a', () => { for (const [a, b] of [[7.9, 8.98], [12.02, 13.1]]) k.plate([[2.9, 12.4], [8.6, 12], [9, 21.8], [2.9, 20.8]], a, b); });
      k.box(12.6, 18.6, 13.6, 20.4, 7.9, 13.1, 0, 'zZ'); k.lathe([[0, 3.4], [2.9, 3.4], [3.35, 3.9], [3.35, 6.2]], [15.4, 17, 0], 'z', { seg: 12 }); k.stud(15.4, 17, 3.4, '-z', 1.3, .6); 
      k.box(9.6, 15.5, 8.6, 11.9, 12.6, 18.4); k.plate([[9.6, 8.6], [15.5, 8.6], [8.4, 13.5], [6.8, 13.5]], 17.6, 18.2); k.cyl([15.4, 21, 0], 'z', .5, 2.2, 5, { seg: 6 });
    })));
    ends(k, () => mir(k, () => k.flex(1, () => {                                    // magnetic track brake, hung over the rail
      k.box(90.6, 127.4, 8.5, 10.7, 28.1, 31.4, 0, 'y'); for (let i = 0; i < 6; i++) k.box(91.3 + i * 6.05, 96.5 + i * 6.05, 6.65, 8.6, 27.9, 31.6, 0, 'Y');
      for (const [x, d] of [[90.8, -1], [127.2, 1]]) k.plate([[x, 6.8], [x + d * 1.6, 7.6], [x + d * 1.9, 9], [x, 10.9]], 28, 31.5, 'xy');
      for (const [x, p] of [[96, 87.5], [122, 130.5]]) { k.cyl([x, 0, 29.75], 'y', .55, 10.6, 12.5, { seg: 6, caps: 0 }); k.cyl([x, 0, 29.75], 'y', 1.7, 12.5, 17.6, { seg: 10, caps: 1 }); k.box(Math.min(x - 2, p), Math.max(x + 2, p), 17.6, 18.5, 28, 33.2); k.plate([[p, 18.5], [p, 24], [x, 18.5]], 32.4, 32.9); }
      k.box(106, 112, 10.7, 12.6, 28.6, 30.9, 0, 'y');
    })));
    k.flex(1, () => {                                                               // brake oil pumps, tank and valves
      k.box(120.4, 129.8, 12.8, 20.6, -30, -14, .28, 'Y'); k.box(120, 130.2, 20.6, 21.2, -30.4, -13.6); for (const z of [-26.4, -20.4]) { k.lathe([[2.4, 21.2], [2.4, 25.8], [2.1, 26.6], [0, 26.8]], [124.6, 0, z], 'y', { seg: 12 }); k.stud(124.6, 26.8, z, 'y', .8, .3); } k.box(121, 129, 13, 19.5, -13.6, -8.2); for (let i = 0; i < 3; i++) k.cyl([0, 21, -12.4 + i * 1.7], 'x', .55, 122, 126, { seg: 6 }); k.cyl([128, 0, -28], 'y', .9, 21.2, 22.4, { seg: 8, caps: 2 });
    });
  }

  function drawPack(k, part, x0, cradle) {                                          // 48 x 78 x 14 in tray with a bolted lid
    k.to(part, 'alu', 'body'); const x1 = x0 + 78; k.box(x0, x1, 13, 26.9, -24, 24, .3, 'Y'); mir(k, () => { for (let i = 0; i < 13; i++) k.box(x0 + 4 + i * 5.83 - .3, x0 + 4 + i * 5.83 + .3, 14.2, 25.6, 24, 24.7, 0, 'zyY'); for (const x of [x0 + 9, x0 + 39, x0 + 69]) k.box(x - 2, x + 2, 13, 13.6, 24, 26.4, 0, 'z'); });
    k.box(x0 - .7, x1 + .7, 26.9, 28.1, -24.7, 24.7, .2); for (let i = 0; i < 6; i++) k.box(x0 + 12 + i * 10.8 - 2.2, x0 + 12 + i * 10.8 + 2.2, 28.05, 28.5, -18.5, 18.5, .3, 'yzZ');
    for (let i = 0; i < 5; i++) for (const z of [-23.4, 23.4]) k.stud(x0 + 2.5 + i * 18.25, 28.1, z, 'y', .6, .3); for (const z of [-8, 8]) for (const x of [x0 + .4, x1 - .4]) k.stud(x, 28.1, z, 'y', .6, .3);
    for (const x of [x0 + 3.4, x1 - 3.4]) for (const z of [-21, 21]) k.box(x - 1, x + 1, 28.1, 29.6, z - .22, z + .22, 0, 'y');
    for (const z of [-8, 8]) k.lathe([[2.1, 28.1], [2.1, 28.8], [0, 28.9]], [x0 + 6, 0, z * 1.6], 'y', { seg: 10 });
    if (cradle) k.dark(.5, () => { k.box(-88, -84, 6.75, 9.75, -26.1, 26.1); mir(k, () => { k.box(x0 - 1.8, x1 + 1.8, 9.75, 12.95, 16, 19); for (const x of [x0 - 1.8, x1 + 2.1]) k.box(x - .3, x, 8.9, 13.6, 14.8, 20.2); k.box(-89.2, -82.8, 5.95, 10.9, 26.1, 26.6); }); });
    else { k.box(-41.5, -40.5, 13, 28, -27, 27, .1); mir(k, () => { for (const y of [16, 24]) k.stud(-40.5, y, 25.6, 'x', .8, .4); }); }
  }

  function drawConverter(k) {
    k.to('converter', 'paint:#c3c8c8', 'body');
    k.box(66, 90, 13, 38.2, -24, 24, .4); k.box(65.4, 90.6, 38.2, 38.9, -24.6, 24.6, .16);                     // cabinet with the four motor drives
    mir(k, () => { k.box(67.4, 88.6, 14.4, 36.8, 24, 24.5, .14, 'z'); for (const y of [18, 25.6, 33]) k.cyl([88.9, 0, 24.45], 'y', .32, y - 1.2, y + 1.2, { seg: 6 }); k.dark(.35, () => { k.box(69, 70.6, 23.6, 28, 24.5, 24.95, 0, 'z'); for (let i = 0; i < 6; i++) k.box(74, 85, 30 + i, 30.4 + i, 24.45, 24.6, 0, 'zxXyY'); }); for (const x of [69, 87]) k.box(x - 1, x + 1, 38.9, 40.6, 19.8, 20.2, 0, 'y'); });
    k.box(94, 116, 13, 31.4, -24, 24, .35); for (let i = 0; i < 16; i++) k.box(94.6, 115.4, 31.4, 33.6, -21.7 + i * 2.87, -21.3 + i * 2.87, 0, 'y'); mir(k, () => { k.box(95.4, 114.6, 14.4, 30, 24, 24.45, .14, 'z'); for (const [a, b] of [[96.6, 15.6], [113.4, 15.6], [96.6, 28.8], [113.4, 28.8]]) k.stud(a, b, 24.45, 'z', .6, .3); });
  }

  function drawCooling(k) {
    k.to('cooling', 'alu', 'body'); mir(k, () => k.box(51, 61, 14.4, 38.6, 29.6, 33, .3)); k.box(50.6, 61.4, 13, 14.4, -33, 33, .15); k.box(50.6, 61.4, 38.6, 40, -33, 33, .15); for (let i = 0; i < 20; i++) k.box(51.6, 60.4, 15 + i * 1.18, 15.24 + i * 1.18, -29.6, 29.6, 0, 'zZ'); k.dark(.3, () => k.box(55.8, 56.2, 14.4, 38.6, -29.6, 29.6, 0, 'yYzZ')); for (let i = 1; i < 8; i++) k.box(60.4, 60.7, 14.4, 38.6, -29.6 + i * 7.4 - .12, -29.6 + i * 7.4 + .12, 0, 'xyY');
    k.cyl([56, 0, 26], 'y', 1.4, 40, 41.4, { seg: 8, caps: 2 });
    k.to('cooling', 'plastic', 'body'); const hole = z => Array.from({ length: 18 }, (_, i) => [z + 12.4 * Math.cos(i * PI / 9), 26.5 + 12.2 * Math.sin(i * PI / 9)]);
    k.plate([[-32, 13.4], [32, 13.4], [32, 39.6], [-32, 39.6]], 49.4, 50, 'zy', { holes: [hole(-16), hole(16)], caps: 1 });
    for (const z of [-16, 16]) { k.lathe([[12.4, 50], [12.4, 47.2], [12.9, 47.2], [12.9, 49.5]], [0, 26.5, z], 'x', { seg: 18 }); k.lathe([[0, 46.8], [2.6, 46.8], [3, 47.2], [3, 49.2]], [0, 26.5, z], 'x', { seg: 12 });
      for (let i = 0; i < 9; i++) k.at(turnAt('x', i * PI * 2 / 9 + z, 0, 26.5, z), () => { for (const d of [1, -1]) k.face([[47.4, 29.2, z - 1.1], [48.9, 29.2, z + 1.2], [48.5, 38.3, z + 2.6], [47.6, 38.3, z - 1.2]], [-.8 * d, 0, .55 * d]); }); for (let i = 0; i < 4; i++) k.at(turnAt('x', i * PI / 2 + .4, 0, 26.5, z), () => k.box(46.9, 47.3, 29, 38.9, z - .3, z + .3, 0, 'XyY')); }
  }

  // cables lie in trays across the tops of the frame's ties, then drop in front of the inner cross beams to the motors
  function drawWiring(k) {
    k.to('wiring', 'hv', 'body'); const J = [.18, -.25, .1];
    mir(k, sd => {
      for (let i = 0; i < 3; i++) {
        const z = 17.5 + i * 2.1, t = 26.6 + i * 1.45, g = 9.1 + i * 2.3, j = J[i] * sd;    // three to each motor, none of them quite straight
        k.cable([[83, 38.6, z - 3], [84, 41.4 + j, z - 2], [89, 41.6 + j, z], [100, 38.4 + 2 * j, z + 1], [118, 36.4, z + 1.5 - j], [129, 34.4, z + 1], [133.6, 30.6, z], [138, 26.9, mix(z, g, .4)], [143.4, 25.2, mix(z, g, .8)], [147, 23.4, g]], .56, { w: [0, 1], tol: .36 });
        k.cable([[73, 38.6, z - 3], [72, 41.8, z - 1], [68, 43.6, mix(z, t, .5)], [58, 44.02, t], [46, 43.9, t]], .56, { tol: .26 }); k.cable([[-112, 43.9, t], [-122, 44, t], [-130.4, 42.6, t - 1], [-133.4, 38, t - 3], [-134, 31, mix(t, g, .4)], [-138, 26.9, mix(t, g, .6)], [-143.4, 25.2, mix(t, g, .9)], [-147, 23.4, g]], .56, { w: [0, 1], tol: .36 });
      }
      // the packs: plus on the right, minus on the left
      k.cable([[33, 28.6, 20.6], [33, 31, 20.8], [36, 34, 22.6], [42, 39, 25], [50, 43.4, 25.4], [62, 43.2, 24.4], [68, 41.6, 22], [69, 39, 21]], .62); k.cable([[-60, 28.6, 20.6], [-60, 31, 20.8], [-56, 36, 23.4], [-51, 42, 25.2], [-43, 43.8, 25.4]], .62); k.cable([[48, 43.8, 24.6], [56, 43.8, 23.2], [62, 43.2, 22.2], [66, 41.8, 21], [67.6, 39, 19]], .62);
      for (const x of [33, -60]) k.box(x - 1.6, x + 1.6, 28.1, 30.2, 18.9, 22.3, .2, 'y');
      // 800 volts to the lock at each end
      k.cable([[78, 38.8, 3.4], [80, 42, 3.6], [90, 43.8, 4], [134, 43.9, 4.6 + J[0] * sd], [186, 43.9, 4.6], [203, 43.6, 4.6], [216, 41.4, 5.2], [230, 41.8, 5.2 + J[1] * sd], [243, 44, 4.2], [254, 45, 3.2], [256.4, 45, 3]], .5, { seg: 6, tol: .16 }); k.cable([[76, 38.8, 3.4], [74, 42.6, 5], [65, 44, 10.8], [54, 43.9, 12]], .5); k.cable([[-114, 43.9, 12], [-122, 44, 11.8], [-134, 44, 9], [-186, 43.9, 4.6], [-203, 43.6, 4.6], [-216, 41.4, 5.2], [-230, 41.8, 5.2 + J[1] * sd], [-243, 44, 4.2], [-254, 45, 3.2], [-256.4, 45, 3]], .5, { seg: 6, tol: .16 });
    });
    // 1,500 volts from the shoes to the converter
    k.cable([[114, 20, 24.4], [118, 19, 28], [126, 15, 31], [134, 11, 33.4], [146, 8.6, 38], [156, 8, 42], [162, 8.6, 44.6], [165, 9.4, 46]], .75, { w: [0, 1], seg: 7, tol: .16 });
    k.cable([[112, 20, -24.4], [116, 26, -30.6], [116, 38, -31.4], [108, 43.7, -31.9], [60, 43.9, -32.2], [46, 43.9, -32.2]], .75, { seg: 7, tol: .24 }); k.cable([[-112, 43.9, -32.2], [-122, 44, -32.2], [-129.6, 40, -31], [-130, 26, -30.4], [-134, 12.6, -32.6], [-146, 8.6, -38], [-156, 8, -42], [-162, 8.6, -44.6], [-165, 9.4, -46]], .75, { w: [0, 1], seg: 7, tol: .16 });
    k.to('wiring', 'cable', 'body'); const thinQ = { seg: 4, tol: .36 };
    mir(k, s => {                                                                   // coolant hoses, control cables, brake hoses
      k.cable([[56, 16, 33], [55, 15.4, 36.6], [44, 15, 37], [30, 15, 33], [20, 15.6, 29], [17, 16.6, 25]], .7, { seg: 4 }); k.cable([[59, 35, 33], [62, 34.6, 36], [66, 32, 33], [68, 30, 28], [69, 29, 24.6]], .7);
      k.cable([[61, 17, 33], [66, 15, 36], [90, 12.4, 33], [120, 12, 30], [134, 13.6, 24], [143, 13, 14], [150, 12.4, 12]], .6, { seg: 4, w: [0, 1] }); k.cable([[-52, 22, 24.5], [-49, 21, 30], [-60, 16, 33.6], [-100, 14.6, 30.8], [-128, 14.4, 29], [-139, 13.4, 20], [-147, 12.6, 13], [-150, 12.4, 12]], .6, { seg: 4, w: [0, 1] });
      for (const [y, d] of [[43.6, 0], [42.8, .3], [42, .1]]) k.cable([[118, 26, 28], [120, 34, 31], [125, y - .4, 34.4], [134, y, 36], [170, y - .15, 36.05], [214, y, 36], [234, y - 2 - d, 34.6], [240.4, 41.6 - (43.6 - y), 34]], .3, thinQ);
      k.cable([[118, 25, 28], [112, 38, 31.4], [104, 42, 35.4], [0, 42.2, 36], [-120, 42, 36], [-214, 42.2, 36], [-236, 40.6, 34.4], [-240.4, 40, 34]], .36, thinQ);
      k.cable([[124, 20.5, -8 * s], [131, 22.4, 1], [140, 25.6, 3], [160, 26.6, 5.4], [176, 25.6, 5], [182, 23, 2.8], [183.4, 21, 2.4]], .3, { seg: 4, tol: .34, w: [0, 1] });
      k.cable([[122, 16, -8 * s], [110, 13.6, 12], [60, 13.2, 14], [-60, 13.4, 14.6], [-128, 14, 12], [-140, 24, 7], [-160, 26.6, 5.4], [-176, 25.6, 5], [-182, 23, 2.8], [-183.4, 21, 2.4]], .3, { seg: 4, tol: .34, w: [0, 1] });
      k.cable([[199.5, 36, 16 * s], [206, 33, 14], [220, 31.6, 11], [236, 34, 9.4], [247, 38.6, 7.4], [251, 40.4, 5.4]], .32, { seg: 5, tol: .12 });
    });
    k.cable([[-60, 28.4, 6], [-54, 33, 5], [-48, 36, 0], [-47, 35, -8]], .34, thinQ); k.cable([[-29, 34, -18], [-10, 34, -14], [10, 31, -8], [36, 29.4, -6], [44, 36, -8], [52, 42.4, -12], [66, 41, -13], [68, 39, -13]], .34, thinQ);
    for (const x of [150, 168, 206, -150, -168, -206]) mir(k, () => k.box(x - .3, x + .3, 41.6, 44.2, 35.9, 36.5, 0, 'Z'));   // clips
  }

  function drawShoe(k) {                                                            // one arm at each of two opposite corners. The shoe rubs the strip from below, 62 in out, 10 in up
    spun(k, s => k.bone(s > 0 ? 'shoeR' : 'shoeL', () => k.at(move(AX, 0, 0), () => {
      k.to('shoe', 'plastic', 'axle'); k.plate([[-2.7, 47.6], [-3.2, 50], [-2.2, 59.4], [-1.4, 60.2], [1.4, 60.2], [2.2, 59.4], [3.2, 50], [2.7, 47.6]], 8.3, 9.7, 'xz', { b: .3 }); for (let i = 0; i < 4; i++) k.box(-3 + i * .12, 3 - i * .12, 7.9, 10.2, 51 + i * 1.9, 51.7 + i * 1.9); k.cyl([0, 9.4, 48], 'x', 1.05, -3, 3, { seg: 10 });
      k.to('shoe', 'copper', 'axle'); k.tint('#b9a390', () => k.plate([[-8, 9.05], [-6.6, 9.6], [-5, 10], [5, 10], [6.6, 9.6], [8, 9.05], [7.8, 8.55], [5.4, 8.35], [-5.4, 8.35], [-7.8, 8.55]], 59.2, 64.9, 'xy', { b: .12, sm: 30 })); for (const x of [-1.3, 1.3]) k.bolt(x, 8.35, 60.6, '-y', .9, .4); k.cable([[2.1, 8.3, 60], [3.5, 8.4, 56], [3.75, 8.45, 52], [2.6, 8.7, 48.6]], .38, { seg: 5 }); k.box(1.4, 3, 7.95, 8.35, 59.4, 61.6);
    })));
  }

  function drawDeck(k) {
    const g = () => k.to('deck', 'galv', 'body'), st = () => k.to('deck', 'steel', 'body');
    ends(k, () => mir(k, () => {
      g(); k.box(232.4, 239.4, 45, 46, 41.3, 47.5, .16, 'y'); k.box(230.2, 241, 45, 45.3, 40.2, 47.5, 0, 'y');           // pad the box's corner stands on
      st(); k.at(move(SEATX, 0, SEATZ), () => k.plate(round(-2.2, 2.2, -1.1, 1.1, .9, 2), 46, 47.05, 'xz', { b: .08, sm: 40, caps: 2 }));
      g(); k.box(212, 226, 19.6, 20.1, 45.9, 47.9, .1); for (const x of [212, 225.5]) k.box(x, x + .5, 20, 37.6, 46.6, 47.8, 0, 'y'); for (let i = 0; i < 6; i++) k.box(213.4 + i * 2.1, 213.8 + i * 2.1, 20.1, 20.4, 46, 47.8, 0, 'yzZ'); for (const x of [212.25, 225.75]) k.stud(x, 36, 47.8, 'z', .8, .2);   // sill step
    }));
    // the turning heads that hold the box: a cone with two flat sides, wide one way so it catches when it turns
    for (const [i, e, s] of [[0, 1, 1], [1, 1, -1], [2, -1, 1], [3, -1, -1]]) st().bone('pin' + i, () => k.at(move(e * SEATX, 0, s * SEATZ), () => {
      const lay = [[2.05, 1.05, 47.1, .6], [2.05, 1.05, 47.8, .6], [1.05, .68, 49.2, .5], [.72, .42, 49.65, .4]].map(([a, b, y, r]) => [round(-a, a, -b, b, Math.min(a, b) * .85, 2), y, a, b]);
      for (let l = 0; l < 3; l++) { const [A, y0] = lay[l], [B, y1] = lay[l + 1], n = A.length; for (let j = 0; j < n; j++) { const q = (j + 1) % n, up = l === 0 ? 0 : (Math.hypot(...A[j]) - Math.hypot(...B[j])) / (y1 - y0), N = p => { const h = Math.hypot(p[0], p[1] * 1.6) || 1; return [p[0] / h, up, p[1] * 1.6 / h]; }, V = (p, y) => k.vert(p[0], y, p[1], ...N(p), p[0], y); k.four(V(A[j], y0), V(A[q], y0), V(B[q], y1), V(B[j], y1)); } }
      k.face(lay[3][0].map(p => [p[0], 49.65, p[1]]), [0, 1, 0]); k.face(lay[0][0].map(p => [p[0], 47.1, p[1]]), [0, -1, 0]);
    }));
    g(); ends(k, () => { k.box(146.2, 189.8, 42, 42.2, -35.3, 35.3, 0, 'xX'); for (const z of [-26, -13, 13, 26]) k.box(147, 189, 42.2, 42.75, z - .9, z + .9, .18, 'y'); for (const x of [152, 168, 184, 202]) k.box(x - .5, x + .5, x > 200 ? 42 : 42.2, 44.5, -5.4, 5.4, 0, 'y'); });                       // sheets over the wheels, and saddles for the two cables that cross them
    const X = 133; mir(k, () => k.box(-X, X, 43, 44.3, 7.6, 7.85, 0, 'xXy')); for (let i = 0; i <= 56; i++) k.box(-X + i * 4.745, -X + i * 4.745 + .22, 43.15, 44.2, -7.6, 7.6, 0, 'zZy'); for (const z of [-3.6, 0, 3.6]) k.box(-X, X, 43.95, 44.25, z - .12, z + .12, 0, 'xXy');                 // walkway of open grating
    mir(k, () => { k.box(-129, 62, 43, 43.12, 24.2, 33.6, 0, 'xXzZ'); for (const z of [24.2, 33.6]) k.box(-129, 62, 43, 44.5, z - .06, z + .06, 0, 'xXy'); for (let i = 0; i < 8; i++) k.box(-118 + i * 24, -117 + i * 24, 44.45, 44.65, 24.2, 33.6, 0, 'yzZ'); for (const [a, b] of [[-117, -61.4], [-61, -5.4], [-5, 51]]) { k.box(a, b, 44.6, 44.95, 23.8, 34, .14, 'y'); for (const x of [a + 9]) k.box(x - .7, x + .7, 43.4, 45.06, 23.6, 34.2, 0, 'y'); } k.box(-118, 58, 43, 44.8, 10.6, 13.4, .12, 'yxX'); });   // cable trays with their lids and straps
    k.to('deck', WHITE, 'body'); k.tint('#cfcfc7', () => ends(k, () => mir(k, () => { for (const [a, b] of [[4, 46.5], [47, 89.5], [90, 132]]) {       // side covers, in panels held by quarter-turn studs
      k.box(a, b, 12.65, 25.9, 47.5, 47.75, .1, 'z'); k.dark(.6, () => k.face([[a, 12.65, 47.5], [b, 12.65, 47.5], [b, 25.9, 47.5], [a, 25.9, 47.5]], [0, 0, -1])); k.box(a, b, 12.3, 12.75, 46.6, 47.75, 0, 'Y'); const m = (a + b) / 2; for (const y of [14.6, 23.9]) k.box(a + 2, b - 2, y - .35, y + .35, 47.75, 47.93, .15, 'zxX');
      for (const c of a > 40 && a < 60 ? [m - 9.6, m + 9.6] : [a < 40 ? m + 9.6 : m - 9.6]) for (let i = 0; i < 7; i++) { const y = 16.2 + i, w = 7.6; k.dark(.4, () => k.face([[c - w, y, 47.76], [c + w, y, 47.76], [c + w, y + .1, 47.98], [c - w, y + .1, 47.98]], [0, -1, .3])); k.face([[c - w, y + .1, 47.98], [c + w, y + .1, 47.98], [c + w, y + .72, 47.76], [c - w, y + .72, 47.76]], [0, .33, 1]); }
      k.dark(.5, () => { for (const x of [a + 1.4, m, b - 1.4]) for (const y of [13.6, 25]) k.face([[x, y - .5, 47.79], [x + .5, y, 47.79], [x, y + .5, 47.79], [x - .5, y, 47.79]], [0, 0, 1]); }); } })));
    ends(k, () => mir(k, () => {
      k.tint('#c08f1c', () => { k.pipe([[248.5, 40.2, 47.3], [248.5, 24, 47.3], [246.4, 17.6, 47.3], [242.4, 16.6, 47.3]], .42, 2, { seg: 6, k: 2 }); k.box(247.5, 249.5, 39.4, 41, 46.9, 47.9, .2, 'z'); k.box(231.6, 235.6, 37.6, 41.6, 46.4, 47.2, .15, 'z'); });   // yellow hand lever: pull to open the lock with no power. Yellow box with the red stop button
      k.tint('#16171a', () => k.pipe([[245.4, 17, 47.3], [242.2, 16.55, 47.3]], .6, 1, { seg: 6 })); k.tint('#a81d14', () => k.lathe([[1.1, 47.35], [1.28, 47.6], [1.1, 47.9], [0, 48.05]], [233.6, 39.6, 0], 'z', { seg: 12 }));
      k.tint('#3a3d3f', () => { k.box(-66.4 + 122, -57 + 122, 28.4, 30.8, 46.5, 47.2, .1, 'z'); });                                                      // radio tag the wayside readers look for
    }));
  }

  // ---- the lock, front end. Outlines [x, z] in inches from work/lock-engineer/lock.py; the back end is the same thing turned half round
  const LK = {
    floor: [[250.55, 7.09], [250.26, 6.92], [250.15, 6.6], [250.15, -6.6], [250.26, -6.92], [250.41, -7.04], [250.65, -7.1], [262, -7.1], [262, -6.1], [261.3, -6.1], [261.3, -.4], [262, -.4], [262, 7.1]],
    roof: [[250.6, 7.1], [250.3, 6.95], [250.19, 6.79], [250.15, 6.6], [250.15, -6.6], [250.26, -6.92], [250.41, -7.04], [250.65, -7.1], [262, -7.1], [262, 7.1]],
    walls: [[[250.55, 7.09], [250.26, 6.92], [250.15, 6.6], [250.15, -6.6], [250.26, -6.92], [250.41, -7.04], [250.65, -7.1], [262, -7.1], [261.1, -6.85], [257.91, -6.34], [257.14, -6.47], [256.5, -6.5], [255.86, -6.47], [254.61, -6.22], [254.01, -6.01], [252.89, -5.41], [251.9, -4.6], [251.1, -3.61], [250.65, -2.81], [250.65, 2.82], [251.09, 3.61], [251.9, 4.6], [252.38, 5.02], [253.43, 5.73], [254.61, 6.22], [255.86, 6.47], [256.5, 6.5], [257.14, 6.47], [258.39, 6.22], [259.56, 5.73], [260.62, 5.03], [261.23, 4.45], [262, 4.45], [262, 7.1]], [[262, 1.6], [261.25, 1.57], [261.28, -.26], [262, -.07]]],
    peg: [[264.45, .74], [266.71, 2.26], [268.64, 4.9], [268.69, 5.04], [268.67, 5.16], [268.33, 5.6], [267.29, 6.05], [262.3, 6.76], [262.3, 6.8], [261.4, 6.8], [261.4, .3], [262.3, .3]],
    pegWall: [[262.3, 6.76], [262.3, 6.8], [261.4, 6.8], [261.4, 5.05], [264.87, 5.05], [265.43, 5.71], [265.88, 6.04], [266.21, 6.2]], pegRib: [[268.69, 5.06], [268.64, 5.2], [268.33, 5.6], [267.29, 6.05], [262.3, 6.76], [262.3, 6.8], [261.4, 6.8], [261.4, 5.05]],
    horn: [[262.6, -9.6], [268.7, -14.2], [268.85, -14.24], [268.98, -14.16], [269.16, -13.78], [269.13, -13.62], [263.91, -7.35], [262, -7.22], [261.7, -7.01], [261.7, -6.95], [258.3, -6.95], [258.3, -7.3], [258.46, -7.3], [258.05, -7.83], [258.04, -7.96], [258.13, -8.08]],
    hook: [[259.23, -4.24], [259.1, -3.95], [258.35, -3.02], [258.1, -2.94], [257.52, -2.94], [257.3, -3.08], [257.3, -3.59], [257.1, -4.02], [256.73, -4.27], [256.05, -4.3], [255.55, -4.12], [255.27, -3.65], [255.31, -3.19], [255.63, -2.8], [256.13, -1.92], [256.6, -1.58], [257.36, -1.32], [257.82, -.71], [257.96, .1], [257.63, 1.07], [257.91, 3.45], [257.82, 4.03], [257.3, 4.7], [256.51, 4.92], [255.7, 4.68], [255.18, 4.03], [255.06, 3.45], [253.85, .88], [253.35, -1.01], [253.22, -3.5], [253.42, -4.55], [253.9, -5.33], [254.96, -6.11], [256.2, -6.33], [257.33, -6.2], [258.29, -5.69], [258.95, -4.9]] };
  const round = (x0, x1, y0, y1, r, n = 3) => { const o = []; for (const [cx, cy, a] of [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]]) for (let i = 0; i <= n; i++) { const t = (a + 90 * i / n) * RAD; o.push([cx + r * Math.cos(t), cy + r * Math.sin(t)]); } return o; };
  const HOOK = [256.5, 0], LID = [262, 46.3];
  function drawLock(k, part, n) {
    const body = () => k.to(part, DARK, 'body'), steel = () => k.to(part, 'steel', 'body'), grease = fn => k.tint('#4a3420', fn), CY = 34.5;
    body();
    // draft gear: a flange bolted to the plate on the end beam, a round housing with the rubber and steel springs, a fork and an eye
    k.plate([[-6, -4.4], [-4.4, -6], [4.4, -6], [6, -4.4], [6, 4.4], [4.4, 6], [-4.4, 6], [-6, 4.4]].map(([a, b]) => [a, b + CY]), 200, 201.25, 'zy', { b: .14, caps: 2 }); for (const a of [-4.75, 0, 4.75]) for (const b of [-4.75, 0, 4.75]) if (a || b) k.stud(201.25, CY + b * .94, a * .94, 'x', 1.31, .6);
    k.lathe([[3.9, 201.2], [3.4, 202.2], [3.4, 218.6], [4, 219.3], [3.95, 220.75], [2.6, 220.8], [2.6, 223.8], [1, 223.85]], [0, CY, 0], 'x', { seg: 18 }); fan(6, 3.3, (a, b) => k.stud(220.8, CY + a, b, 'x', .66, .4), .4);
    for (let i = 0; i < 4; i++) k.at(turnAt('x', i * PI / 2 + PI / 4, 0, CY, 0), () => k.plate([[201.25, CY + 5.6], [201.25, CY + 3.3], [208, CY + 3.3]], -.25, .25, 'xy'));
    for (const s of [1, -1]) k.plate([[223, -2.5], [227.2, -2.5], [228.8, -1.9], [229.6, 0], [228.8, 1.9], [227.2, 2.5], [223, 2.5]], CY + s * 1.4, CY + s * 2.35, 'xz', { b: .12, sm: 50, caps: s > 0 ? 2 : 1 });
    // arms and springs that hold the head in line, and the spring rest under it
    mir(k, () => { k.box(201, 237, 33.75, 35.25, 5.55, 6.55, .12, 'x'); k.cyl([235.65, CY, 0], 'z', .65, 3.8, 6.9, { seg: 10 }); });
    k.box(201, 244, 25.65, 26.55, -1.2, 1.2, .12, 'xy'); k.plate([[201.1, 26.5], [207, 26.5], [201.1, 30.4]], -.2, .2, 'xy'); k.box(241, 243, 26.55, 28.25, -1, 1); k.box(239, 244.5, 28.25, 28.75, -5, 5); k.box(233.15, 234.85, 33.26, 33.56, -3.6, 3.6);
    k.coil(234, 26.55, 33.26, 0, 1.05, .36, 4.5, { step: 8, seg: 3 });
    // neck: eye, sleeve that crumples in a hard hit, back flange
    k.lathe([[1.18, CY - .79], [2.9, CY - .79], [2.9, CY + .79], [1.18, CY + .79]], [227, 0, 0], 'y', { seg: 14 }); k.box(228.6, 231, CY - .79, CY + .79, -1.5, 1.5, 0, 'x');
    const sl = [[1.1, 240.7], [2.2, 240.75]]; for (let i = 0; i < 4; i++) sl.push([2.34, 241.7 + i * 1.9], [2.06, 242.65 + i * 1.9]); sl.push([4, 249.2], [4, 250.15]); k.lathe(sl, [0, CY, 0], 'x', { seg: 13, soft: .1, sm: 50 }); fan(6, 3.4, (a, b) => k.stud(249.35, CY + a, b, '-x', .7, .45), .5);
    // the head: a box with a hole for the neighbor's peg on one side, its own peg on the other, and a horn that steers them together
    k.plate(LK.floor, 31.3, 31.85, 'xz', { sm: 25, caps: 3 }); k.plate(LK.roof, 37.15, 37.7, 'xz', { b: .1, sm: 25, caps: 2 }); for (const w of LK.walls) k.plate(w, 31.85, 37.15, 'xz', { caps: 0, sm: 32 });
    k.plate(LK.pegWall, 33.25, 35.75, 'xz', { caps: 0, sm: 32 }); k.plate(LK.pegRib, 35.75, 36.4, 'xz', { sm: 32, caps: 1 }); k.plate(LK.pegRib, 32.6, 33.25, 'xz', { sm: 32, caps: 2 });
    k.plate(LK.horn, 31.5, 37.5, 'xz', { b: .15, sm: 25 }); k.box(258.3, 262, 33.6, 35.4, -7.35, -6.9);
    k.plate([[262, 31.15], [269.3, 23.85], [269.3, 23.25], [262, 30.3]], -9.6, -.4, 'xy', { b: .1 }); for (const z of [-6.7, -1.3]) k.plate([[258, 31.3], [262, 30.35], [268.9, 23.65], [267.5, 24], [262, 28.2], [258, 30.5]], z - .25, z + .25, 'xy'); k.box(261.3, 262, 30.4, 31.85, -6.1, -.4);
    // on the roof: gear that turns the hook, its servo motor, a sheet cover, and the plug head for power and data
    k.lathe([[3.2, 37.7], [3.05, 38.2], [3, 39.75], [2.8, 40], [1, 40]], [HOOK[0], 0, HOOK[1]], 'y', { seg: 16 }); fan(6, 2.35, (a, b) => k.stud(HOOK[0] + a, 40, b, 'y', .55, .3), .2);
    k.tint('#8d9296', () => { k.box(250.8, 253.97, 37.85, 43.35, 1.8, 4.97, .22, 'y'); k.box(251.3, 253.5, 43.35, 43.9, 2.3, 4.4, 0, 'y'); for (let i = 0; i < 3; i++) k.box(250.68, 254.1, 38.7 + i * 1.1, 39.2 + i * 1.1, 1.68, 5.09); });
    k.box(250.5, 260.1, 41.82, 41.97, -6, 1.5, 0, 'Z'); k.box(254.4, 260.1, 41.82, 41.97, 1.5, 6, 0, 'z'); for (const [x, z] of [[251, -5.4], [259.6, -5.4], [259.6, 5.4]]) { k.cyl([x, 0, z], 'y', .3, 37.7, 41.8, { seg: 6, caps: 0 }); k.stud(x, 41.97, z, 'y', .5, .25); }
    for (const z of [3.4, -4.2]) k.box(257.6, 259.6, 37.7, 43.7, z, z + .8); k.tint('#6f7377', () => { k.box(256.1, 261.7, 43.7, 46.1, -4.8, 4.8, .3); for (const z of [1.7, 3.4]) k.lathe([[.58, 261.65], [.58, 262.2], [.4, 262.22], [.4, 261.7]], [0, 45.2, z], 'x', { seg: 10 }); });
    k.tint('#c98b21', () => k.bone('lid' + n, () => { k.box(262.27, 262.42, 43.55, 46.25, -5, 5); for (const z of [-3.6, 3.6]) k.cyl([262.2, 46.3, 0], 'z', .22, z - .8, z + .8, { seg: 6 }); }));
    steel();
    k.plate(LK.peg, 36.4, 37.05, 'xz', { b: .1, sm: 32 }); k.plate(LK.peg, 31.95, 32.6, 'xz', { b: .1, sm: 32 });
    k.lathe([[.925, 228.6], [.925, 249.4]], [0, CY, 0], 'x', { seg: 14 }); k.cyl([227, 0, 0], 'y', 1.18, 31.6, 37.2, { seg: 12 }); k.cyl([227, 0, 0], 'y', 1.9, 37, 37.15, { seg: 12, caps: 2 }); mir(k, () => { k.cyl([235.65, CY, 0], 'z', .35, 1.5, 3.9, { seg: 6, caps: 0 }); k.cyl([235.65, CY, 0], 'z', .75, 1.09, 1.5, { seg: 8 }); });
    k.bone('hook' + n, () => { k.plate(LK.hook, 33.38, 35.62, 'xz', { sm: 34, caps: 2 }); k.lathe([[1, 30.9], [1, 40.9]], [HOOK[0], 0, HOOK[1]], 'y', { seg: 14 }); k.lathe([[2.6, 40.9], [2.6, 41.25], [2.45, 41.4], [1.5, 41.4]], [HOOK[0], 0, HOOK[1]], 'y', { seg: 14 }); k.box(252.9, 256.3, 40.05, 40.9, -.625, .625, .1); });
    k.bone('link' + n, () => { for (const [a, b] of [[35.72, 36.32], [32.68, 33.28]]) k.plate(round(255.5, 268.9, 2.72, 4.28, .75, 2), a, b, 'xz', { b: .07, sm: 50, caps: 2 }); k.lathe([[.7, 32.5], [.7, 36.38], [.58, 36.5], [0, 36.5]], [256.5, 0, 3.5], 'y', { seg: 10 }); k.lathe([[.75, 32.6], [.75, 36.3], [.63, 36.42], [0, 36.42]], [267.9, 0, 3.5], 'y', { seg: 12 }); });
    for (const [y, z] of [[31.58, 6.6], [31.58, -6.6], [37.42, 0]]) k.cyl([0, y, z], 'x', .45, 261.95, 262.05, { seg: 8, caps: 2 });
    for (const z of [-3.4, -1.7, 0]) k.lathe([[.34, 261.7], [.34, 262.1], [0, 262.3]], [0, 45.2, z], 'x', { seg: 8 }); for (const z of [-4.2, 4.2]) k.lathe([[.18, 261.7], [0, 262.15]], [0, 44.25, z], 'x', { seg: 6 });
    // grease squeezed out where things turn and slide
    grease(() => { k.lathe([[1.75, 41.42], [1.6, 41.5], [1.1, 41.56], [0, 41.58]], [HOOK[0] + .1, 0, .15], 'y', { seg: 9 }); k.lathe([[1.5, 37.16], [1.3, 37.32], [0, 37.36]], [227, 0, .1], 'y', { seg: 9 }); k.lathe([[2.2, 223.86], [1.5, 224.3], [.94, 224.9]], [0, CY, 0], 'x', { seg: 10 });
      k.bone('hook' + n, () => { k.lathe([[1.75, 35.63], [1.5, 35.86], [1.02, 36]], [HOOK[0], 0, 0], 'y', { seg: 9 }); }); k.bone('link' + n, () => { k.lathe([[1.05, 36.33], [.95, 36.5], [.6, 36.56]], [256.5, 0, 3.5], 'y', { seg: 8 }); k.lathe([[.77, 33.4], [.86, 34.3], [.77, 35.4]], [267.9, 0, 3.5], 'y', { seg: 10 }); }); });
  }
  // u: 0 at rest, shut, lid down. 0 to .35 the lid lifts and the hook turns 45 degrees, pushing its link out. .5 to 1 the hook springs back and pulls the neighbor's link in. 1 = locked
  const lockPose = (u, n, back) => { const open = ease(0, .35, u) - ease(.5, 1, u), H = half(), w = m => back ? half().multiply(m).multiply(H) : m; return { ['hook' + n]: w(turnAt('y', open * PI / 4, HOOK[0], 0, HOOK[1])), ['link' + n]: w(move(2.47 * open, 0, -1.03 * open)), ['lid' + n]: w(turnAt('z', ease(0, .25, u) * PI, LID[0], LID[1], 0)) }; };

  const EYES = [[31.2, 1.05], [33.9, .8]], BEAM = [37.6, 41.6], LY = 36.5;            // two cameras, two round lamps behind each front glass
  function drawSensors(k) {
    const P = () => k.to('sensors', 'plastic', 'body'), Gl = () => k.to('sensors', 'glass', 'body');
    ends(k, () => mir(k, () => {                                                    // a pod on each corner: radar behind the shell, laser scanner under it, cameras and lamps behind glass
      P(); k.plate([[240.2, 29.4], [241, 29], [254.2, 29], [257, 31.6], [257, 41.8], [254, 44], [240.2, 44]], 26, 47, 'xy', { b: .42, sm: 12 }); k.plate(round(28.5, 44.5, 32.5, 40.5, .9, 1), 256.9, 257.3, 'zy', { holes: [round(29.2, 43.8, 33.2, 39.8, .7, 1)], b: .12, caps: 2, sm: 60 });
      for (let i = 0; i < 5; i++) k.box(242.4, 252.8, 43.9, 44.6, 29.6 + i * 2.9, 30.1 + i * 2.9, 0, 'y'); k.lathe([[2.5, 27.9], [2.5, 28.9]], [250, 0, 36.5], 'y', { seg: 14 }); k.lathe([[0, 25.1], [2.2, 25.1], [2.35, 26]], [250, 0, 36.5], 'y', { seg: 14 }); k.lathe([[1.7, 44], [1.5, 45.2], [0, 45.7]], [246.5, 0, 45], 'y', { seg: 10 });
      k.dark(.45, () => { for (const [z, r] of EYES) k.lathe([[r + .3, 257.1], [r + .22, 257.72], [r - .1, 257.3]], [0, LY, z], 'x', { seg: 12, sm: 20 }); for (const z of BEAM) k.lathe([[1.9, 257.1], [1.84, 257.62], [1.6, 257.22], [0, 257.2]], [0, LY, z], 'x', { seg: 14, sm: 20 }); });
      k.lathe([[1.15, 46.9], [1.1, 47.6], [.8, 47.2]], [249.4, 37.4, 0], 'z', { seg: 12, sm: 20 }); k.cyl([0, 41.35, 36.5], 'x', .3, 256.8, 257.9, { seg: 6, caps: 2 }); for (const [x, y] of [[242, 42], [253, 41.6]]) k.stud(x, y, 47, 'z', .5, .2);
      Gl(); k.face(round(29.1, 43.9, 33.1, 39.9, .7, 1).map(([z, y]) => [257.1, y, z]), [1, 0, 0]); k.lathe([[2.3, 26], [2.3, 27.9]], [250, 0, 36.5], 'y', { seg: 14 }); for (const [z, r] of EYES) k.lathe([[r, 257.3], [r * .6, 257.52], [0, 257.6]], [0, LY, z], 'x', { seg: 10 }); k.lathe([[.85, 47.2], [.5, 47.42], [0, 47.48]], [249.4, 37.4, 0], 'z', { seg: 10 });
    }));
    P(); k.box(119, 130, 13, 26, 6, 30, .25); for (let i = 0; i < 9; i++) k.box(119.6, 129.4, 26, 27, 7.4 + i * 2.6, 7.8 + i * 2.6, 0, 'y'); for (const z of [9, 13, 17]) k.cyl([0, 24, z], 'x', .6, 130, 131, { seg: 8, caps: 2 });       // computers, set 1 and set 2
    k.box(-46.5, -30, 28, 37, -30, -6, .25); for (let i = 0; i < 9; i++) k.box(-45.8, -30.7, 37, 38, -28.6 + i * 2.6, -28.2 + i * 2.6, 0, 'y'); k.box(-46.5, -34.5, 28.4, 36.9, 4, 20, 0, 'Y'); k.box(-46.8, -34.2, 36.9, 37.4, 3.7, 20.3, .1); for (const z of [8, 16]) k.cyl([-44.6, 0, z], 'y', .5, 37.4, 38, { seg: 6, caps: 2 });
  }

  function drawLamps(k) {                                                           // round lamps made of many small lights, like the ones on new locomotives
    const dot = (y, z, r) => { const p = []; for (let i = 0; i < 6; i++) p.push([257.36, y + r * Math.cos(i * PI / 3), z + r * Math.sin(i * PI / 3)]); k.face(p, [1, 0, 0]); };
    for (const [e, m] of [[1, 'lamp'], [-1, 'tail']]) { k.to('lamps', m, 'body'); k.at(e > 0 ? mat4() : half(), () => mir(k, () => { for (const z of BEAM) { dot(LY, z, e > 0 ? .24 : .42); if (e > 0) { fan(6, .62, (a, b) => dot(LY + a, z + b, .24), .3); fan(12, 1.2, (a, b) => dot(LY + a, z + b, .24)); } else fan(6, .95, (a, b) => dot(LY + a, z + b, .42), .3); } k.box(252.6, 255.4, 40.3, 40.8, 46.9, 47.15, 0, 'z'); })); }
    k.to('lamps', 'GLOW', 'body'); for (const [e, c] of [[1, '#fff1d8'], [-1, '#ff2a14']]) k.tint(c, () => k.at(e > 0 ? mat4() : half(), () => { for (const s of [1, -1]) for (const z of BEAM) k.sign([0, 0, 1, 1], [257.85, LY, s * z], [0, 0, -1], UP, 15, 15); }));   // the soft halo a lit lamp has in the eye
  }
  let halo = null;
  function glowOf() {
    if (!halo) { const c = document.createElement('canvas'), n = c.width = c.height = 128, x = c.getContext('2d'), g = x.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); for (const [t, a] of [[0, .95], [.12, .62], [.25, .26], [.5, .07], [.8, .012], [1, 0]]) g.addColorStop(t, `rgba(255,255,255,${a})`); x.fillStyle = g; x.fillRect(0, 0, n, n); halo = new T.CanvasTexture(c); }
    const m = new T.MeshBasicMaterial({ map: halo, vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, fog: false }); m.name = 'glow'; return m;
  }

  // ---- letters and signs, painted on one canvas picture. Numbers on them are the engineers'
  const SW = 2048, SH = 1024, INK = '#ece7da', SREG = { name: [0, 0, 1480, 137], num: [0, 150, 560, 206], data: [580, 150, 700, 214], cons: [1500, 0, 420, 300], refl: [0, 370, 540, 120], haz: [560, 376, 720, 100], hv800: [0, 500, 480, 240], hv1500: [490, 500, 480, 240], clear: [980, 500, 480, 240], jack: [0, 750, 320, 120], pull: [330, 750, 320, 128], small: [660, 750, 320, 128], made: [990, 750, 350, 200], pack1: [1480, 310, 480, 240], pack2: [1480, 560, 480, 240], lift: [1480, 810, 160, 160] };
  const SR = places(SW, SH, SREG), signCache = {};
  function signsOf(M, opt) {
    const wear = opt.wear == null ? .3 : opt.wear, key = opt.number + '|' + wear; let m = signCache[key];
    if (!m) {
      const N = String(opt.number), plate = (x, w, h, back, line) => { x.fillStyle = back; x.fillRect(0, 0, w, h); if (line) { x.strokeStyle = line; x.lineWidth = 5; x.strokeRect(7, 7, w - 14, h - 14); } };
      const pack = i => (x, w, h, t) => { plate(x, w, h, '#e9e8e2', '#1b1b1a'); x.fillStyle = '#d98a12'; x.fillRect(10, 10, w - 20, 58); t('BATTERY PACK ' + i, 24, 18, w - 48, 44, '#141311', { mid: 1 }); t('800 V DC     60 kWh', 24, 86, w - 48, 40, '#141311', { mid: 1 }); t('1,945 LB', 24, 134, w - 48, 38, '#141311', { mid: 1 }); t('LOWER FROM BELOW ONLY', 24, 186, w - 48, 28, '#141311', { mid: 1, weight: 600 }); };
      m = signCache[key] = sheet(SW, SH, SREG, {
        name: (x, w, h, t) => t('OHIO SWARM LINE', 6, 4, w - 12, h - 6, INK, { mid: 1, max: 1.5 }), num: (x, w, h, t) => t(N, 4, 2, w - 8, h, INK, { mid: 1, max: 1.2 }),
        data: (x, w, h, t) => { const L = [['LD LMT', '67200 LB', '30480 KG'], ['LT WT', '31484 LB', '14281 KG'], ['NEW', 'CONTAINER 40 FT', '']]; L.forEach((r, i) => { const y = 6 + i * 70; t(r[0], 6, y, 220, 56, INK); t(r[1], 238, y, r[2] ? 220 : 456, 56, INK); if (r[2]) t(r[2], 474, y, 220, 56, INK); }); },
        cons: (x, w, h, t) => { plate(x, w, h, '#17181a', '#dedbd0'); t('CART ' + N, 22, 20, w - 44, 40, '#dedbd0', { mid: 1 }); x.fillStyle = '#dedbd0'; x.fillRect(8, 68, w - 16, 4); [['WHEELS', '33 IN'], ['MOTORS', '4 X 127 HP'], ['BATTERY', '2 X 60 KWH'], ['BRAKES', '4 DISC 4 TRACK'], ['LOCK', '50000 LB']].forEach((r, i) => { const y = 82 + i * 41; t(r[0], 22, y, 150, 28, '#dedbd0', { weight: 600 }); t(r[1], 190, y, w - 212, 28, '#dedbd0', { weight: 600 }); x.fillRect(8, y + 34, w - 16, 2); }); x.fillRect(178, 68, 3, h - 76); },
        refl: (x, w, h) => { x.fillStyle = '#cfa31a'; x.fillRect(0, 0, w, h); x.strokeStyle = 'rgba(255,240,170,.5)'; x.lineWidth = 1.6; for (let i = -h; i < w; i += 9) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + h, h); x.moveTo(i + h, 0); x.lineTo(i, h); x.stroke(); } },
        haz: (x, w, h) => { x.fillStyle = '#d8a514'; x.fillRect(0, 0, w, h); x.fillStyle = '#191917'; for (let i = -1; i < 9; i++) { x.beginPath(); x.moveTo(i * 96, h); x.lineTo(i * 96 + 48, h); x.lineTo(i * 96 + 48 + h, 0); x.lineTo(i * 96 + h, 0); x.fill(); } },
        hv800: (x, w, h, t) => danger(x, w, h, t, 'DANGER', '800 V DC'), hv1500: (x, w, h, t) => danger(x, w, h, t, 'DANGER', '1,500 V DC'),
        clear: (x, w, h, t) => { plate(x, w, h, '#d9a816', '#171613'); t('KEEP CLEAR', 26, 26, w - 52, 74, '#171613', { mid: 1 }); t('THIS CART DRIVES ITSELF', 26, 118, w - 52, 38, '#171613', { mid: 1 }); t('MOVES WITHOUT WARNING', 26, 170, w - 52, 38, '#171613', { mid: 1 }); },
        jack: (x, w, h, t) => { t('JACK', 104, 8, 200, 50, INK); t('HERE', 104, 62, 200, 50, INK); x.fillStyle = INK; x.beginPath(); x.moveTo(48, 110); x.lineTo(90, 62); x.lineTo(62, 62); x.lineTo(62, 10); x.lineTo(34, 10); x.lineTo(34, 62); x.lineTo(6, 62); x.fill(); },
        pull: (x, w, h, t) => { plate(x, w, h, '#a92a1c', '#f0ece0'); t('PULL TO', 20, 18, w - 40, 42, '#f3efe4', { mid: 1 }); t('UNLOCK', 20, 68, w - 40, 42, '#f3efe4', { mid: 1 }); }, small: (x, w, h, t) => { plate(x, w, h, '#101113', '#c9c6bc'); t(N, 24, 14, w - 48, h - 24, '#f0ede4', { mid: 1 }); },
        made: (x, w, h, t) => { plate(x, w, h, '#b9b6ab', '#23221f'); t('OHIO SWARM LINE', 22, 24, w - 44, 38, '#23221f', { mid: 1 }); t('CART ' + N, 22, 78, w - 44, 42, '#23221f', { mid: 1 }); t('BUILT IN OHIO', 22, 136, w - 44, 38, '#23221f', { mid: 1 }); for (const [a, b] of [[18, 18], [w - 18, 18], [18, h - 18], [w - 18, h - 18]]) { x.beginPath(); x.arc(a, b, 7, 0, 7); x.fillStyle = '#6d6a62'; x.fill(); } },
        pack1: pack(1), pack2: pack(2), lift: (x, w, h, t) => { t('LIFT', 6, 100, w - 12, 48, INK, { mid: 1 }); x.fillStyle = INK; x.beginPath(); x.moveTo(80, 6); x.lineTo(118, 52); x.lineTo(92, 52); x.lineTo(92, 94); x.lineTo(68, 94); x.lineTo(68, 52); x.lineTo(42, 52); x.fill(); },
      }, wear); const a = M('lamp').onBeforeCompile; if (a) m.onBeforeCompile = a;
    }
    return m;
  }
  const RIGHT = [1, 0, 0], UP = [0, 1, 0];
  function drawPlates(k) {
    k.to('plates', 'SIGNS', 'body'); const web = 46.54, on = (r, x, y, w, h, z = web) => k.sign(SR[r], [x, y, z], RIGHT, UP, w, h);
    spun(k, s => {                                                                  // the same on both sides, each read from its own side
      on('name', 0, 36, 104, 9.6); on('num', 168, 35.6, 29, 10.7, 46.83); on('num', -168, 35.6, 29, 10.7, 46.83); on('data', -124.5, 37.6, 34, 10.4); on('cons', 116, 37, 13, 9.3); on('clear', 134, 37, 13, 6.5);
      on('refl', -229, 42, 16.5, 3.7); on('refl', 76, 36, 16.5, 3.7); on('refl', -77, 36, 16.5, 3.7); on('jack', -124, 29.2, 8.4, 3.1); on('jack', 124, 29.2, 8.4, 3.1); on('lift', -90.5, 36, 4, 4); on('lift', 107.2, 38, 3.4, 3.4); on('made', 205, 34.6, 6.2, 3.5);
      on('hv1500', 204, 40.3, 7.6, 3.8); on('pull', 221, 40.9, 6.6, 2.7); on('hv800', s > 0 ? 68 : 21, 20.6, 11, 5.5, 47.78);
    });
    for (const e of [1, -1]) k.at(e > 0 ? mat4() : half(), () => {                  // the ends, read from in front
      const L = [0, 0, -1]; for (const z of [25, -25]) { const sx = Math.sign(z) * .1722, c = Math.hypot(1, sx); k.sign(SR.num, [207.44 - Math.abs(z) * .1753 + .06, 12.9, z], [sx / c, 0, -1 / c], UP, 17, 6.2); }
      for (const z of [36.5, -36.5]) { k.sign(SR.small, [255.66, 42.95, z], L, [-.806, .592, 0], 6.4, 2.5); k.sign(SR.haz, [255.7, 30.4, z], L, [.732, .681, 0], 17, 2.3); }
      k.sign(SR.hv800, [200.05, 38.6, 17], L, UP, 7, 3.5);
    });
    for (const [r, x] of [['pack1', -89], ['pack2', 7.5]]) k.bone(r === 'pack1' ? 'pack1' : null, () => { k.sign(SR[r], [x, 28.52, 6], RIGHT, [0, 0, -1], 18, 9); k.sign(SR.hv800, [x + 24, 28.52, 6], RIGHT, [0, 0, -1], 13, 6.5); });
    k.sign(SR.hv1500, [105, 22, 24.5], RIGHT, UP, 13, 6.5); k.sign(SR.hv1500, [105, 22, -24.5], [-1, 0, 0], UP, 13, 6.5); k.sign(SR.hv800, [78, 38.95, 0], RIGHT, [0, 0, -1], 13, 6.5);
  }

  // ---- dirt: one picture for all carts, laid over paint and letters as thin see-through sheets. set({ grime }) fades it from none (new) to all
  const DW = 1024, DREG = { runs: [0, 0, 1024, 180], low: [0, 190, 1024, 150], spat: [0, 350, 512, 330], rub: [520, 350, 504, 330], oil: [0, 690, 330, 330], rust: [340, 690, 330, 330], soot: [680, 690, 340, 330] }, DR = places(DW, DW, DREG); let dirtMap = null;
  function dirtOf(M, opt) {
    if (!dirtMap) {
      const blob = (x, X, Y, r, c, a) => { const g = x.createRadialGradient(X, Y, 0, X, Y, r); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(.55, `rgba(${c},${a * .55})`); g.addColorStop(1, `rgba(${c},0)`); x.fillStyle = g; x.fillRect(X - r, Y - r, 2 * r, 2 * r); }, mud = '104,88,70', rst = '96,48,24', blk = '30,27,24';
      dirtMap = sheet(DW, DW, DREG, {
        runs: (x, w, h, t, q) => { for (let i = 0; i < 150; i++) { const X = q() * w, L = 14 + q() * q() * (h - 10), W = .8 + q() * q() * 6, c = q() < .3 ? rst : q() < .5 ? blk : mud, a = .1 + q() * .34, g = x.createLinearGradient(0, 0, 0, L); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(.7, `rgba(${c},${a * .5})`); g.addColorStop(1, `rgba(${c},0)`); x.fillStyle = g; x.beginPath(); x.moveTo(X, 0); x.lineTo(X + W, 0); x.lineTo(X + W * .6 + (q() - .5) * 2, L); x.lineTo(X + W * .3, L); x.fill(); } let g = x.createLinearGradient(0, 0, 0, 34); g.addColorStop(0, `rgba(${blk},.5)`); g.addColorStop(1, `rgba(${blk},0)`); x.fillStyle = g; x.fillRect(0, 0, w, 34); g = x.createLinearGradient(0, h, 0, h - 90); g.addColorStop(0, `rgba(${mud},.62)`); g.addColorStop(.3, `rgba(${mud},.26)`); g.addColorStop(1, `rgba(${mud},0)`); x.fillStyle = g; x.fillRect(0, h - 90, w, 90); for (let i = 0; i < 60; i++) blob(x, q() * w, h - q() * q() * 80, 10 + q() * 44, mud, .05 + q() * .16); for (let i = 0; i < 26; i++) blob(x, q() * w, q() * h, 20 + q() * 70, blk, .03 + q() * .07); },
        low: (x, w, h, t, q) => { const g = x.createLinearGradient(0, h, 0, 0); g.addColorStop(0, `rgba(${mud},.8)`); g.addColorStop(.25, `rgba(${mud},.42)`); g.addColorStop(.7, `rgba(${mud},.12)`); g.addColorStop(1, `rgba(${mud},.05)`); x.fillStyle = g; x.fillRect(0, 0, w, h); for (let i = 0; i < 1500; i++) { const Y = h - q() * q() * h, r = .6 + q() * q() * 3.4; x.fillStyle = `rgba(${q() < .8 ? mud : blk},${.12 + q() * .5})`; x.beginPath(); x.ellipse(q() * w, Y, r * (1 + q()), r, q() * 3, 0, 7); x.fill(); } for (let i = 0; i < 40; i++) blob(x, q() * w, h - q() * h * .5, 14 + q() * 50, mud, .06 + q() * .2); },
        spat: (x, w, h, t, q) => { for (let i = 0; i < 2200; i++) { const a = q() * PI * 2, d = Math.pow(q(), .7) * .5, r = .5 + q() * q() * q() * 5, X = w / 2 + Math.cos(a) * d * w, Y = h * .9 - Math.abs(Math.sin(a)) * d * h * 1.7; x.fillStyle = `rgba(${q() < .7 ? mud : blk},${(.14 + q() * .5) * (1 - d * 1.5)})`; x.beginPath(); x.ellipse(X, Y, r * (1 + q() * 1.4), r, a, 0, 7); x.fill(); } for (let i = 0; i < 24; i++) blob(x, w * (.2 + .6 * q()), h * (.5 + .4 * q()), 30 + q() * 70, mud, .05 + q() * .12); },
        rub: (x, w, h, t, q) => { for (let i = 0; i < 170; i++) { const X = q() * w, Y = q() * h, L = 12 + q() * q() * 220, up = (q() - .5) * 14; x.strokeStyle = q() < .45 ? `rgba(196,190,180,${.12 + q() * .4})` : q() < .5 ? `rgba(${rst},${.15 + q() * .4})` : `rgba(${blk},${.1 + q() * .4})`; x.lineWidth = .6 + q() * q() * 4; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + L, Y + up); x.stroke(); } for (let i = 0; i < 30; i++) blob(x, q() * w, q() * h, 16 + q() * 60, q() < .5 ? mud : blk, .05 + q() * .16); },
        oil: (x, w, h, t, q) => { for (let i = 0; i < 90; i++) { const a = q() * 7, d = q() * q() * .36 * w; blob(x, w / 2 + Math.cos(a) * d, h / 2 + Math.sin(a) * d, 10 + q() * 46, blk, .14 + q() * .22); } for (let i = 0; i < 90; i++) { const a = q() * 7, d = (.15 + q() * .32) * w; x.fillStyle = `rgba(${blk},${.2 + q() * .5})`; x.beginPath(); x.arc(w / 2 + Math.cos(a) * d, h / 2 + Math.sin(a) * d, .8 + q() * 3, 0, 7); x.fill(); } },
        rust: (x, w, h, t, q) => { for (let i = 0; i < 44; i++) { const X = w * (.12 + .76 * q()), Y = h * (.05 + .4 * q() * q()), r = 5 + q() * 26; blob(x, X, Y, r, rst, .3 + q() * .4); const L = 30 + q() * 190, g = x.createLinearGradient(0, Y, 0, Y + L); g.addColorStop(0, `rgba(${rst},.4)`); g.addColorStop(1, `rgba(${rst},0)`); x.fillStyle = g; x.fillRect(X - 1 - q() * 3, Y, 2 + q() * 5, L); } },
        soot: (x, w, h, t, q) => { for (let i = 0; i < 60; i++) { const a = q() * 7, d = q() * .3 * w; blob(x, w / 2 + Math.cos(a) * d, h / 2 + Math.sin(a) * d * .8, 30 + q() * 70, q() < .5 ? blk : '70,52,38', .05 + q() * .1); } },
      }, 0).map;
    }
    const m = new T.MeshStandardMaterial({ map: dirtMap, transparent: true, roughness: .95, metalness: 0, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, depthWrite: false }), a = M('lamp').onBeforeCompile; if (a) m.onBeforeCompile = a; m.name = 'dirt'; return m;
  }
  function drawDirt(k) {
    k.to('plates', 'DIRT', 'body'); const on = (r, x, y, z, w, h, u = RIGHT, v = UP) => k.sign(DR[r], [x, y, z], u, v, w, h), L = [-1, 0, 0]; let f = 0; const way = () => (f++ % 2 ? L : RIGHT);
    // mirrored pictures would be turned to face inward, so the left-to-right turn is done on the picture itself
    const strip = (r, x, y, z, w, h) => { const q = DR[r], t = f++ % 2 ? [q[2], q[1], q[0], q[3]] : q; k.sign(t, [x, y, z], RIGHT, UP, w, h); };
    spun(k, s => {
      for (const x of [-139.5, -46.5, 46.5, 139.5]) strip('runs', x, 35.5, 46.85, 93, 18); for (const x of [-212.5, 212.5]) strip('runs', x, 40.5, 46.62, 53, 8);
      for (const x of [-111, -68.2, -25.2, 25.2, 68.2, 111]) strip('low', x, 19.3, 48.0, 42.4, 13.2); for (const x of [-168, 168]) strip('spat', x, 34.6, 46.9, 60, 17); for (const x of [-228, 221]) strip('rust', x, 40, 46.66, 14, 8.6);
      for (let i = 0; i < 6; i++) { const x = -200 + i * 80; k.sign(DR.rub, [x, 45.02, 41.5], f++ % 2 ? RIGHT : L, [0, 0, f % 2 ? 1 : -1], 80, 11.6); }
      for (const x of [-168, 168]) k.sign(DR.spat, [x, 42.23, 17.6], RIGHT, [0, 0, -1], 43, 35);
      strip('low', 248.6, 36.2, 47.03, 16.4, 14); strip('low', -248.6, 36.2, 47.03, 16.4, 14);
    });
    for (const e of [1, -1]) k.at(e > 0 ? mat4() : half(), () => {
      for (const z of [24.2, -24.2]) { const sx = Math.sign(z) * .1722, c = Math.hypot(1, sx); k.sign(DR.low, [207.44 - 24.2 * .1753 + .1, 12, z], [sx / c, 0, -1 / c], UP, 47.6, 9); k.sign(DR.low, [208.1 - 24.2 * .1753 + .1, 7.3, z], [sx / c, 0, -1 / c], UP, 47.6, 4); }
      for (const z of [36.5, -36.5]) { k.sign(DR.low, [257.02, 36.6, z], [0, 0, -1], UP, 20.4, 10); k.sign(DR.soot, [247.5, 44.05, z], [0, 0, -1], [-1, 0, 0], 20, 13); }
      k.sign(DR.oil, [256.5, 37.73, 0], RIGHT, [0, 0, -1], 11, 13); k.sign(DR.rub, [256.1, 34.5, 7.16], RIGHT, UP, 11.4, 6.2); k.sign(DR.rust, [256.1, 34.5, -7.16], L, UP, 11.4, 6.2); k.sign(DR.low, [258.9, 46.13, 0], [0, 0, -1], [1, 0, 0], 9.2, 5.4); k.sign(DR.rust, [265.4, 34.5, -10.75], [-.692, 0, .722], UP, 9, 5.8); k.sign(DR.oil, [194.6, 42.05, 0], RIGHT, [0, 0, -1], 9, 26); k.sign(DR.soot, [200.06, 35, 0], [0, 0, -1], UP, 60, 13.6);
    });
    for (const x of [-89, 7.5]) k.bone(x < -80 ? 'pack1' : null, () => k.sign(DR.rub, [x, 28.56, 0], RIGHT, [0, 0, -1], 76, 46)); k.sign(DR.soot, [78, 38.98, 0], RIGHT, [0, 0, -1], 24, 48);
  }

  // ============================================================ the detailed cart
  const ORDER = ['frame', 'springs', 'axle1', 'axle2', 'motor1', 'motor2', 'motor3', 'motor4', 'brakes', 'pack1', 'pack2', 'converter', 'cooling', 'wiring', 'shoe', 'deck', 'lock1', 'lock2', 'sensors', 'lamps', 'plates'];
  let cartKit = null;
  function drawCart() {
    const k = Kit(IN); drawFrame(k); drawSprings(k); drawAxle(k, 'axle1'); drawAxle(k, 'axle2');
    [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(([e, s], i) => k.at(flip(e, 1, s), () => k.at(move(AX, 0, 0), () => drawMotor(k, 'motor' + (i + 1)))));
    drawBrakes(k); drawPack(k, 'pack1', -128, true); drawPack(k, 'pack2', -31.5, false); drawConverter(k); drawCooling(k); drawWiring(k); drawShoe(k); drawDeck(k); drawLock(k, 'lock1', 'A'); k.at(half(), () => drawLock(k, 'lock2', 'B')); drawSensors(k); drawLamps(k); drawPlates(k); drawDirt(k); return k;
  }
  // lamps belong to one cart, so each cart can switch its own
  const lampOf = (m, red) => { const c = copyOf(m); c.userData = { on: m.emissiveIntensity || 1 }; if (c.emissive && !c.emissive.r) c.emissive.setRGB(1, red ? .04 : .93, red ? .02 : .8); c.color.setRGB(red ? .22 : .5, red ? .012 : .52, red ? .012 : .54); c.roughness = .16; c.metalness = red ? .1 : .35; return c; };
  function rig(k, M, opt, order, shade) {
    const own = {}, group = new T.Group(), parts = {}, nodes = {}, bodies = [], spins = [], W = opt.wear;
    const mats = n => n === 'BODY' ? shaded(M('paint:' + faded(opt.paint, W), W)) : n === 'BODYLOW' ? shaded(M('paint:' + faded(opt.paint, W), Math.min(1, (W || 0) + .4 * Math.min(1, (W || 0) * 3)))) : n === DARK ? shaded(M(DARK, Math.min(1, (W || 0) * 1.3))) : n === 'DIRT' ? own.dirt || (own.dirt = dirtOf(M, opt)) : n === 'GLOW' ? own.glow || (own.glow = glowOf()) : n === 'SIGNS' ? signsOf(M, opt) : n === 'lamp' || n === 'tail' ? own[n] || (own[n] = lampOf(M(n, W), n === 'tail')) : shaded(M(n, W));
    for (const n of order) { const g = parts[n] = new T.Group(); g.name = n; group.add(g); }
    const home = (part, node) => { const key = part + '|' + node; if (nodes[key]) return nodes[key]; if (node !== 'body' && node !== 'spin') return parts[part]; const g = new T.Group(); g.name = key; parts[part].add(g); if (node === 'body') bodies.push(g); else { g.position.set((part === 'axle2' ? -1 : 1) * AX * IN, WY * IN, 0); spins.push(g); } return nodes[key] = g; };
    const f = finish(k, mats, home, shade), seat = new T.Group(); seat.name = 'seat'; group.add(seat);
    return { group, parts, nodes, bodies, spins, own, f, seat, move(D) { for (const b of bodies) b.position.y = D; seat.position.y = FLOOR * IN + D; }, light(v) { for (const n of ['lamp', 'tail']) if (own[n]) own[n].emissiveIntensity = own[n].userData.on * v; if (own.glow) own.glow.opacity = .75 * v; }, dirt(v) { if (own.dirt) own.dirt.opacity = v; } };
  }
  const travel = q => (RISE - (RISE + SINK) * q) * IN;                              // squat 0..1 to meters of spring travel
  function build(M, opt) {
    opt = Object.assign({ number: 2417, paint: '#c9502c', wear: .3 }, opt); const k = cartKit || (cartKit = drawCart()), r = rig(k, M, opt, ORDER, shadeCart), { group, parts, nodes, f, seat } = r, st = {}, PACK = nodes['pack1|body'];
    const set = s => {
      const was = Object.assign({}, st); Object.assign(st, s); const list = {}, ch = n => n in s && s[n] !== was[n]; let drop = null;
      if (ch('roll')) for (const a of r.spins) a.rotation.z = -(st.roll / (WR * IN)) % (PI * 2);
      if (ch('squat')) { drop = travel(st.squat); r.move(drop); }
      if (ch('lockFront')) Object.assign(list, lockPose(st.lockFront, 'A', false)); if (ch('lockRear')) Object.assign(list, lockPose(st.lockRear, 'B', true));
      if (ch('pins') || ch('slide')) { const a = (st.pins || 0) * (1 - ease(0, .08, st.slide || 0)) * PI / 2; [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(([e, z], i) => list['pin' + i] = turnAt('y', a, e * SEATX, 0, z * SEATZ)); }
      const fold = (v, z) => turnAt('x', -(1 - clamp(v)) * PI / 2 * z, 0, 9.4, 48 * z); if (ch('shoe')) list.shoeR = fold(st.shoe, 1); if (ch('shoeLeft')) list.shoeL = fold(st.shoeLeft, -1);
      if (ch('lamps')) r.light(st.lamps); if (ch('grime')) r.dirt(clamp(st.grime)); if (ch('pack')) list.pack1 = move(0, -PACKDROP * ease(0, 1, st.pack), 0);
      if (drop != null || Object.keys(list).length) f.pose(list, drop); if (PACK && (ch('pack') || drop != null)) PACK.position.y = r.move.last = travel(st.squat || 0) - PACKDROP * ease(0, 1, st.pack || 0) * IN;
      return api;
    };
    const api = { group, parts, set, seat, state: st, tris: f.tris, draws: f.draws }; set({ roll: 0, squat: 0, lockFront: 0, lockRear: 0, pins: 0, slide: 0, shoe: 0, shoeLeft: 0, lamps: 0, pack: 0, grime: opt.grime == null ? Math.min(1, opt.wear * 2.2) : opt.grime }); return api;
  }
  const PACKDROP = 64;                                                              // the worn pack goes straight down on a lift table, 64 in, into the pit

  // ============================================================ THE BOX: a 40 ft high-cube container, in millimeters. x along (doors at the back, -x), y up from under its corner castings
  const BL = 6096, BW = 1219, BH = 2896, OUT = BW - 10, DEEP = 36, WALL0 = 164, WALL1 = BH - 64, SIDEX = BL - 118;
  const zigzag = (len, a, s, b, depth, n) => { const p = a + b + 2 * s, x0 = -(n * p + a) / 2, o = [[-len, 0], [x0 + a, 0]]; for (let i = 0; i < n; i++) { const x = x0 + a + i * p; o.push([x + s, -depth], [x + s + b, -depth], [x + 2 * s + b, 0]); if (i < n - 1) o.push([x + 2 * s + b + a, 0]); } o.push([len, 0]); return o; };
  const SIDE = zigzag(SIDEX, 72, 68, 70, DEEP, 42), ROOF = zigzag(BL - 100, 91, 13.5, 91, 20, 56), NOSE = zigzag(BW - 98, 110, 18, 104, 45.6, 8), LEAF = zigzag(1222, 170, 44, 214, 34, 5);
  // pressed sheet: a bent line pushed along. at(s, d, h): place, nrm(a, b): direction. r: how round the bends are
  function press(k, line, h0, h1, at, nrm, r, back) {
    const n = line.length - 1, N = [], L = []; for (let i = 0; i < n; i++) { const a = line[i + 1][0] - line[i][0], b = line[i + 1][1] - line[i][1], l = Math.hypot(a, b); L.push(l); N.push(back ? [b / l, -a / l] : [-b / l, a / l]); }
    const put = (s, d, m, len) => [h0, h1].map(h => { const p = at(s, d, h), q = nrm(m[0], m[1]); return k.vert(p[0], p[1], p[2], q[0], q[1], q[2], len, h); }); let prev = null, len = 0;
    for (let i = 0; i < n; i++) { const [a, b] = [line[i], line[i + 1]], t0 = i && r ? Math.min(.4, r / L[i]) : 0, t1 = i < n - 1 && r ? 1 - Math.min(.4, r / L[i]) : 1, A = put(mix(a[0], b[0], t0), mix(a[1], b[1], t0), N[i], len), B = put(mix(a[0], b[0], t1), mix(a[1], b[1], t1), N[i], len + L[i]); if (prev && r) k.four(prev[0], A[0], A[1], prev[1]); k.four(A[0], B[0], B[1], A[1]); prev = B; len += L[i]; }
  }
  // paint on pressed sheet follows its bends. s0..s1 along the bent line, h0..h1 the other way. turn: the words run along h instead
  function decal(k, line, s0, s1, h0, h1, at, nrm, r, lift, turn, rev) {
    for (let i = 0; i < line.length - 1; i++) { const [a, b] = [line[i], line[i + 1]], x0 = Math.max(s0, a[0]), x1 = Math.min(s1, b[0]); if (x1 - x0 < .5) continue; const l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l], D = x => a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) + lift, id = [];
      for (const [x, h] of [[x0, h0], [x1, h0], [x1, h1], [x0, h1]]) { let f = (x - s0) / (s1 - s0), g = (h - h0) / (h1 - h0); if (rev) { if (turn) g = 1 - g; else f = 1 - f; } const p = at(x, D(x), h), q = nrm(m[0], m[1]); id.push(k.vert(p[0], p[1], p[2], q[0], q[1], q[2], turn ? mix(r[0], r[2], g) : mix(r[0], r[2], f), turn ? mix(r[3], r[1], f) : mix(r[3], r[1], g), true)); } k.four(...id); }
  }
  const sideAt = (s, d, h) => [s, h, OUT + d], sideN = (a, b) => [a, 0, b], roofAt = (s, d, h) => [s, BH - 8 + d, h], roofN = (a, b) => [a, b, 0], noseAt = (s, d, h) => [BL - 14 + d, h, s], noseN = (a, b) => [b, 0, a], leafX = -(BL - 80), leafAt = (s, d, h) => [leafX - d, 1462 + s, h], leafN = (a, b) => [-b, a, 0];
  const HINGE = [-(BL - 46), 1139], RODS = [[262, 1], [846, -1]], RODX = -(BL - 46);

  function drawBox(k) {
    const paint = () => k.to('box', 'BOX', ''), zinc = () => k.to('box', 'galv', ''), both = fn => { k.at(mat4(), () => fn(1)); k.at(flip(1, 1, -1), () => fn(-1)); };
    paint();
    for (const sx of [1, -1]) for (const sz of [1, -1]) for (const top of [0, 1]) k.at(top ? move(0, BH, 0).multiply(flip(sx, -1, sz)) : flip(sx, 1, sz), () => {     // eight corner castings with their holes
      const x0 = BL - 178, z0 = BW - 162, cx = BL - 89, cz = BW - 81, q = (a, b, c, d) => [[a, c], [b, c], [b, d], [a, d]];
      k.plate(q(x0, BL, 0, 118), BW - 28, BW, 'xy', { holes: [round(cx - 39.5, cx + 39.5, 34, 85, 25, 2)], b: 5, caps: 2, sm: 50 }); k.plate(q(z0, BW, 0, 118), BL - 28, BL, 'zy', { holes: [round(cz - 39.5, cz + 39.5, 34, 85, 25, 2)], b: 5, caps: 2, sm: 50 }); k.plate(q(x0, BL, z0, BW), 0, 28, 'xz', { holes: [round(cx - 62.2, cx + 62.2, cz - 31.7, cz + 31.7, 31, 2)], caps: 1, sm: 50 });
      k.box(x0, BL - 20, 20, 118, z0, BW - 20, 0, 'XyZ'); k.dark(.1, () => k.box(x0 + 10, BL - 40, 34, 110, z0 + 10, BW - 40, 0, 'xYz'));
    });
    both(() => {
      k.box(-(BL - 178), BL - 178, 18, WALL0, BW - 56, BW - 7, 5); k.box(-(BL - 178), BL - 178, BH - 66, BH - 6, BW - 67, BW - 7, 7);                   // side rails
      for (const x of [BL - 126, -(BL - 8)]) k.box(x, x + 118, 118, BH - 118, BW - 104, BW - 7, 8, 'yY');                                               // corner posts
      press(k, SIDE, WALL0, WALL1, sideAt, sideN, 5); press(k, SIDE, WALL0, WALL1, (s, d, h) => [s, h, OUT + d - 2], sideN, 0, true);                          // walls, outside and inside
      k.box(-(BL - 300), BL - 300, WALL0 - .5, WALL0 + 5, OUT - 40, OUT - 3, 0, 'yxXzZ');
      for (const x of [BL - 310, -(BL - 120)]) k.box(x, x + 190, BH - 7, BH - 3, BW - 330, BW - 120, 0, 'y');                                     // doubler plates on the roof by the castings
      for (const x of [-5210, 5106]) { k.box(x, x + 208, 2624, 2738, OUT - 34, OUT + 7, 9, 'z'); k.dark(.3, () => { for (let i = 0; i < 5; i++) k.box(x + 24 + i * 34, x + 40 + i * 34, 2644, 2718, OUT + 6, OUT + 7.6, 0, 'z'); }); }   // vents
    });
    press(k, ROOF, -(BW - 66), BW - 66, roofAt, roofN, 0); press(k, ROOF, -(BW - 66), BW - 66, (s, d, h) => [s, BH - 10 + d, h], roofN, 0, true); press(k, NOSE, 150, BH - 64, noseAt, noseN, 4); press(k, NOSE, 150, BH - 64, (s, d, h) => [BL - 16 + d, h, s], noseN, 0, true);
    k.box(BL - 70, BL - 7, 18, 152, -(BW - 162), BW - 162, 6, 'zZ'); k.box(BL - 70, BL - 7, BH - 66, BH - 6, -(BW - 162), BW - 162, 6, 'zZ');              // front end rails
    k.box(-(BL - 7), -(BL - 138), 18, 146, -(BW - 162), BW - 162, 6, 'zZ'); k.box(-(BL - 7), -(BL - 130), BH - 118, BH - 6, -(BW - 162), BW - 162, 6, 'zZ'); k.box(-(BL + 1), -(BL - 8), BH - 26, BH - 20, -(BW - 170), BW - 170); k.box(-(BL - 22), -(BL - 90), 146, 152, -1090, 1090);   // sill, header, rain lip
    // floor from below: C-shaped cross members, and the tunnel for a truck's gooseneck at the front
    const TX = BL - 3315; for (let x = -5900; x < TX - 60; x += 305) { k.box(x, x + 5, 18, 140, -(BW - 56), BW - 56, 0, 'zZY'); k.box(x, x + 45, 18, 23, -(BW - 56), BW - 56, 0, 'zZ'); } both(() => { for (let x = TX; x < BL - 120; x += 304) { k.box(x, x + 5, 18, 140, 515, BW - 56, 0, 'ZY'); k.box(x, x + 45, 18, 23, 515, BW - 56, 0, 'Z'); } k.box(TX - 10, BL - 70, 18, 132, 503, 515, 0, 'Y'); }); k.box(TX - 10, BL - 70, 126, 132, -515, 515, 0, 'zZ'); k.box(TX - 15, TX - 10, 18, 140, -(BW - 56), BW - 56, 0, 'zZ');
    k.to('box', 'wood', ''); k.box(-(BL - 132), BL - 66, 140, 168, -(BW - 58), BW - 58, 0, 'xXzZ');
    // doors: two leaves, four lock rods, sixteen hinges' worth of steel
    both(sd => {
      const nm = sd > 0 ? 'R' : 'L'; paint(); for (const y of [420, 1080, 1760, 2430]) { for (const d of [-62, 48]) k.box(-(BL - 14), -(BL - 78), y + d, y + d + 14, 1112, 1160); }
      k.bone('leaf' + nm, () => {
        paint(); const a = leafX, b = leafX + 50; for (const [z0, z1] of [[8, 74], [1040, 1112]]) k.box(a, b, 158, 2768, z0, z1, 6); k.box(a, b, 158, 242, 74, 1040, 6, 'zZ'); k.box(a, b, 2684, 2768, 74, 1040, 6, 'zZ');
        press(k, LEAF, 74, 1040, leafAt, leafN, 5); press(k, LEAF, 74, 1040, (s, d, h) => [leafX - d + 2, 1462 + s, h], leafN, 0, true);
        for (const y of [420, 1080, 1760, 2430]) k.box(-(BL - 66), leafX, y - 40, y + 44, 965, 1112, 3, 'X');
        k.to('box', 'rubber', ''); for (const [z0, z1] of [[2, 9], [1111, 1123]]) k.box(a + 6, b + 6, 150, 2776, z0, z1); for (const [y0, y1] of [[148, 159], [2767, 2779]]) k.box(a + 6, b + 6, y0, y1, 4, 1121); k.box(a - 5, a + 1, 156, 2770, 1106, 1122, 2);
        zinc(); for (const y of [420, 1080, 1760, 2430]) { k.cyl([HINGE[0], 0, HINGE[1]], 'y', 11, y - 78, y + 78, { seg: 8 }); k.cyl([HINGE[0], 0, HINGE[1]], 'y', 19, y - 44, y + 44, { seg: 10 }); k.box(-(BL - 61), -(BL - 67), y - 40, y + 40, 975, 1136, 2, 'X'); for (const z of [992, 1034]) for (const d of [-22, 22]) k.stud(-(BL - 61), y + d, z, '-x', 15, 7); }
        RODS.forEach(([z, dir], i) => {
          for (const y of [318, 830, 1420, 2060, 2600]) { k.box(leafX - 7, leafX + 1, y - 30, y + 30, z - 62, z + 62, 0, 'X'); k.lathe([[26, y - 24], [26, y + 24], [17, y + 24]], [RODX, 0, z], 'y', { seg: 7, a0: PI, a1: PI * 2 }); k.box(RODX, RODX + 34, y - 24, y + 24, z - 26, z + 26, 0, 'xX'); for (const s of [-46, 46]) k.bolt(leafX - 7, y, z + s, '-x', 17, 8); }
          const hy = i ? 1240 : 1105, zc = z + dir * 420; k.box(leafX - 9, leafX + 1, hy - 46, hy + 46, zc - 42, zc + 42, 2, 'X'); k.box(leafX - 38, leafX - 9, hy - 40, hy - 32, zc - 26, zc + 26, 0, 'X'); k.box(leafX - 44, leafX - 9, hy + 24, hy + 32, zc - 22, zc + 22, 0, 'X'); k.box(leafX - 44, leafX - 38, hy - 4, hy + 24, zc - 22, zc + 22, 0, 'Y'); k.bolt(leafX - 9, hy + 8, zc + 32 * dir, '-x', 17, 8);
          k.bone('rod' + nm + i, () => {
            k.cyl([RODX, 0, z], 'y', 17, 128, 2800, { seg: 12 }); k.cyl([RODX, 0, z], 'y', 26, hy - 34, hy + 34, { seg: 10 }); k.pipe([[RODX - 6, hy, z + dir * 18], [RODX - 12, hy, z + dir * 90], [RODX - 2, hy, z + dir * 200], [RODX - 2, hy, z + dir * 500]], t => mix(15, 10, t), 60, { seg: 6, k: 2 }); k.box(RODX - 9, RODX + 5, hy - 19, hy + 19, z + dir * 330, z + dir * 505, 4);
            for (const [y, s] of [[2790, 1], [138, -1]]) { k.cyl([RODX, 0, z], 'y', 27, y - 24, y + 24, { seg: 10 }); k.box(RODX + 4, RODX + 44, y - 16, y + 16, z - 34, z + 34); k.box(RODX + 22, RODX + 44, y - 16, y + 16, z + 34, z + 56); }
          });
        });
      });
      zinc(); RODS.forEach(([z]) => { for (const [y, h] of [[BH - 118, 62], [146, -62]]) for (const s of [-1, 1]) { const y0 = Math.min(y - 10 * Math.sign(h), y + h), y1 = Math.max(y - 10 * Math.sign(h), y + h); k.box(-(BL - 4), -(BL - 46), y0, y1, z + s * 66 - 9, z + s * 66 + 9); } });
    });
    // letters. The owner code is invented
    k.to('box', 'BSIGNS', ''); const R = BR;
    spun(k, () => { decal(k, SIDE, 3560, 5700, 2420, 2592, sideAt, sideN, R.code, 1.4); decal(k, SIDE, 5000, 5700, 2196, 2352, sideAt, sideN, R.type, 1.4); decal(k, SIDE, -5820, -5000, 2714, 2790, sideAt, sideN, R.stripe, 1.4); decal(k, SIDE, 5000, 5820, 2742, 2818, sideAt, sideN, R.stripe, 1.4); decal(k, SIDE, -5800, -5440, 1300, 1660, sideAt, sideN, R.high, 1.4); decal(k, SIDE, -4300, 1900, 900, 1980, sideAt, sideN, R.big, 1.4); });
    decal(k, NOSE, -1040, 960, 2480, 2640, (s, d, h) => noseAt(-s, d, h), (a, b) => noseN(-a, b), R.code, 1.4); for (const z of [-1, 1]) decal(k, NOSE, z > 0 ? 380 : -1080, z > 0 ? 1080 : -380, 2740, 2806, noseAt, noseN, R.stripe, 1.4);
    decal(k, ROOF, 3300, 5500, -860, -660, (s, d, h) => roofAt(s, d, -h), roofN, R.code, 1.4);
    k.bone('leafR', () => { const at = (s, d, h) => leafAt(s, d, h); decal(k, LEAF, 960, 1062, 66, 1000, at, leafN, R.code, 1.4, true); decal(k, LEAF, 800, 892, 300, 660, at, leafN, R.type, 1.4, true); decal(k, LEAF, 250, 700, 296, 818, at, leafN, R.mass, 1.4, true); });
    k.bone('leafL', () => { decal(k, LEAF, -650, -480, -640, -410, leafAt, leafN, R.csc, 2, true); decal(k, LEAF, 720, 980, -680, -420, leafAt, leafN, R.high, 1.4, true); }); for (const z of [-1, 1]) k.sign(R.stripe, [-(BL - 6.2), BH - 74, z * 735], [0, 0, 1], UP, 640, 62);
  }
  function dirtBox(k) {
    k.to('box', 'DIRT', ''); const flipU = r => [r[2], r[1], r[0], r[3]], R = DR; let f = 0;
    spun(k, () => { for (const [a, b] of [[-SIDEX, 0], [0, SIDEX]]) decal(k, SIDE, a, b, WALL0, WALL1, sideAt, sideN, f++ % 2 ? flipU(R.runs) : R.runs, 3); }); decal(k, NOSE, -(BW - 98), BW - 98, 150, BH - 64, noseAt, noseN, R.runs, 3, false, true);
    for (const [nm, s] of [['R', 1], ['L', -1]]) k.bone('leaf' + nm, () => { const z0 = s > 0 ? 74 : -1040, z1 = s > 0 ? 1040 : -74; decal(k, LEAF, -1222, -560, z0, z1, leafAt, leafN, s > 0 ? R.low : flipU(R.low), 3, true); decal(k, LEAF, 300, 1222, z0, z1, leafAt, leafN, s > 0 ? R.rust : flipU(R.rust), 3, true); });
  }
  const VAL = {}; [...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'].reduce((n, c) => { if (n % 11 === 0) n++; VAL[c] = n; return n + 1; }, 10);
  const checkDigit = id => [...id.replace(/\s/g, '').slice(0, 10)].reduce((s, c, i) => s + (VAL[c] || +c || 0) * Math.pow(2, i), 0) % 11 % 10;
  const BREG = { code: [0, 0, 1240, 100], type: [1260, 0, 470, 104], stripe: [0, 120, 700, 70], high: [1740, 0, 300, 300], mass: [0, 210, 1000, 470], csc: [1020, 210, 420, 300], big: [0, 700, 2048, 320] }, BR = places(2048, 1024, BREG), boxSigns = {};
  function signsOfBox(M, opt) {
    const wear = opt.wear == null ? .4 : opt.wear, key = [opt.boxId, opt.boxText || '', wear, opt.boxPaint].join('|'); let m = boxSigns[key];
    if (!m) {
      const id = opt.boxId.toUpperCase(), c = new T.Color(opt.boxPaint), ink = .3 * c.r + .59 * c.g + .11 * c.b > .62 ? '#1d2226' : '#eceae2', own = id.replace(/\s/g, '').slice(0, 4), num = id.replace(/\s/g, '').slice(4, 10), dig = checkDigit(id);
      m = boxSigns[key] = sheet(2048, 1024, BREG, {
        code: (x, w, h, t) => { t(own, 8, 2, 340, h - 2, ink); t(num, 420, 2, 560, h - 2, ink); t(String(dig), 1056, 8, 70, h - 14, ink, { mid: 1 }); x.strokeStyle = ink; x.lineWidth = 7; x.strokeRect(1040, 6, 102, h - 12); },
        type: (x, w, h, t) => t('45G1', 8, 2, w - 20, h - 2, ink), stripe: (x, w, h) => { x.fillStyle = '#d9a514'; x.fillRect(0, 0, w, h); x.fillStyle = '#181816'; for (let i = -1; i < 12; i++) { x.beginPath(); x.moveTo(i * 78, h); x.lineTo(i * 78 + 39, h); x.lineTo(i * 78 + 39 + h, 0); x.lineTo(i * 78 + h, 0); x.fill(); } },
        high: (x, w, h, t) => { x.fillStyle = '#d9a514'; x.fillRect(0, 0, w, h); x.strokeStyle = '#181816'; x.lineWidth = 9; x.strokeRect(12, 12, w - 24, h - 24); t('9 FT 6 IN', 34, 40, w - 68, 76, '#181816', { mid: 1 }); t('HIGH', 34, 128, w - 68, 60, '#181816', { mid: 1 }); t('2.9 M', 34, 200, w - 68, 66, '#181816', { mid: 1 }); },
        mass: (x, w, h, t) => { [['MAX. GROSS', '30,480 KG', '67,200 LB'], ['TARE', '3,990 KG', '8,800 LB'], ['PAYLOAD', '26,490 KG', '58,400 LB'], ['CU. CAP.', '76.3 CU.M', '2,694 CU.FT']].forEach((r, i) => { const y = 2 + i * 118; t(r[0], 6, y, 440, 60, ink); t(r[1], 520, y, 470, 56, ink); t(r[2], 520, y + 57, 470, 56, ink); }); },
        csc: (x, w, h, t) => { x.fillStyle = '#b4b1a6'; x.fillRect(0, 0, w, h); x.strokeStyle = '#3a3833'; x.lineWidth = 4; x.strokeRect(8, 8, w - 16, h - 16); t('SAFETY APPROVAL', 26, 24, w - 52, 36, '#2c2a26', { mid: 1 }); ['MAX GROSS  30,480 KG  67,200 LB', 'STACKING LOAD  1.8 G', 'RACKING TEST', 'NO. ' + num].forEach((s, i) => { t(s, 26, 78 + i * 50, w - 52, 26, '#2c2a26', { weight: 600 }); x.fillRect(20, 112 + i * 50, w - 40, 2); }); },
        big: (x, w, h, t) => { if (opt.boxText) t(opt.boxText, 10, 20, w - 20, h - 40, ink, { mid: 1, max: 1.3 }); },
      }, wear, 11); const a = M('lamp').onBeforeCompile; if (a) m.onBeforeCompile = a;
    }
    return m;
  }
  function shadeBox(part, x, y, z, nx, ny, nz) {
    const az = Math.abs(z), inside = az < OUT - 1 && x < BL - 12 && x > -(BL - 78) && y > 168 && y < BH - 7; if (y < 141 && (az < BW - 57 || ny < -.5)) return .5; if (!inside) return ny < -.6 ? .7 : 1;
    if (az > OUT - 60 && nz * z > 0) return mix(.8, 1, ease(OUT - 46, OUT - 8, az)) * (y > WALL1 - 40 ? .88 : 1); if (x > BL - 70 && nx > 0) return mix(.8, 1, ease(BL - 60, BL - 14, x)); if (y > BH - 40 && ny > 0) return 1; if (x < -(BL - 170) && nx < 0) return .95; return mix(.34, .8, ease(3000, -5600, x));
  }
  const boxMats = (M, opt, own = {}) => n => n === 'DIRT' ? own.dirt || (own.dirt = dirtOf(M, opt)) : n === 'BOX' ? shaded(M('box:' + faded(opt.boxPaint, opt.wear), opt.wear)) : n === 'BSIGNS' ? signsOfBox(M, opt) : shaded(M(n, opt.wear)), boxOpt = o => Object.assign({ boxPaint: '#2f5d7c', boxId: 'QOHU 241706', wear: .4 }, o);
  let boxKit = null, boxMidKit = null;
  function box(M, opt) {
    opt = boxOpt(opt); if (!boxKit) { boxKit = Kit(.001); drawBox(boxKit); dirtBox(boxKit); } const own = {}, group = new T.Group(), f = finish(boxKit, boxMats(M, opt, own), () => group, shadeBox), st = {};
    // doors 0..1: the four rods turn first, then the leaves swing round and lie along the walls
    const set = s => { if ('grime' in s) own.dirt.opacity = st.grime = clamp(s.grime); if ('doors' in s && s.doors !== st.doors) { st.doors = s.doors; const a = ease(0, .22, st.doors), b = ease(.18, 1, st.doors), list = {}; for (const [nm, sd] of [['R', 1], ['L', -1]]) { const leaf = turnAt('y', sd * b * 264 * RAD, HINGE[0], 0, sd * HINGE[1]); list['leaf' + nm] = leaf; RODS.forEach(([z, dir], i) => { list['rod' + nm + i] = leaf.clone().multiply(turnAt('y', -sd * dir * a * 100 * RAD, RODX, 0, sd * z)); }); } f.pose(list, null); } return api; };
    const api = { group, set, tris: f.tris, draws: f.draws, state: st }; set({ doors: 0, grime: opt.grime == null ? Math.min(1, opt.wear * 1.2) : opt.grime }); return api;
  }
  function boxMid(M, opt) {
    opt = boxOpt(opt); if (!boxMidKit) { const k = boxMidKit = Kit(.001); k.to('box', 'BOX', '');
      for (const sx of [1, -1]) for (const sz of [1, -1]) for (const y of [0, BH - 118]) k.at(flip(sx, 1, sz), () => k.box(BL - 178, BL, y, y + 118, BW - 162, BW)); const line = zigzag(SIDEX, 72, 68, 70, DEEP, 42);
      for (const s of [1, -1]) k.at(flip(1, 1, s), () => { k.box(-(BL - 178), BL - 178, 18, WALL0, BW - 56, BW - 7, 0, 'xX'); k.box(-(BL - 178), BL - 178, BH - 66, BH - 6, BW - 67, BW - 7, 0, 'xX'); for (const x of [BL - 126, -(BL - 8)]) k.box(x, x + 118, 118, BH - 118, BW - 104, BW - 7, 0, 'yY'); press(k, line, WALL0, WALL1, sideAt, sideN, 0); });
      k.box(-(BL - 40), BL - 40, 60, BH - 8, -(BW - 60), BW - 60, 0, 'zZ'); k.box(-(BL - 7), -(BL - 90), BH - 118, BH - 6, -1050, 1050, 0, 'X'); k.box(-(BL - 7), -(BL - 90), 18, 146, -1050, 1050, 0, 'X');
      k.to('box', 'galv', ''); for (const z of [262, 846, -262, -846]) k.box(-(BL - 28), -(BL - 60), 120, 2800, z - 17, z + 17, 0, 'yYX'); k.to('box', 'BSIGNS', ''); spun(k, () => { k.sign(BR.code, [4630, 2506, OUT + 3], RIGHT, UP, 2140, 172); k.sign(BR.type, [5350, 2274, OUT + 3], RIGHT, UP, 700, 156); k.sign(BR.big, [-1200, 1440, OUT + 3], RIGHT, UP, 6200, 1080); }); k.sign(BR.code, [-(BL - 38), 2470, 560], [0, 0, 1], UP, 940, 102); k.sign(BR.mass, [-(BL - 38), 1680, 680], [0, 0, 1], UP, 700, 690);
    }
    const group = new T.Group(), f = finish(boxMidKit, boxMats(M, opt), () => group, (p, x, y, z, nx, ny) => ny < -.5 ? .5 : 1), api = { group, set: () => api, tris: f.tris, draws: f.draws }; return api;
  }

  // ============================================================ the same cart from a hundred feet away
  let midKit = null;
  function drawMid() {
    const k = Kit(IN); k.to('all', 'BODY', 'body');
    mir(k, () => { k.box(-240, 240, 44.5, 45, 35.5, 47.5); k.plate([[-240, 36], [-186, 26], [186, 26], [240, 36], [240, 36.5], [186, 26.5], [-186, 26.5], [-240, 36.5]], 35.5, 47.5); k.plate([[-239.6, 36.4], [-186, 26.4], [186, 26.4], [239.6, 36.4], [239.6, 44.6], [-239.6, 44.6]], 36.5, 46.5); ends(k, () => { k.plate([[147, 27.4], [188.5, 27.4], [188.5, 43.2], [147, 43.2]], 46.5, 46.78, 'xy', { caps: 2 }); k.box(118, 130, 25, 26, 37, 46, 0, 'Yz'); k.plate([[134.6, 26], [146.4, 26], [140.4, 11.3]], 37, 41.6); k.plate([[207.4, 0], [199.02, 47.9], [198.57, 47.9], [206.9, 0]], 5.2, 16.6, 'xz'); k.box(193, 196, 9, 28, 26.5, 29.5, 0, 'yY'); }); });
    ends(k, () => { k.box(190, 200, 28, 42, -36.4, 36.4, 0, 'zZ'); k.box(136, 146, 28, 42, -36.4, 36.4, 0, 'zZ'); k.box(146, 190, 28.5, 40.5, -6, 6, 0, 'xX'); }); for (const x of [-86, -46, 0, 46, 86]) k.box(x - 3, x + 3, 39, 43, -36.4, 36.4, 0, 'zZ'); for (const x of HANG) k.box(x - 2, x + 2, 6.75, 9.75, -35.4, 35.4, 0, 'zZ');
    k.to('all', WHITE, 'body'); ends(k, () => mir(k, () => { k.tint('#cfcfc7', () => { for (const [a, b] of [[4, 46.5], [47, 89.5], [90, 132]]) { const m = (a + b) / 2; k.box(a, b, 12.3, 25.9, 47.4, 47.8, 0, 'zY'); k.dark(.62, () => k.face([[m - 14, 16.4, 47.84], [m + 2, 16.4, 47.84], [m + 2, 22.6, 47.84], [m - 14, 22.6, 47.84]], [0, 0, 1])); } }); k.tint('#c08f1c', () => k.box(248, 249, 18, 40, 46.9, 47.8, 0, 'z')); k.tint('#9ba0a3', () => { k.box(232.4, 239.4, 45, 46, 41.3, 47.5, 0, 'y'); k.box(212, 226, 19.6, 20.1, 46.4, 47.9); for (const x of [212, 225.5]) k.box(x, x + .5, 20, 37.6, 46.6, 47.8, 0, 'yYz'); }); }));
    k.tint('#a9acad', () => { k.box(-128, -50, 13, 28.2, -24.6, 24.6); k.box(-31.5, 46.5, 13, 28.2, -24.6, 24.6); k.box(50.6, 61.4, 13, 40, -33, 33); }); k.tint('#c3c8c8', () => { k.box(66, 90, 13, 38.9, -24, 24); k.box(94, 116, 13, 33.4, -24, 24); }); k.tint('#8f9497', () => { ends(k, () => k.box(146.2, 189.8, 42, 42.6, -35.3, 35.3, 0, 'xX')); k.box(-133, 133, 43.6, 44.2, -7.6, 7.6, 0, 'xX'); mir(k, () => k.box(-129, 62, 43, 44.5, 24.2, 33.6, 0, 'xX')); });
    k.tint('#d2660f', () => mir(k, () => { k.box(-129, 62, 44.2, 44.9, 26, 31.5, 0, 'xXy'); for (const x of [-134, 128]) k.box(x, x + 6, 26, 40, 18, 24, 0, 'yY'); })); k.tint('#2c2f32', () => { k.box(119, 130, 13, 27, 6, 30); k.box(120, 130, 12.8, 26.6, -30, -8); ends(k, () => mir(k, () => { k.plate([[240.2, 29], [254.2, 29], [257, 31.6], [257, 41.8], [254, 44], [240.2, 44]], 26, 47); k.lathe([[2.3, 25.1], [2.3, 29]], [250, 0, 36.5], 'y', { seg: 6 }); })); });
    k.tint('#34383b', () => spun(k, () => { k.cyl([0, 34.5, 0], 'x', 3.6, 200, 223, { seg: 8, caps: 2 }); k.cyl([0, 34.5, 0], 'x', 2, 223, 250, { seg: 8, caps: 0 }); k.box(250.2, 262, 31.3, 37.7, -7.1, 7.1); k.plate([[261.4, .3], [264.45, .74], [268.6, 5], [262.3, 6.8], [261.4, 6.8]], 32, 37, 'xz'); k.plate([[262, -7.1], [268.8, -14.2], [269.1, -13.6], [264, -7.3]], 31.5, 37.5, 'xz'); k.plate([[262, 31.15], [269.3, 23.85], [269.3, 23.25], [262, 30.3]], -9.6, -.4); k.box(250.6, 260, 37.7, 42, -6, 6, 0, 'y'); k.box(256.1, 262.3, 42, 46.1, -4.8, 4.8, 0, 'y'); k.box(201, 244, 25.6, 26.6, -1.2, 1.2, 0, 'x'); }));
    k.to('all', 'paint:#2b2f31', 'axle'); ends(k, e => mir(k, s => k.at(move(AX, 0, 0), () => { k.lathe([[5.7, 35.4], [5.7, 42.6], [4.9, 43.5], [0, 43.5]], [0, WY, 0], 'z', { seg: 10 }); k.box(-15.4, 15.4, 11.6, 13.6, 36.6, 41.9, 0, 'z'); k.plate([[-7.2, 13.5], [7.2, 13.5], [4, 21], [-4, 21]], 36.6, 41.9, 'xy', { caps: 2 }); for (const x of [11, -11]) k.lathe([[3.9, 14], [3, 15.8], [4, 17.6], [3, 19.6], [4, 21.6], [3, 23.4], [4, 25.6]], [x, 0, 39.5], 'y', { seg: 6 }); k.tint('#b9bcbd', () => k.cyl([-19, 0, 45.4], 'y', 1.4, 12.7, 25, { seg: 6, caps: 0 }));
      k.tint('#e8eef2', () => { k.lathe([[0, 6], [5.6, 6], [5.6, 18]], [-15.5, 17, 0], 'z', { seg: 8 }); k.plate([[9, 12], [9, 21], [3, 25.4], [-20, 22.6], [-20, 10.8], [-4, 7.4], [4, 7.4]], 18, 24.6); }); k.box(5, 19, 11.5, 22.5, 5.6, 15.4, 0, 'y'); k.box(-78.7, -39.3, 6.7, 11, 27.8, 31.7); if (e * s > 0) k.box(-4, 4, 8.7, 10.9, 38.5, 48, 0, 'z'); })));
    spun(k, s => k.bone(s > 0 ? 'shoeR' : 'shoeL', () => { k.box(165.4, 170.6, 8.3, 9.7, 47.6, 60.2); k.tint('#ff9a5c', () => k.box(160.4, 175.6, 8.5, 10, 59.2, 64.9)); }));
    for (const p of ['axle1', 'axle2']) { k.to(p, 'cast', 'spin'); mir(k, () => { k.lathe([[16.2, 32.3], [13.4, 32], [8, 29.75], [5.9, 33]], [0, 0, 0], 'z', { seg: 14 }); k.lathe([[3.1, 43.4], [3.1, 44.7], [0, 44.75]], [0, 0, 0], 'z', { seg: 10 }); k.lathe([[5.9, 26], [6.8, 28.4], [13.2, 28.5], [16.6, 26.69]], [0, 0, 0], 'z', { seg: 10 }); k.lathe([[3.8, 0], [3.8, 9], [10.2, 9.03], [10.2, 11.97], [3.8, 12], [3.8, 26]], [0, 0, 0], 'z', { seg: 6, sm: 20 }); }); k.to(p, 'steel', 'spin'); mir(k, () => k.lathe([[16.6, 26.69], [17.45, 27.1], [16.6, 28.3], [16.2, 32.3]], [0, 0, 0], 'z', { seg: 16 })); }
    k.to('all', 'glass', 'body'); ends(k, () => mir(k, () => k.face([[257.1, 33, 29], [257.1, 33, 44], [257.1, 40, 44], [257.1, 40, 29]], [1, 0, 0]))); for (const [e, m] of [[1, 'lamp'], [-1, 'tail']]) { k.to('all', m, 'body'); k.at(e > 0 ? mat4() : half(), () => mir(k, () => { for (const z of BEAM) k.face(Array.from({ length: 8 }, (_, i) => [257.3, LY + 1.25 * Math.cos(i * PI / 4), z + 1.25 * Math.sin(i * PI / 4)]), [1, 0, 0]); })); }
    k.to('all', 'SIGNS', 'body'); spun(k, () => { const on = (r, x, y, w, h, z = 46.56) => k.sign(SR[r], [x, y, z], RIGHT, UP, w, h); on('name', 0, 36, 104, 9.6); for (const x of [168, -168]) on('num', x, 35.6, 29, 10.7, 46.86); on('data', -124.5, 37.6, 34, 10.4); on('cons', 116, 37, 13, 9.3); on('clear', 134, 37, 13, 6.5); on('refl', -229, 42, 16.5, 3.7); on('refl', 76, 36, 16.5, 3.7); on('refl', -77, 36, 16.5, 3.7); for (const z of [25, -25]) { const sx = Math.sign(z) * .1722, c = Math.hypot(1, sx); k.sign(SR.num, [207.44 - 25 * .1753 + .06, 12.9, z], [sx / c, 0, -1 / c], UP, 17, 6.2); } });
    k.to('all', 'DIRT', 'body'); spun(k, () => { for (const x of [-139.5, -46.5, 46.5, 139.5]) k.sign(DR.runs, [x, 35.5, 46.88], RIGHT, UP, 93, 18); for (const x of [-68, 68]) k.sign(DR.low, [x, 19.3, 47.9], RIGHT, UP, 128, 13.2); for (const x of [-168, 168]) k.sign(DR.spat, [x, 34.6, 46.9], RIGHT, UP, 60, 17); });
    return k;
  }
  function mid(M, opt) {
    opt = Object.assign({ number: 2417, paint: '#c9502c', wear: .3 }, opt); const k = midKit || (midKit = drawMid()), r = rig(k, M, opt, ['axle1', 'axle2', 'all'], shadeCart), st = {};
    const set = s => { const was = Object.assign({}, st); Object.assign(st, s); const ch = n => n in s && s[n] !== was[n], list = {}; if (ch('roll')) for (const a of r.spins) a.rotation.z = -(st.roll / (WR * IN)) % (PI * 2); if (ch('squat')) r.move(travel(st.squat)); const fold = (v, z) => turnAt('x', -(1 - clamp(v)) * PI / 2 * z, 0, 9.4, 48 * z); if (ch('shoe')) list.shoeR = fold(st.shoe, 1); if (ch('shoeLeft')) list.shoeL = fold(st.shoeLeft, -1); if (Object.keys(list).length) r.f.pose(list, null); if (ch('lamps')) r.light(st.lamps); if (ch('grime')) r.dirt(clamp(st.grime)); return api; };
    const api = { group: r.group, set, seat: r.seat, state: st, tris: r.f.tris, draws: r.f.draws }; set({ roll: 0, squat: 0, shoe: 0, shoeLeft: 0, lamps: 0, grime: opt.grime == null ? Math.min(1, opt.wear * 2.2) : opt.grime }); return api;
  }

  // ============================================================ from a mile away: one small shape with its colors in it, cart and box together. opt.box = false leaves the box off
  function far(M, opt) {
    opt = Object.assign({ paint: '#c9502c', boxPaint: '#2f5d7c' }, opt); const k = Kit(IN); k.to('far', 'x', ''); const D = travel(opt.box === false ? 0 : .7) / IN;
    k.tint(faded(opt.paint, .5), () => { mir(k, () => { k.box(-186, 186, 26 + D, 45 + D, 35.5, 47, 0, 'xX'); k.dark(.95, () => ends(k, () => k.plate([[186, 26 + D], [240, 36 + D], [240, 45 + D], [186, 45 + D]], 35.5, 47, 'xy'))); }); ends(k, () => { k.box(190, 200, 28 + D, 42 + D, -35.5, 35.5, 0, 'zZ'); k.dark(.8, () => k.box(199, 206, 5, 16.5, -48, 48, 0, 'Y')); }); });
    k.tint('#c9c9c2', () => mir(k, () => k.box(-132, 132, 12.6 + D, 26 + D, 24, 47.8, 0, 'z'))); k.tint('#2b2c2e', () => { ends(k, () => { mir(k, () => { k.box(240, 257, 29 + D, 44 + D, 26, 47, 0, 'xz'); k.cyl([AX, WY, 0], 'z', 16.5, 27, 32.4, { seg: 6, caps: 2 }); k.box(150, 186, 9, 24, 36, 43, 0, 'yYz'); }); k.box(200, 262, 31 + D, 38 + D, -7, 7, 0, 'xy'); }); });
    if (opt.box !== false) k.tint(faded(opt.boxPaint, 1.3), () => { const y = 46 + D, h = BH / 25.4; k.box(-240, 240, y, y + h, -47.8, 47.8); k.dark(.55, () => mir(k, () => { for (let i = 0; i < 5; i++) k.box(-226 + i * 92, -222 + i * 92, y + 7, y + h - 3, 47.8, 47.9, 0, 'xXyYz'); })); });
    let g = null; finish(k, () => null, () => ({ add(m) { g = m.geometry; } }), (p, x, y, z, nx, ny) => y < 30 && Math.abs(z) < 40 ? .5 : ny < -.5 ? .4 : 1); g.deleteAttribute('uv'); return g;
  }

  // take a cart or a box out of memory: its own shapes and its lettering. Shapes that others share stay
  const forget = b => b.group.traverse(o => { if (!o.isMesh) return; if (o.geometry && !o.geometry.userData.kept) o.geometry.dispose(); const m = o.material; if (m && m.name === 'signs') { for (const list of [boxSigns, signCache]) for (const k in list) if (list[k] === m) delete list[k]; if (m.map) m.map.dispose(); m.dispose(); } });
  window.CART = { forget, build, mid, far, box, boxMid, pitch: PITCH, floor: FLOOR * IN, checkDigit };

  // ============================================================ for web/realtest.html: one cart, a cart with its box, two carts nose to nose
  const A = window.ASSET = window.ASSET || {}, LOOKS = { number: 2417, paint: '#c9502c', wear: .3 };
  A.cart = M => { const c = build(M, LOOKS); c.set({ squat: 0, shoe: 1, lamps: 1 }); return { group: c.group, cart: c }; };
  A.cartbox = M => { const c = build(M, LOOKS), b = box(M, { boxPaint: '#2f5d7c', wear: .3 }); c.seat.add(b.group); c.set({ squat: .85, pins: 1, shoe: 1, lamps: 1 }); return { group: c.group, cart: c, box: b }; };
  A.oldboxes = M => { const g = new T.Group(); [['#3c6b45', 1, 'QOHU 644152'], ['#c9bf9f', .75, 'QOHU 735594'], ['#2f5d7c', .5, 'QOHU 241706']].forEach(([p, w, id], i) => { const b = box(M, { boxPaint: p, wear: w, boxId: id }); b.group.position.set(0, 0, -i * 5); b.group.position.x = i * 5; g.add(b.group); }); return { group: g }; };
  // t in seconds, over and over: 0 to 4 the second cart rolls up, 4 to 6 the locks close, 9 to 11 they open, 11 to 14 it rolls back
  A.locks = M => { const g = new T.Group(), a = build(M, LOOKS), b = build(M, Object.assign({}, LOOKS, { number: 1803 })); a.set({ shoe: 1, lamps: 1 }); b.set({ shoe: 1, lamps: 1 }); b.group.position.x = PITCH / 2; g.add(a.group, b.group);
    const tick = t => { t %= 14; const gap = 1.2 * (t < 4 ? 1 - ease(0, 4, t) : t < 11 ? 0 : ease(11, 14, t)), u = t < 6 ? t < 4 ? .5 * ease(1.5, 3.2, t) : .5 + .5 * ease(4, 6, t) : t < 9 ? 1 : t < 11 ? .5 + .5 * (1 - ease(9, 11, t)) : .5 * (1 - ease(11.5, 13, t)); a.group.position.x = -PITCH / 2 - gap; a.set({ lockFront: u, roll: -gap }); b.set({ lockRear: u }); }; tick(5.99); return { group: g, tick, carts: [a, b] }; };
})();
