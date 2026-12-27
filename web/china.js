// The section on beating China's prices: a what-if chart, the factory slider, the map of where Ohio's goods win, and the chain. Numbers: data/china.js.
{
const C = CHINA, $ = i => document.getElementById(i), pick = { have: 3, tax: 0, copy: 0 }, num = n => Math.round(n).toLocaleString('en-US');
document.querySelectorAll('[data-c]').forEach(e => { e.textContent = C.say[e.dataset.c]; });
const HAVE = ['An ordinary factory', 'Robots, day and night', 'Plus our own steel', 'Plus robots from Texas'], ROOM = 40;      // the chart runs from 40% dearer to 40% cheaper
const bar = g => `<li><b>${g.name}</b><span class="lane"><i></i><u></u></span><output></output></li>`;
const ours = C.goods.filter(g => g.plan), rest = C.goods.filter(g => !g.plan);
$('beatbars').innerHTML = ours.map(bar).join(''); $('beatrest').innerHTML = rest.map(bar).join('');
$('have').innerHTML = HAVE.map((t, i) => `<button data-have="${i}">${t}</button>`).join('');
function draw() {
  const win = [0, 0];
  [[ours, $('beatbars')], [rest, $('beatrest')]].forEach(([list, box], k) => list.forEach((g, i) => {
    const [v, chance] = g.grid[pick.have][pick.tax][pick.copy], li = box.children[i], fill = li.querySelector('i'), w = Math.min(Math.abs(v), ROOM) / ROOM * 50, r = Math.round(v);
    if (r > 0) win[k]++;
    li.className = r > 0 ? 'up' : r < 0 ? 'down' : ''; fill.style.left = (v < 0 ? 50 - w : 50) + '%'; fill.style.width = w + '%';
    li.querySelector('output').textContent = r > 0 ? r + '% cheaper' : r < 0 ? -r + '% dearer' : 'even'; li.querySelector('output').insertAdjacentHTML('beforeend', `<small>${Math.round(chance * 100)} in 100</small>`);
  }));
  document.querySelectorAll('[data-have]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.have === pick.have)); document.querySelectorAll('[data-tax]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.tax === pick.tax)); $('copyon').setAttribute('aria-pressed', !!pick.copy);
  const n = win[0], all = ours.length; $('beatsay').textContent = `${n === all ? 'All ' + C.say.kindsword : n === 0 ? 'None' : n + ' of the ' + all} beat${n === 1 ? 's' : ''} China${pick.copy ? ', even after China copies the robots' : ''}${['', ', with only the older import taxes', ', with today’s import taxes'][pick.tax]}. Of the other ${rest.length} kinds, ${win[1] || 'none'} do${win[1] === 1 ? 'es' : ''}.`;
  $('statesay').textContent = $('statesay').dataset.first; document.querySelectorAll('#tiles [aria-pressed=true]').forEach(b => b.setAttribute('aria-pressed', false)); tiles();
}
$('have').addEventListener('click', e => { const b = e.target.closest('[data-have]'); if (b) { pick.have = +b.dataset.have; draw(); } });
$('they').addEventListener('click', e => { const b = e.target.closest('[data-tax]'); if (b) { pick.tax = +b.dataset.tax; draw(); } }); $('copyon').onclick = () => { pick.copy ^= 1; draw(); };
// where in the country they win: one tile a state, darker when more of our goods are cheaper there
$('statesay').dataset.first = 'Tap a state.';
$('tiles').innerHTML = C.states.map(s => `<button data-st="${s.s}" style="grid-row:${s.at[0] + 1};grid-column:${s.at[1] + 1}">${s.s}</button>`).join('');
function tiles() { C.states.forEach((s, i) => { const n = ours.length - s.lost[pick.tax][pick.copy].length, b = $('tiles').children[i]; b.style.setProperty('--n', n / ours.length); b.classList.toggle('all', n === ours.length); b.classList.toggle('few', n < ours.length / 2); b.setAttribute('aria-label', `${s.name}: ${n} of ${ours.length} kinds are cheaper from Ohio`); }); }
$('tiles').addEventListener('click', e => { const b = e.target.closest('[data-st]'); if (!b) return; document.querySelectorAll('#tiles button').forEach(q => q.setAttribute('aria-pressed', q === b)); const s = C.states.find(q => q.s === b.dataset.st), l = s.lost[pick.tax][pick.copy]; $('statesay').textContent = `${s.name}: ${l.length ? `${l.length === ours.length ? 'none' : ours.length - l.length} of our ${ours.length} kinds ${ours.length - l.length === 1 ? 'is' : 'are'} cheaper from Ohio. China wins on ${l.length === ours.length ? 'all of them' : l.length > 3 ? 'the rest' : l.join('; ').toLowerCase()}.` : `all ${ours.length} kinds are cheaper from Ohio.`}`; });
// how many factories
const slide = $('nfac'); slide.max = C.slider.length - 1; slide.value = C.slider.findIndex(q => q.n === C.say.factories);
function fac() {
  const q = C.slider[slide.value]; $('facout').textContent = q.n ? `${q.n} factories` : 'No factories'; slide.setAttribute('aria-valuetext', $('facout').textContent);
  $('facfacts').innerHTML = [['Containers a day on the line', num(q.total)], ['People, on four crews', num(q.people)], ['Robots', num(q.robots)], ['Cost of the factories', q.n ? `$${q.busd} billion` : '$0']].map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  const w = v => v / C.slider[C.slider.length - 1].whole * 100; $('facbar').innerHTML = `<i style="width:${w(q.whole)}%"></i><u style="left:${w(C.upkeep)}%"></u>`;
  $('facsay').textContent = `With these factories and every other project in the plan, freight would bring the whole line about $${q.whole} million a year. The mark is what it costs to keep the line running, about $${C.upkeep} million. The tax pays to build it.`;
}
slide.oninput = fac; fac(); draw();
// the chain, and what comes first
if (C.chain.length) $('chain').innerHTML = C.chain.map(l => `<li class="${l.state}"><i aria-hidden="true"></i><div><b>${l.name}</b><em>${{ holds: 'Holds on paper', weak: 'Holds with a condition', missing: 'Missing' }[l.state]}</em><p>${l.say}</p>${l.fix ? `<p class="fix">${l.fix}</p>` : ''}</div></li>`).join('');
{ const st = k => C.chain.filter(l => l.state === k), W = ['none', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'], w = n => W[n] || n, low = s => s[0].toLowerCase() + s.slice(1), H = st('holds').length, gone = st('missing').map(l => low(l.name)); if (C.chain.length) $('chainsay').textContent = `All of this works only if every link holds. Of ${C.chain.length} links, ${H ? `${w(H)} ${H === 1 ? 'holds' : 'hold'} on paper, ` : ''}${w(st('weak').length)} hold with a condition and ${w(gone.length)} are missing: ${gone.slice(0, -1).join(', ')} and ${gone[gone.length - 1]}. No sum can make those. They are people who have to say yes.`; }
const step = q => `<li><span class="yr">${q.year}</span><div><b>${q.what}</b><p>${q.say}</p>${q.gate ? `<p class="fix">Only if: ${/^(Ohio|Congress|Washington)/.test(q.gate) ? q.gate : q.gate[0].toLowerCase() + q.gate.slice(1)}</p>` : ''}</div></li>`; $('order').innerHTML = C.order.slice(0, 3).map(step).join(''); $('order2').innerHTML = C.order.slice(3).map(step).join(''); $('ordermore').textContent = `See the other ${C.order.length - 3} steps, ${C.order[3].year} to ${C.order[C.order.length - 1].year}`;
}
