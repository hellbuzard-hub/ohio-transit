// The moving map: one simulated day of boxes on the Ohio Swarm Line, played from data/trips.js on the lines in data/map.js.
// Boxes riding locked together are drawn as a chain of dots, one dot to a cart. The chain is far longer than life, so you can see it.
{
  // trips.js holds each move in three small numbers: minute and state, place, string. This opens them up
  const unpack = T => { const raw = atob(T.keys), u = new Uint16Array(raw.length / 2); for (let i = 0; i < u.length; i++) u[i] = raw.charCodeAt(2 * i) | raw.charCodeAt(2 * i + 1) << 8; let j = 0;
    return { minutes: T.minutes, boxes: T.boxes.map(([w, f, t, n]) => { const keys = []; for (; n--; j += 3) keys.push([(u[j] & 16383) / 10, u[j + 1] >> 10 & 31, (u[j + 1] & 1023) / 1000, T.states[u[j] >> 14 | u[j + 1] >> 15 << 2], u[j + 2] || null]); return { full: w > 0, what: T.what[w], from: T.hubs[f], to: T.hubs[t], keys }; }) }; };
  const O = window.OHIO, D = window.TRIPS ? unpack(window.TRIPS) : { minutes: 1440, boxes: [] }, $ = id => document.getElementById(id), cv = $('map'), cx = cv.getContext('2d');
  const K = Math.cos(40.2 * Math.PI / 180), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const xs = O.outline.map(p => p[0] * K), ys = O.outline.map(p => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  let W = 0, H = 0, S = 1, ox = 0, oy = 0, legs = [], css = {};
  const XY = p => [ox + (p[0] * K - x0) * S, oy + (y1 - p[1]) * S];

  function size() {
    W = cv.clientWidth; H = Math.min(W * .98, 640); cv.style.height = H + 'px';
    const r = Math.min(devicePixelRatio || 1, 2); cv.width = W * r; cv.height = H * r; cx.setTransform(r, 0, 0, r, 0, 0);
    const pad = 16; S = Math.min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0)); ox = (W - (x1 - x0) * S) / 2; oy = (H - (y1 - y0) * S) / 2;
    legs = O.legs.map(l => { const q = l.pts.map(XY), d = [0]; for (let i = 1; i < q.length; i++) d.push(d[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1])); return { q, d, len: d[d.length - 1] }; });
    const g = getComputedStyle(document.documentElement); for (const k of ['ink', 'soft', 'line', 'lone', 'string', 'field', 'bg']) { const e = document.createElement('i'); e.style.color = `var(--${k})`; document.body.append(e); css[k] = getComputedStyle(e).color; e.remove(); }
    paint();
  }
  // a point s pixels along leg e, pushed to the right of travel so the two directions don't cover each other
  function on(e, s, way) {
    const l = legs[e]; s = Math.max(0, Math.min(l.len, s)); let i = 1; while (i < l.d.length - 1 && l.d[i] < s) i++;
    const a = l.q[i - 1], b = l.q[i], n = l.d[i] - l.d[i - 1] || 1, u = (s - l.d[i - 1]) / n, dx = (b[0] - a[0]) / n, dy = (b[1] - a[1]) / n;
    return [a[0] + (b[0] - a[0]) * u - dy * 3 * way, a[1] + (b[1] - a[1]) * u + dx * 3 * way];
  }

  // where every box is at minute t. Each box remembers which of its keyframes it is in
  const B = D.boxes; for (const b of B) { b.t0 = b.keys[0][0]; b.t1 = b.keys[b.keys.length - 1][0]; b.i = 0; }
  const inOut = O.hubs.map(() => [0, 0]), at = {}; O.hubs.forEach((h, i) => at[h.name] = i);
  function state(t) {
    const run = [], str = new Map(); let done = 0, wait = 0; for (const h of inOut) h[0] = h[1] = 0;
    for (const b of B) {
      if (t >= b.t1) { if (b.full) { done++; inOut[at[b.from]][0]++; inOut[at[b.to]][1]++; } continue; }
      if (t < b.t0) { continue; }
      if (b.full) inOut[at[b.from]][0]++;
      const k = b.keys; if (b.i >= k.length - 1 || k[b.i][0] > t) b.i = 0; while (b.i < k.length - 2 && k[b.i + 1][0] <= t) b.i++;
      const p = k[b.i], q = k[b.i + 1], same = p[1] === q[1], u = (t - p[0]) / (q[0] - p[0] || 1), s = same ? p[2] + (q[2] - p[2]) * u : p[2];
      const way = same ? Math.sign(q[2] - p[2]) : 0, c = { b, e: p[1], s, way, st: p[3], n: p[4] };
      if (p[3] === 'loading' || p[3] === 'unloading') { wait++; c.st = p[3]; }
      run.push(c);
      if (p[3] === 'locked' && p[4] != null) { const id = p[4] + '|' + p[1] + '|' + way; (str.get(id) || str.set(id, []).get(id)).push(c); }
    }
    return { run, str, done, wait };
  }

  // things that stand still: factories, new sites, power. Buttons switch them on, a tap reads them out
  const brief = t => { let s = ''; for (const q of t.split(/(?<=\.) /)) { s += (s && ' ') + q; if (s.length > 75) break; } return s; };      // the first words about a project: the rest is in the list below the map
  const L = { ...window.FACTS.layers, mega: window.FACTS.mega.flatMap(m => (m.spots || [m]).map(s => ({ ...m, ...s, small: !!m.spots, t: m.spots ? `${m.name}: ${m.spot || 'a center and factories'}. ${brief(m.what)}` : `${m.name}, first pick: ${m.place}. ${brief(m.what)}` }))) }, shows = { mega: true, fresh: false, ports: false, plants: false, sites: false, power: false }; let spot = null;
  const ICON = window.MEGA_ICON, where = q => { const p = XY(q.at); return q.off ? [p[0] + q.off[0] * (W < 520 ? .8 : 1), p[1] + q.off[1] * (W < 520 ? .8 : 1)] : p; };
  const write = (q, words, dx, dy, al) => { const p = XY(q.at), small = W < 520; cx.font = `700 ${small ? 12.5 : 15}px Overpass, "Segoe UI", sans-serif`; cx.textAlign = al; cx.lineWidth = 4; cx.strokeStyle = css.field; words.forEach((t, i) => { const x = p[0] + dx * (small ? .8 : 1), y = p[1] + dy + i * (small ? 14 : 17); cx.strokeText(t, x, y); cx.fillStyle = css.ink; cx.fillText(t, x, y); }); };
  // the newest wishes: more projects near the first line, and Ohio's own ports with the two short tracks that would reach them
  function extra(k) {
    if (k === 'ports') for (const l of L.links) { path(l.pts.map(XY)); cx.lineWidth = 4; cx.strokeStyle = css.string; cx.setLineDash(l.wait ? [6, 6] : []); cx.stroke(); cx.setLineDash([]); }
    for (const q of L[k]) {
      const p = XY(q.at), z = q === spot ? 8 : 5.6; cx.lineWidth = 2.4; cx.strokeStyle = css.field; cx.beginPath();
      if (k === 'ports') { cx.arc(p[0], p[1], z, 0, 7); cx.stroke(); cx.fillStyle = q.yes ? css.string : css.soft; cx.fill(); }
      else { cx.rect(p[0] - z, p[1] - z, 2 * z, 2 * z); cx.stroke(); cx.fillStyle = css.ink; cx.fill(); cx.fillStyle = css.lone; cx.fillRect(p[0] - z * .45, p[1] - z * .45, z * .9, z * .9); }
    }
    for (const q of L[k]) if (q.label && (W >= 520 || !q.wide)) write(q, q.tag, ...(W >= 520 && q.room || q.label));          // room: where the name goes when the map is wide
  }
  function mega() {
    const quiet = shows.fresh || shows.ports;
    for (const m of L.mega) {
      const z = (W < 520 ? .6 : .8) * (m.small ? .7 : 1) * (quiet ? .8 : 1), p = where(m), [body, hot] = ICON[m.kind].map(d => new Path2D(d)), big = m === spot;
      cx.save(); if (quiet && !big) cx.globalAlpha = .3; cx.translate(p[0], p[1]); cx.scale(big ? z * 1.2 : z, big ? z * 1.2 : z); cx.lineWidth = 9; cx.strokeStyle = css.field; cx.stroke(body); cx.fillStyle = css.ink; cx.fill(body); cx.fillStyle = css.lone; cx.fill(hot); cx.restore();
    }
    if (!quiet) for (const m of L.mega) if (m.label) {      // names after all the icons, so no icon covers one, and never past the edge
      const slim = W < 340, p = where(m), [dx, dy, al] = (W < 520 && m.phone) || m.label, words = (slim && m.slim) || m.tag || [m.name]; cx.font = `700 ${slim ? 12.5 : W < 520 ? 13.5 : 16}px Overpass, "Segoe UI", sans-serif`; cx.textAlign = al; cx.lineWidth = 4; cx.strokeStyle = css.field;
      const wide = Math.max(...words.map(t => cx.measureText(t).width)), x0 = p[0] + dx * (W < 520 ? .75 : 1), left = x0 - (al === 'center' ? wide / 2 : al === 'right' ? wide : 0), x = x0 + Math.max(0, 3 - left) - Math.max(0, left + wide + 3 - W);
      words.forEach((t, i) => { const y = p[1] + dy + i * (W < 520 ? 15 : 18); cx.strokeText(t, x, y); cx.fillStyle = css.ink; cx.fillText(t, x, y); });
    }
  }
  let t = 7 * 60, going = !still, pace = 8, follow = null, hub = null, last = 0, shown = false, frame = 0;
  const clock = m => `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(Math.floor(m % 60)).padStart(2, '0')}`, num = v => Math.round(v).toLocaleString('en-US');
  function path(pts, close) { cx.beginPath(); pts.forEach((p, i) => cx[i ? 'lineTo' : 'moveTo'](p[0], p[1])); close && cx.closePath(); }
  function paint() {
    if (!W) return; const w = state(t);
    cx.clearRect(0, 0, W, H); path(O.outline.map(XY), 1); cx.fillStyle = css.field; cx.fill(); cx.lineWidth = 1.2; cx.strokeStyle = css.line; cx.stroke();
    cx.lineJoin = cx.lineCap = 'round';
    legs.forEach((l, i) => { if (O.legs[i].road === 'truck') return; path(l.q); cx.lineWidth = O.legs[i].road === 'first' ? 9 : 7; cx.strokeStyle = css.line; cx.stroke(); });
    if (shows.power) for (const q of L.power) if (q.s) { const p = XY(q.at); cx.beginPath(); cx.arc(p[0], p[1], 3.2, 0, 7); cx.fillStyle = css.string; cx.fill(); } else { const p = XY(q.at); cx.fillStyle = css.ink; cx.beginPath(); cx.moveTo(p[0] + 2, p[1] - 9); cx.lineTo(p[0] - 5, p[1] + 1.5); cx.lineTo(p[0] - .5, p[1] + 1.5); cx.lineTo(p[0] - 2, p[1] + 9); cx.lineTo(p[0] + 5, p[1] - 1.5); cx.lineTo(p[0] + .5, p[1] - 1.5); cx.closePath(); cx.fill(); }
    for (const [k, c] of [['sites', 'soft'], ['plants', 'lone']]) if (shows[k]) for (const q of L[k]) { const p = XY(q.at), r = q === spot ? 6.5 : 4.2; cx.fillStyle = css[c]; cx.fillRect(p[0] - r, p[1] - r, 2 * r, 2 * r); cx.lineWidth = 1.2; cx.strokeStyle = css.bg; cx.strokeRect(p[0] - r, p[1] - r, 2 * r, 2 * r); }
    const dot = (p, r, c) => { cx.beginPath(); cx.arc(p[0], p[1], r, 0, 7); cx.fillStyle = c; cx.fill(); };
    let locked = 0;
    for (const c of w.run) if (c.st !== 'locked' && c.st !== 'loading' && c.st !== 'unloading') dot(on(c.e, c.s * legs[c.e].len, c.way), 2.1, css.lone);
    for (const list of w.str.values()) {
      locked += list.length; const c = list[0], mid = list.reduce((a, q) => a + q.s, 0) / list.length * legs[c.e].len, gap = 3.6;
      cx.beginPath(); list.forEach((q, i) => { const p = on(c.e, mid + (i - (list.length - 1) / 2) * gap, c.way); cx[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); cx.lineWidth = 3.8; cx.strokeStyle = css.string; cx.stroke();
      if (list.length === 1) dot(on(c.e, mid, c.way), 2.1, css.string);
    }
    cx.font = `600 ${W < 520 ? 12.5 : 14}px Overpass, "Segoe UI", sans-serif`; cx.lineWidth = 3.5; cx.strokeStyle = css.field;
    const say = { Cleveland: [11, 5, 'left'], Toledo: [0, -12, 'center'], Cincinnati: [4, 21, 'left'], Dayton: [0, -12, 'center'], 'Columbus North': [-10, -3, 'right'], 'Columbus South': [11, 15, 'left'], Mansfield: [11, 5, 'left'], 'Elyria-Lorain': [0, -12, 'center'], 'Sandusky-Norwalk': [0, 21, 'center'], Clyde: [-4, -12, 'center'], Jeffersonville: [11, 17, 'left'] };
    const city = XY([-81.694, 41.499]), yard = XY(O.hubs[at.Cleveland].at);          // with the new projects on, Cleveland's name stands at the city, not at its yard
    const moved = { ...(shows.fresh ? { Cleveland: [city[0] - yard[0] + 6, city[1] - yard[1] + 4, 'left'], Cincinnati: [0, 23, 'center'], Mansfield: null, 'Columbus South': null, 'Elyria-Lorain': null } : {}), ...(shows.ports ? { Toledo: null, Cleveland: null, Cincinnati: null, 'Columbus South': null, 'Elyria-Lorain': null, 'Sandusky-Norwalk': null } : {}) };
    O.hubs.forEach((h, i) => { if (h.quiet) return; const p = XY(h.at), big = i === hub; dot(p, big ? 7 : 4.6, css.bg); dot(p, big ? 5 : 3, css.ink); const n = h.name in moved ? moved[h.name] : say[h.name]; if (!n && !big) return; if ((W < 520 || shows.mega) && !big && ['Jeffersonville', 'Elyria-Lorain', 'Sandusky-Norwalk', 'Clyde', ...(W < 340 ? ['Mansfield'] : [])].includes(h.name)) return; const [dx, dy, al] = n || [10, 5, 'left']; cx.textAlign = al; cx.strokeText(h.name, p[0] + dx, p[1] + dy); cx.fillStyle = css.ink; cx.fillText(h.name, p[0] + dx, p[1] + dy); });
    if (shows.mega) mega();
    for (const k of ['fresh', 'ports']) if (shows[k]) extra(k);
    if (spot) { const p = where(spot); cx.beginPath(); cx.arc(p[0], p[1], spot.kind ? 21 : 13, 0, 7); cx.lineWidth = 2.5; cx.strokeStyle = css.ink; cx.stroke(); }      // a ring round the place you picked
    if (follow) { const c = w.run.find(c => c.b === follow); if (c) { const p = on(c.e, c.s * legs[c.e].len, c.way); cx.beginPath(); cx.arc(p[0], p[1], 11, 0, 7); cx.lineWidth = 2.5; cx.strokeStyle = css.ink; cx.stroke(); } }

    const riding = w.run.length - w.wait, set = (id, v) => { if ($(id).textContent !== v) $(id).textContent = v; };
    set('clock', clock(t)); set('n-run', num(riding)); set('n-lock', riding ? Math.round(100 * locked / riding) + '%' : '0%'); set('n-str', num(w.str.size)); set('n-done', num(w.done));
    if ($('n-save')) set('n-save', '$' + num(w.done * (D.saved_per_box || 0)));
    if (document.activeElement !== $('time')) $('time').value = Math.round(t); if ($('time').getAttribute('aria-valuetext') !== clock(t)) $('time').setAttribute('aria-valuetext', clock(t));
    let line = B.length ? 'Tap a town to count its boxes, or follow one box.' : 'No boxes yet. The traffic engineer runs the real day in wave 2, and it plays here.';
    if (follow) { const c = w.run.find(c => c.b === follow), who = `${follow.what ? follow.what[0].toUpperCase() + follow.what.slice(1) : 'A box'}, ${follow.from} to ${follow.to}`; const how = c && { loading: 'loading at the factory port', alone: 'riding alone', catching: 'catching up with a string at 50 mph', locked: `locked in a string of ${(w.str.get(c.n + '|' + c.e + '|' + c.way) || [1]).length}`, splitting: 'splitting off at its stop', unloading: 'sliding off at the port' }[c.st]; line = t >= follow.t1 ? `${who}: delivered in ${num(follow.t1 - follow.t0)} minutes.` : t < follow.t0 ? `${who}: leaves at ${clock(follow.t0)}.` : `${who}: ${how}.`; }
    else if (spot) line = spot.t;
    else if (hub != null && B.length) line = `${O.hubs[hub].name}: ${num(inOut[hub][0])} boxes sent and ${num(inOut[hub][1])} received so far today.`;
    set('mapsay', line);
  }
  function tick(n) { frame = 0; const dt = Math.min(.1, (n - last) / 1000 || .016); last = n; if (going) { t += dt * pace; if (t >= D.minutes) { t = 0; follow = null; } paint(); } if (shown && going) frame = requestAnimationFrame(tick); }
  const wake = () => { if (!frame && shown && going) { last = performance.now(); frame = requestAnimationFrame(tick); } };
  const setGoing = v => { going = v; $('play').textContent = v ? 'Pause' : 'Play'; wake(); };
  $('play').addEventListener('click', () => setGoing(!going));
  $('time').max = D.minutes - 1; $('time').addEventListener('input', e => { t = +e.target.value; paint(); });
  $('faster').addEventListener('click', () => { pace = pace === 8 ? 2 : pace === 2 ? 25 : 8; $('faster').textContent = { 2: 'Slow', 8: 'Normal', 25: 'Fast' }[pace] + ' speed'; });
  const seen = () => { const r = cv.getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight - 60) cv.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'center' }); };      // brings the map back when a button below it changes it
  $('follow').addEventListener('click', () => {
    seen();
    const soon = B.filter(b => b.t0 > t + 1 && b.t0 < t + 40 && b.keys.some(k => k[3] === 'locked') && b.t1 < D.minutes), any = soon.length ? soon : B.filter(b => b.keys.some(k => k[3] === 'locked'));
    follow = any.sort((a, b) => b.keys.length - a.keys.length)[Math.floor(Math.random() * Math.min(12, any.length))]; hub = null; if (!soon.length) t = Math.max(0, follow.t0 - 1); pace = 2; $('faster').textContent = 'Slow speed'; setGoing(true); paint();
  });
  cv.addEventListener('click', e => { const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = 30, k = null; spot = null; for (const g in shows) if (shows[g]) for (const q of L[g]) { const p = where(q), d = Math.hypot(p[0] - x, p[1] - y) - (g === 'mega' ? 14 : 0); if (d < best) { best = d; spot = q; } } if (!spot) O.hubs.forEach((h, i) => { if (h.quiet) return; const p = XY(h.at), d = Math.hypot(p[0] - x, p[1] - y); if (d < best) { best = d; k = i; } }); hub = k; follow = null; paint(); if ($('mapsay').getBoundingClientRect().bottom > innerHeight) $('mapsay').scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'nearest' }); });
  document.querySelectorAll('[data-show]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.show; shows[k] = !shows[k]; b.setAttribute('aria-pressed', shows[k]); const twin = { fresh: 'ports', ports: 'fresh' }[k]; if (shows[k] && shows[twin]) { shows[twin] = false; document.querySelector(`[data-show="${twin}"]`).setAttribute('aria-pressed', false); } /* their names would cover each other */ if (!shows[k] && spot && L[k].includes(spot)) spot = null; if (shows[k]) { spot = L[k][0]; hub = follow = null; } paint(); }));
  document.querySelectorAll('[data-map]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.map, t = document.querySelector(`[data-show="${k}"]`); if (!shows[k]) t.click(); $('mapbox').scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' }); }));
  const ro = new ResizeObserver(size); ro.observe(cv.parentElement);
  const io = new IntersectionObserver(es => { shown = es[0].isIntersecting; wake(); }); io.observe(cv);
  new MutationObserver(size).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }); matchMedia('(prefers-color-scheme: dark)').addEventListener('change', size);
  document.fonts && document.fonts.ready.then(paint, () => {});
  for (const id of ['play', 'faster', 'follow', 'time']) $(id).disabled = !B.length;
  if (!B.length) going = false;
  setGoing(going); window.MAPDAY = { set: m => { t = m; paint(); }, state };
}
