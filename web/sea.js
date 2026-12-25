// The map from Columbus to the sea, and the bars that add up to 5,000 a day. Drawn to the width it gets, so words stay readable on a phone.
'use strict';
{
  const S = window.SEA, F = window.FACTS, $ = i => document.getElementById(i), host = $('seamap'), NS = (t, a, kid = '') => `<${t} ${Object.entries(a).map(([k, v]) => `${k}="${v}"`).join(' ')}>${kid}</${t}>`;
  function draw() {
    const W = host.clientWidth, small = W < 620, [x0, y0, x1, y1] = small ? [-84.9, 38.75, -73.75, 42.0] : S.window, k = Math.cos(40 * Math.PI / 180), f = W / ((x1 - x0) * k), H = Math.round((y1 - y0) * f), X = p => ((p[0] - x0) * k * f), Y = p => ((y1 - p[1]) * f), path = (p, z = '') => 'M' + p.map(q => X(q).toFixed(1) + ' ' + Y(q).toFixed(1)).join('L') + z;
    const word = (p, t, dx, dy, o = {}) => NS('text', { x: (X(p) + dx).toFixed(1), y: (Y(p) + dy).toFixed(1), 'text-anchor': o.an || 'start', class: o.c || '' }, t);
    let b = Object.entries(S.states).map(([n, ps]) => ps.map(p => NS('path', { d: path(p, 'Z'), class: n === 'OH' ? 'st oh' : 'st' })).join('')).join('');
    b += window.OHIO.legs.map(l => NS('path', { d: path(l.pts), class: 'own' })).join('') + S.trains.map(q => { const [a, c] = q, m = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2 + q[2]]; return NS('path', { d: `M${X(a).toFixed(1)} ${Y(a).toFixed(1)}Q${X(m).toFixed(1)} ${Y(m).toFixed(1)} ${X(c).toFixed(1)} ${Y(c).toFixed(1)}`, class: 'train' }); }).join('');
    b += NS('path', { d: path(S.route), class: 'casing' }) + NS('path', { d: path(S.route), class: 'sea' });
    b += S.tunnels.map(t => NS('path', { d: `M${(X(t) - 6).toFixed(1)} ${(Y(t) + 5).toFixed(1)}v-5a6 6 0 0 1 12 0v5z`, class: 'tun' })).join('');
    for (const q of S.stops) { if (small && q[5]) continue; b += NS('circle', { cx: X(q).toFixed(1), cy: Y(q).toFixed(1), r: q[4] ? 6.5 : 4, class: q[4] ? 'end' : 'stop' }); const [dx, dy, an] = small && q[6] ? q[6] : q[3]; b += word(q, q[2], dx, dy, { an, c: q[4] ? 'big' : '' }); }
    if (!small) b += S.others.map(q => NS('circle', { cx: X(q).toFixed(1), cy: Y(q).toFixed(1), r: 4, class: 'other' }) + word(q, q[2], ...q[3].slice(0, 2), { an: q[3][2], c: 'soft' })).join('');
    host.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${S.alt}">${b}</svg>`;
  }
  let w = 0; new ResizeObserver(() => { if (Math.abs(host.clientWidth - w) > 3) { w = host.clientWidth; draw(); } }).observe(host);
  // the bars: each source of boxes, and the total against what the line needs
  const top = Math.max(...S.need) * 1.04, pc = v => (100 * v / top).toFixed(2) + '%';
  $('fivelist').innerHTML = S.rows.map(r => `<div class="src${r.sum ? ' sum' : ''}"><div class="top"><b>${r.name}</b><b>$${r.n} million</b></div><div class="run"><i style="width:${pc(r.n)}"${r.kind ? ` class="${r.kind}"` : ''}></i>${r.sum ? S.need.map(v => `<u style="left:${pc(v)}"></u>`).join('') : ''}</div><p>${r.why}</p></div>`).join('');
  document.querySelectorAll('[data-s]').forEach(e => { e.innerHTML = S.say[e.dataset.s] || ''; });
  $('sealist').innerHTML = S.sea.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  $('portlist').innerHTML = S.ports.map(([k, v]) => `<li><b>${k}</b><span>${v}</span></li>`).join('');
}
