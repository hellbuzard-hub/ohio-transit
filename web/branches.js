// Two short branches in place of the loop: a small map of Ohio. The numbers beside it come from work/lead/legs/ through data/facts.js. Drawn to the width it gets, so names stay readable on a phone.
'use strict';
{
  const O = window.OHIO, host = document.getElementById('branchmap'), out = O.outline, lon = out.map(p => p[0]), lat = out.map(p => p[1]), x0 = Math.min(...lon), x1 = Math.max(...lon), y0 = Math.min(...lat), y1 = Math.max(...lat), k = Math.cos(40.2 * Math.PI / 180);
  const hub = n => O.hubs.find(h => h.name === n).at, first = O.legs.filter(l => l.road === 'i71'), turnpike = O.legs.filter(l => l.road === 'turnpike'), rest = O.legs.filter(l => ['i75', 'i70', 'lordstown'].includes(l.road)), us35 = [hub('Jeffersonville'), [-83.93, 39.685], [-84.12, 39.74], [-84.19, 39.76]];
  const CITY = [['Cleveland', [-81.69, 41.50], 9, -3], ['Toledo', [-83.54, 41.65], -9, -5, 'end'], ['Columbus', [-83.0, 39.96], -9, 2, 'end'], ['Cincinnati', [-84.51, 39.10], 9, 9], ['Dayton', [-84.19, 39.76], -9, 5, 'end']];
  const WAIT = [['Lima', 'Lima', 8, 5], ['Findlay', 'Findlay', 8, 9], ['Sidney', 'Sidney-Anna', 8, 5], ['Springfield', 'Springfield', 0, 18, 'middle'], ['Middletown', 'Middletown', -9, 4, 'end'], ['Lordstown', [-80.87, 41.17], -2, 19, 'end']];
  function draw() {
    const W = Math.min(host.clientWidth, 620), small = W < 480, tiny = W < 320, left = tiny ? 34 : small ? 22 : 78, f = (W - left - (tiny ? 24 : 12)) / ((x1 - x0) * k), H = Math.round((y1 - y0) * f + 22), X = p => (left + (p[0] - x0) * k * f).toFixed(1), Y = p => (14 + (y1 - p[1]) * f).toFixed(1), path = (p, z = '') => 'M' + p.map(q => X(q) + ' ' + Y(q)).join('L') + z;
    const line = (ls, c) => ls.map(l => `<path class="${c}" d="${path(l.pts || l)}"/>`).join(''), name = (p, t, dx, dy, an, c) => `<text class="${c}" x="${+X(p) + dx}" y="${+Y(p) + dy}" text-anchor="${an || 'start'}">${t}</text>`;
    let b = `<path class="st" d="${path(out, 'Z')}"/>` + line(rest, 'rest') + line(first, 'casing') + line(first, 'first') + line(turnpike.concat([us35]), 'casing') + line(turnpike.concat([us35]), 'branch');
    if (!small) b += WAIT.map(([t, h, dx, dy, an]) => { const p = typeof h === 'string' ? hub(h) : h; return `<circle class="wait" cx="${X(p)}" cy="${Y(p)}" r="3.5"/>` + name(p, t, dx, dy, an, 'soft'); }).join('');
    b += CITY.map(([t, p, dx, dy, an]) => `<rect class="city" x="${+X(p) - 4.5}" y="${+Y(p) - 4.5}" width="9" height="9"/>` + name(p, t, dx, dy, an, 'big')).join('');
    host.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Map of Ohio. The first line runs from Cincinnati past Columbus to Cleveland. One branch runs from Cleveland to Toledo, the other from Jeffersonville to Dayton. The rest of the loop is dashed.">${b}</svg>`;
  }
  let w = 0; new ResizeObserver(() => { if (host.clientWidth > 60 && Math.abs(host.clientWidth - w) > 3) { w = host.clientWidth; draw(); } }).observe(host);
}
