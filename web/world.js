// The whole plan in 3D: many models, one stage. A model is only built when you ask for it.
'use strict';
{
  const $ = id => document.getElementById(id), host = $('world'), small = matchMedia('(max-width: 760px), (pointer: coarse)').matches;
  const GROUPS = [['The state', ['ohio']], ['The line', ['beside', 'farm', 'line', 'track', 'firespur', 'control']], ['Cars and ports', ['cars', 'port', 'swap']], ['Beating China', ['factorypark', 'factoryinside', 'robots', 'millinside']], ['To the sea', ['seaport', 'tunnel', 'lakeport', 'hub']], ['Big projects', ['nuclear', 'steel', 'chips', 'washers', 'hangar', 'parcels', 'water']], ['The last piece', ['lab']]];
  let st = null, names = null, cur = '', data = null, spot = null, busy = false, next = '', on = true;
  $('wpick').innerHTML = GROUPS.map(([g, ks]) => `<div><b>${g}</b><div>${ks.filter(k => SCENES[k]).map(k => `<button data-plan="${k}" aria-pressed="false">${SCENES[k].name}</button>`).join('')}</div></div>`).join('');

  const narrow = () => host.clientWidth / host.clientHeight < 1, eye = () => narrow() && data.s.tall || data.s.view;
  let from = null;      // the button in the text that opened a model, so you can go back to it
  const road = (e, t) => { e.innerHTML = t.replace(/I-\d+/g, '<span class="nb">$&</span>'); };
  function words() {
    road($('wtitle'), spot ? spot.text : data.s.title); $('wsay').textContent = spot ? spot.why : data.s.note;
    $('wback').hidden = !spot; $('wopen').hidden = !(spot && spot.go); if (spot && spot.go) $('wopen').textContent = `Open the model: ${SCENES[spot.go].name}`;
  }
  function whole(jump) { spot = null; names.close = false; const v = eye(); st.go(narrow() ? st.fit(v[0], v[1], 1.18) : st.fit(v[0], v[1], 1.1, data.d.broad), jump); /* broad: what a wide screen must show, when that is more than on a phone */ names.mark(null); words(); }
  function near(l) { spot = l; names.close = true; const v = eye(); st.go({ yaw: v[0], tilt: v[1], far: (l.far || 900) * 2.2 * (narrow() ? 1.7 : 1), at: new THREE.Vector3(...l.at) }); words(); }
  const label = () => names.set(!on ? [] : data.d.labels.filter(l => !(l.wide && narrow())).map(l => ({ text: l.text, pin: l.pin, at: new THREE.Vector3(...l.at), tap: l.why ? () => near(l) : null })));

  function open(key) {
    if (busy) { next = key; return; } busy = true; next = ''; document.querySelectorAll('#wpick button').forEach(b => b.setAttribute('aria-pressed', b.dataset.plan === key)); road($('wtitle'), SCENES[key].title); $('wsay').textContent = 'Building the model…'; $('wback').hidden = $('wopen').hidden = true;
    setTimeout(() => {
      const s = SCENES[key], K = makeKit(THREE, 11), d = s.build(K, moreParts(K)), root = K.done(); if (d.shift) root.position.set(-d.shift[0], -d.shift[1], 0); if (d.tick) d.tick(0);
      cur = key; data = { s, d }; names.avoid([$('wtools')]); st.put({ root, box: d.box, corners: d.corners, movers: d.movers || null, tick: d.tick }); label(); whole(true); busy = false; if (next && next !== key) open(next); // a tap made while this one was being built
    }, 40);
  }
  function start(key) {
    if (st) return key && (busy || key !== cur) ? open(key) : 0;
    try { names = makeLabels(host); st = makeStage(host, { samples: small ? 48 : 96, each: small ? 1 : 2, map: small ? 1024 : 2048, after: cam => names.update(cam, st.corners), sized: () => { names.avoid([$('wtools')]); if (data && !spot) whole(true); } }); st.gl.localClippingEnabled = true; } catch (e) { host.classList.add('no3d'); $('wsay').textContent = 'These models need 3D, so the buttons are off.'; document.querySelectorAll('[data-plan], #wtools button').forEach(b => { b.disabled = true; }); return; }
    window.WORLD = st; open(key || 'ohio');
  }
  new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { o.disconnect(); start(); } }, { rootMargin: '500px' }).observe(host);
  addEventListener('click', e => { const b = e.target.closest('[data-plan]'); if (!b) return; start(b.dataset.plan); if (!b.closest('#wpick')) from = b; $('wfrom').hidden = !from; if (!b.closest('#wpick') || small) $('plan').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); });
  $('wfrom').onclick = () => { const b = from; from = null; $('wfrom').hidden = true; b.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' }); b.focus({ preventScroll: true }); };
  $('wback').onclick = () => whole(); $('wopen').onclick = () => spot && open(spot.go); $('wnear').onclick = () => st && st.zoom(.72); $('wfar').onclick = () => st && st.zoom(1.38);
  $('wnames').onclick = () => { if (!data) return; on = !on; $('wnames').textContent = on ? 'Hide names' : 'Show names'; label(); st.wake(); };
}
