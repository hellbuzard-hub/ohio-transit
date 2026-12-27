// The first line, its two branches and the loop they replaced: a small map of Ohio. The numbers beside it come from work/lead/legs/ through data/facts.js. Drawn to the width it gets, so names stay readable on a phone.
'use strict';
{
  const O = window.OHIO, host = document.getElementById('branchmap'), out = O.outline, lon = out.map(p => p[0]), lat = out.map(p => p[1]), x0 = Math.min(...lon), x1 = Math.max(...lon), y0 = Math.min(...lat), y1 = Math.max(...lat), k = Math.cos(40.2 * Math.PI / 180);
  const first = O.legs.filter(l => l.road === 'first'), branch = O.legs.filter(l => l.road === 'branch'), rest = O.was;
  const CITY = [['Cleveland', [-81.69, 41.50], 9, -3], ['Toledo', [-83.54, 41.65], -9, -5, 'end'], ['Columbus', [-83.0, 39.96], -9, 2, 'end'], ['Cincinnati', [-84.51, 39.10], 9, 9], ['Dayton', [-84.19, 39.76], -9, 5, 'end']];
  const SIDE = { Lima: [8, 5], Findlay: [8, 9], Sidney: [8, 5], Springfield: [2, 19, 'middle'], Middletown: [-9, 4, 'end'], Lordstown: [-2, 19, 'end'] };
  function draw() {
    const W = Math.min(host.clientWidth, 620), small = W < 480, tiny = W < 320, left = tiny ? 34 : small ? 22 : 78, f = (W - left - (tiny ? 24 : 12)) / ((x1 - x0) * k), H = Math.round((y1 - y0) * f + 22), X = p => (left + (p[0] - x0) * k * f).toFixed(1), Y = p => (14 + (y1 - p[1]) * f).toFixed(1), path = (p, z = '') => 'M' + p.map(q => X(q) + ' ' + Y(q)).join('L') + z;
    const line = (ls, c) => ls.map(l => `<path class="${c}" d="${path(l.pts || l)}"/>`).join(''), name = (p, t, dx, dy, an, c) => `<text class="${c}" x="${+X(p) + dx}" y="${+Y(p) + dy}" text-anchor="${an || 'start'}">${t}</text>`;
    let b = `<path class="st" d="${path(out, 'Z')}"/>` + line(rest, 'rest') + line(first, 'casing') + line(first, 'first') + line(branch, 'casing') + line(branch, 'branch');
    if (!small) b += O.wait.map(([t, p]) => { const [dx, dy, an] = SIDE[t]; return `<circle class="wait" cx="${X(p)}" cy="${Y(p)}" r="3.5"/>` + name(p, t, dx, dy, an, 'soft'); }).join('');
    b += CITY.map(([t, p, dx, dy, an]) => `<rect class="city" x="${+X(p) - 4.5}" y="${+Y(p) - 4.5}" width="9" height="9"/>` + name(p, t, dx, dy, an, 'big')).join('');
    host.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Map of Ohio. The first line runs from Cincinnati past Columbus to Cleveland. One branch runs from Cleveland to Toledo, the other from Jeffersonville to Dayton. The loop they replaced is dashed.">${b}</svg>`;
  }
  let w = 0; new ResizeObserver(() => { if (host.clientWidth > 60 && Math.abs(host.clientWidth - w) > 3) { w = host.clientWidth; draw(); } }).observe(host);
}
