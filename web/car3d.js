// The 3D car. Draws the engineers' parts to scale, locks two cars together and slides a box off at a port.
// Units: 1 = 1 inch, x across the car, y along it, z up from the top of the rail. Needs three.js r128 and data/models.js.
{
  const M = window.MODELS, T = window.THREE, box = document.getElementById('stage'), $ = id => document.getElementById(id);
  const off = () => { box.classList.add('no3d'); $('say').textContent = 'These buttons need 3D, so they are off.'; document.querySelectorAll('[data-act]').forEach(b => { b.disabled = true; }); };
  if (!T) { off(); throw new Error('three.js did not load'); }
  const LEN = 524, FT = 12, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const V = (x, y, z) => new T.Vector3(x, y, z), rad = d => d * Math.PI / 180;

  function shapeOf(p) {
    let g, m = new T.Matrix4();
    if (p.shape === 'box') {
      g = new T.BoxGeometry(...p.size);
      if (p.turn) g.applyMatrix4(m.makeRotationFromEuler(new T.Euler(...p.turn.map(rad))));
      return g.translate(...p.at);
    }
    if (p.shape === 'cylinder') {
      g = new T.CylinderGeometry(p.radius, p.radius, p.length, p.radius > 8 ? 40 : 18);
      if (p.axis === 'x') g.rotateZ(Math.PI / 2);
      if (p.axis === 'z') g.rotateX(Math.PI / 2);
      if (p.turn) g.applyMatrix4(m.makeRotationFromEuler(new T.Euler(...p.turn.map(rad))));
      return g.translate(...p.at);
    }
    const s = new T.Shape(p.points.map(q => new T.Vector2(...q)));
    for (const h of p.holes || []) if (Array.isArray(h)) s.holes.push(new T.Path(h.map(q => new T.Vector2(...q))));
    g = new T.ExtrudeGeometry(s, { depth: p.to - p.from, bevelEnabled: false });
    if (p.plane === 'yz') g.applyMatrix4(m.makeBasis(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0))).translate(p.from, 0, 0);
    else if (p.plane === 'xz') g.applyMatrix4(m.makeBasis(V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))).translate(0, p.to, 0);
    else g.translate(0, 0, p.from);
    return g;
  }

  // one mesh for each colour in each group, so a phone has little to draw
  const paints = {}, tint = c => new T.Color(c).convertSRGBToLinear();
  const paint = c => paints[c] || (paints[c] = new T.MeshStandardMaterial({ color: tint(c), roughness: .62, metalness: .12 }));
  function build(model, skip = []) {
    const groups = {}, root = new T.Group();
    for (const p of model.parts) {
      if (skip.includes(p.group)) continue;
      const g = groups[p.group] || (groups[p.group] = {}), k = shapeOf(p);
      (g[p.color] || (g[p.color] = [])).push(k.index ? k.toNonIndexed() : k);
    }
    root.parts = {};
    for (const [name, colors] of Object.entries(groups)) {
      const group = new T.Group();
      for (const [color, list] of Object.entries(colors)) {
        const n = list.reduce((a, g) => a + g.attributes.position.count, 0), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
        let i = 0;
        for (const g of list) { pos.set(g.attributes.position.array, i); nor.set(g.attributes.normal.array, i); i += g.attributes.position.array.length; }
        const g = new T.BufferGeometry();
        g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('normal', new T.BufferAttribute(nor, 3));
        const mesh = new T.Mesh(g, paint(color)); mesh.castShadow = mesh.receiveShadow = true; group.add(mesh);
      }
      root.parts[name] = group; root.add(group);
    }
    return root;
  }

  // a 40 ft high-cube box with ribbed steel sides: 480 x 96 x 114 in, sitting at z = 46
  function container(color, word, ink) {
    const g = new T.Group(), mat = new T.MeshStandardMaterial({ color: tint(color), roughness: .7, metalness: .05 }), dark = paint('#3b3f42');
    const add = (geo, m = mat) => { const k = new T.Mesh(geo, m); k.castShadow = k.receiveShadow = true; g.add(k); return k; };
    const wave = (len, n, deep) => { const s = [], w = len / n; for (let i = 0; i < n; i++) { const a = -len / 2 + i * w; s.push([a, 0], [a + w * .36, 0], [a + w * .5, deep], [a + w * .86, deep]); } s.push([len / 2, 0]); return s; };
    const wall = (len, n) => { const line = wave(len, n, 1.6), s = new T.Shape(line.map(q => new T.Vector2(...q))); s.lineTo(len / 2, 2.2); s.lineTo(-len / 2, 2.2); return new T.ExtrudeGeometry(s, { depth: 104, bevelEnabled: false }); };
    for (const side of [1, -1]) {
      const long = wall(466, 42); long.applyMatrix4(new T.Matrix4().makeBasis(V(0, 1, 0), V(-side, 0, 0), V(0, 0, 1)));
      if (side < 0) long.scale(1, 1, 1);
      add(long.translate(side * 47, 0, 51)).material.side = T.DoubleSide;
      const end = wall(84, 8); end.applyMatrix4(new T.Matrix4().makeBasis(V(1, 0, 0), V(0, -side, 0), V(0, 0, 1)));
      add(end.translate(0, side * 239, 51));
      add(new T.BoxGeometry(4, 480, 6).translate(side * 46, 0, 49)); add(new T.BoxGeometry(4, 480, 4).translate(side * 46, 0, 157.5));
      for (const e of [1, -1]) {
        add(new T.BoxGeometry(6, 6, 104).translate(side * 45, e * 237, 103));
        for (const z of [48.5, 157.7]) add(new T.BoxGeometry(6.6, 7.2, 4.8).translate(side * 44.9, e * 236.6, z), dark);
      }
    }
    add(new T.BoxGeometry(90, 474, 1.5).translate(0, 0, 158.6)); add(new T.BoxGeometry(92, 474, 5).translate(0, 0, 49));
    const c = document.createElement('canvas'); c.width = 1024; c.height = 200;
    const face = new T.CanvasTexture(c); face.encoding = T.sRGBEncoding; const write = () => {
      const x = c.getContext('2d'); x.clearRect(0, 0, 1024, 200); x.fillStyle = ink; x.font = '150px "Saira Stencil One", "Arial Black", sans-serif';
      x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(word, 512, 108, 990); face.needsUpdate = true; api.wake && api.wake();
    };
    write(); document.fonts && document.fonts.load('150px "Saira Stencil One"').then(write, () => {});
    for (const side of [1, -1]) {
      const p = new T.Mesh(new T.PlaneGeometry(300, 58), new T.MeshStandardMaterial({ map: face, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2 }));
      p.applyMatrix4(new T.Matrix4().makeBasis(V(0, side, 0), V(0, 0, 1), V(side, 0, 0))); p.position.set(side * 48.3, 0, 112); g.add(p);
    }
    return g;
  }

  const api = window.CAR3D = {};
  let gl;
  try { gl = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' }); } catch (e) { off(); throw e; }
  gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFSoftShadowMap; gl.outputEncoding = T.sRGBEncoding;
  box.prepend(gl.domElement);
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(32, 1, 20, 9000); cam.up.set(0, 0, 1);
  scene.add(new T.HemisphereLight('#ffffff', '#b98f84', .95));
  const sun = new T.DirectionalLight('#fff4ea', 1.5); sun.position.set(-420, 260, 900); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -700, right: 700, top: 700, bottom: -700, near: 100, far: 2200 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = 1.2;
  scene.add(sun, sun.target);

  // track: two rails on a concrete slab, 56.5 in apart inside, and the power strip beside it
  const solid = (geo, c, cast = true) => { const m = new T.Mesh(geo, paint(c)); m.castShadow = cast; m.receiveShadow = true; scene.add(m); return m; };
  const track = new T.Group(); scene.add(track);
  const lay = (geo, c) => { const m = new T.Mesh(geo, paint(c)); m.castShadow = m.receiveShadow = true; track.add(m); return m; };
  lay(new T.BoxGeometry(124, 3200, 10).translate(0, 0, -11.6), '#aaa29b');
  for (const s of [1, -1]) { lay(new T.BoxGeometry(2.9, 3200, 1.8).translate(s * 29.7, 0, -.9), '#8f8a86'); lay(new T.BoxGeometry(1, 3200, 4).translate(s * 29.7, 0, -3.8), '#6f5f58'); lay(new T.BoxGeometry(6, 3200, .8).translate(s * 29.7, 0, -6.2), '#6f5f58'); }
  const strip = lay(new T.BoxGeometry(4, 3200, 4).translate(62, 0, 12.4), '#d8d2cb');
  const ties = new T.Group(); track.add(ties);
  for (let y = -1600; y <= 1600; y += 50) for (const s of [1, -1]) { const m = new T.Mesh(new T.BoxGeometry(14, 7, 1.2).translate(s * 29.7, y, -6), paint('#8a837d')); ties.add(m); }
  const floor = new T.Mesh(new T.PlaneGeometry(9000, 9000), new T.ShadowMaterial({ opacity: .28 })); floor.position.z = -16.7; floor.receiveShadow = true; scene.add(floor);

  // a person, 5 ft 9 in, for size
  const man = new T.Group(), limb = (r, h, x, y, z, c) => { const m = new T.Mesh(new T.CylinderGeometry(r, r * .86, h, 14).rotateX(Math.PI / 2).translate(x, y, z), paint(c)); m.castShadow = true; man.add(m); };
  limb(3.1, 33, 0, -4, 16.5, '#2d3a4a'); limb(3.1, 33, 0, 4, 16.5, '#2d3a4a'); limb(7, 25, 0, 0, 45, '#f0f2e8'); limb(2.3, 25, 0, -9.6, 44, '#f0f2e8'); limb(2.3, 25, 0, 9.6, 44, '#f0f2e8');
  const head = new T.Mesh(new T.SphereGeometry(4.6, 18, 14).translate(0, 0, 64.4), paint('#b98a6c')); head.castShadow = true; man.add(head);
  const hat = new T.Mesh(new T.SphereGeometry(5.3, 18, 9, 0, 7, 0, 1.6).rotateX(Math.PI / 2).translate(0, 0, 65), paint('#ffffff')); man.add(hat);
  man.position.set(-104, 150, -16.6); scene.add(man);

  function makeCar(color, word, ink) {
    const g = new T.Group(), body = build(M.car, ['box']), load = container(color, word, ink), locks = [];
    for (const back of [false, true]) { const l = build(M.lock); if (back) l.rotation.z = Math.PI; locks.push(l); g.add(l); }
    g.add(body, load); scene.add(g);
    for (const w of ['wheels-front', 'wheels-rear']) { const k = body.parts[w], y = w === 'wheels-front' ? 168 : -168; k.children.forEach(m => m.geometry.translate(0, -y, -16.5)); k.position.set(0, y, 16.5); }
    return { g, body, load, front: locks[0], back: locks[1] };
  }
  const A = makeCar('#f1efec', 'OHIO', '#7a2318'), B = makeCar('#2f5d7c', 'SWARM LINE', '#ffffff'), F = window.FACTS;

  // the data stencil every freight car carries: its name, its own weight and the most it may carry
  [A, B].forEach((c, i) => {
    const k = document.createElement('canvas'); k.width = 1024; k.height = 56; const map = new T.CanvasTexture(k); map.encoding = T.sRGBEncoding;
    const write = () => { const x = k.getContext('2d'); x.clearRect(0, 0, 1024, 56); x.fillStyle = '#fff'; x.font = '44px "Saira Stencil One", "Arial Black", sans-serif'; x.textBaseline = 'middle'; x.fillText(`OSL ${i + 1}   LT WT ${F.plate[0][1].replace(',', '').toUpperCase()}   LD LMT ${F.plate[1][1].replace(',', '').toUpperCase()}`, 6, 30, 1010); map.needsUpdate = true; api.wake && api.wake(); };
    write(); document.fonts && document.fonts.load('44px "Saira Stencil One"').then(write, () => {});
    for (const side of [1, -1]) { const m = new T.Mesh(new T.PlaneGeometry(228, 12.5), new T.MeshStandardMaterial({ map, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2 })); m.applyMatrix4(new T.Matrix4().makeBasis(V(0, side, 0), V(0, 0, 1), V(side, 0, 0))); m.position.set(side * 47.8, 0, 35); c.g.add(m); }
  });

  // sizes, drawn as lines with ticks at both ends
  const dims = new T.Group(); scene.add(dims); dims.visible = false;
  const white = new T.MeshBasicMaterial({ color: '#ffffff' }), bar = (a, b, w = 1.3) => { const d = b.clone().sub(a), m = new T.Mesh(new T.CylinderGeometry(w, w, d.length(), 8), white); m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); dims.add(m); };
  const ftin = v => `${Math.floor(Math.round(v) / 12)} ft ${Math.round(v) % 12} in`, sizes = [
    [V(-84, -262, -6), V(-84, 262, -6), V(16, 0, 0), `${ftin(F.size.len)}, lock to lock`], [V(-66, 246, 0), V(-66, 246, F.size.top), V(0, 14, 0), `${ftin(F.size.top)} above the rail`],
    [V(-48, -240, F.size.top + 12), V(48, -240, F.size.top + 12), V(0, 0, 9), '8 ft wide'], [V(-60, -252, 0), V(-60, -252, F.size.floor), V(0, 12, 0), `Box floor: ${F.size.floor} in`]];
  for (const [a, b, tick] of sizes) { bar(a, b); for (const e of [a, b]) bar(e.clone().sub(tick), e.clone().add(tick), 1); }
  const port = build(M.port, ['box']); scene.add(port); port.visible = false;

  // plays one of the engineers' move lists at time t
  const ease = u => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u);
  function pose(target, moves, t) {
    const at = {};
    for (const m of moves) {
      const u = ease((t - m.start_s) / (m.end_s - m.start_s || 1)), a = at[m.group] || (at[m.group] = { s: V(0, 0, 0), r: [] });
      if (m.slide) a.s.add(V(...m.slide).multiplyScalar(u));
      if (m.turn && m.turn.degrees) a.r.push([m.turn, u]);
    }
    for (const [name, a] of Object.entries(at)) {
      const g = name === 'box' ? target.box : target.parts[name]; if (!g) continue;
      g.matrixAutoUpdate = false; const k = new T.Matrix4().makeTranslation(a.s.x, a.s.y, a.s.z);
      for (const [turn, u] of a.r) { const c = V(...turn.about), ax = V(+(turn.axis === 'x'), +(turn.axis === 'y'), +(turn.axis === 'z')); k.multiply(new T.Matrix4().makeTranslation(c.x, c.y, c.z)).multiply(new T.Matrix4().makeRotationAxis(ax, rad(turn.degrees * u))).multiply(new T.Matrix4().makeTranslation(-c.x, -c.y, -c.z)); }
      g.matrix.copy(k);
    }
  }
  const hook = (lock, open) => { const q = open * .45; pose(lock, M.lock.moves.filter(m => m.group !== 'power-lid'), .45 * open); lock.parts['power-lid'] && pose({ parts: lock.parts }, [{ ...M.lock.moves.find(m => m.group === 'power-lid'), start_s: 0, end_s: 1 }], lock.lid || 0); };

  // camera: drag sideways to turn it, two fingers to zoom and tilt
  const view = { yaw: -2.35, tilt: .3, far: 900, at: V(0, 0, 70) }, want = { ...view, at: view.at.clone() };
  const shots = {
    look: () => wide() ? { yaw: -2.5, tilt: .17, far: 790, at: V(0, 0, 66) } : { yaw: -2.2, tilt: .2, far: 1130, at: V(0, 0, 70) },
    inside: () => wide() ? { yaw: -2.78, tilt: .42, far: 700, at: V(0, 0, 24) } : { yaw: -2.32, tilt: .5, far: 1020, at: V(0, 0, 24) },
    sizes: () => wide() ? { yaw: -2.5, tilt: .2, far: 880, at: V(0, 0, 74) } : { yaw: -2.24, tilt: .24, far: 1290, at: V(0, 0, 74) },
    gap: () => ({ yaw: -2.72, tilt: .3, far: wide() ? 640 : 800, at: V(0, -290, 50) }),
    lock: () => ({ yaw: -2.86, tilt: .98, far: wide() ? 112 : 128, at: V(2, -262, 34) }),
    pair: () => ({ yaw: -2.3, tilt: .2, far: wide() ? 1360 : 2050, at: V(0, -262, 60) }),
    port: () => ({ yaw: -2.62, tilt: .42, far: wide() ? 900 : 1420, at: V(110, 0, 52) }),
  };
  const wide = () => box.clientWidth > box.clientHeight * 1.25;
  const go = (name, jump) => { const s = shots[name](); Object.assign(want, s); if (jump || still) { Object.assign(view, s, { at: s.at.clone() }); } wake(); };

  // turns a group glassy, so what is behind it shows
  const glass = {};
  function clear(g, a) { g.traverse(m => { if (!m.isMesh) return; m.solid = m.solid || m.material; if (a === 1) { m.material = m.solid; m.castShadow = true; return; } const k = m.solid.uuid + a; if (!glass[k]) { glass[k] = m.solid.clone(); Object.assign(glass[k], { transparent: true, opacity: a * (m.solid.map ? .6 : 1), depthWrite: false }); } m.material = glass[k]; m.castShadow = false; }); }
  const say = t => { const e = $('say'); if (e.textContent !== t) e.textContent = t; };
  let act = null, act2 = 0, t0 = 0, names = '', last = 0, busy = 0, roll = 0;
  const see = (g, on) => { g.visible = on; };
  // the two noses that meet: covers glassy, so the red hooks and yellow links inside show
  const peek = on => { for (const l of [A.back, B.front]) for (const [k, a] of [['nose', .2], ['power-head', .07], ['power-lid', .07], ['servo', .16]]) if (l.parts[k]) clear(l.parts[k], on ? a : 1); };
  function rest() {
    act = null; see(dims, false); A.g.position.set(0, 0, 0); A.load.position.set(0, 0, 0); A.load.matrixAutoUpdate = true; B.g.position.y = -LEN - 900; see(B.g, false); see(port, false); see(strip, true); see(A.load, true); see(A.body.parts.covers, true); see(man, true); man.position.set(-104, 150, -16.6);
    peek(false); see(A.body.parts['corner-locks'], true); for (const c of [A, B]) for (const l of [c.front, c.back]) { l.lid = 0; hook(l, 0); }
    for (const c of [A, B]) { clear(c.load, 1); clear(c.body.parts.frame, 1); clear(c.body.parts.sensors, 1); clear(c.body.parts.covers, 1); }
  }
  const acts = {
    look() { rest(); go('look'); say('One car, one 40 ft box, to scale. The person is 5 ft 9 in tall.'); },
    inside() { rest(); see(A.load, false); see(A.body.parts.covers, false); clear(A.body.parts.frame, .22); go('inside'); say('Box and covers off, frame made clear. Tap a name to see what the part does.'); },
    sizes() { rest(); see(dims, true); go('sizes'); say('Real sizes. The box is a standard 40 ft shipping container, 9 ft 6 in tall.'); },
    lock() { rest(); see(B.g, true); see(man, false); B.g.position.y = -LEN - 74; act = 'lock'; act2 = 0; t0 = now(); go('gap'); },
    slide() { rest(); see(port, true); see(strip, false); see(man, false); A.load.matrixAutoUpdate = false; act = 'slide'; t0 = now(); go('port'); },
  };
  const now = () => performance.now() / 1000, SPEED = 5;
  function step(t) {
    if (act === 'lock') {
      const V6 = 10.56, GAP = 74, go1 = GAP / V6, u = t - go1;     // 0.6 mph is 10.56 in a second, shown at true speed
      B.g.position.y = -LEN - Math.max(0, GAP - V6 * t);
      if (t > 2.4 && !act2) { act2 = 1; go('lock'); peek(true); for (const c of [A, B]) { clear(c.load, .13); clear(c.body.parts.sensors, .2); clear(c.body.parts.frame, .35); } }
      const open = u < 0 ? 0 : u < .35 ? u / .35 : u < 1.1 ? 1 - ease((u - .35) / .75) : 0, lid = ease(u / .3);
      A.back.lid = B.front.lid = lid; hook(A.back, open); hook(B.front, open);
      if (u < 0) say(`Closing at 0.6 mph, slower than a stroll. Gap ${(GAP - V6 * t) < 24 ? Math.ceil(GAP - V6 * t) + ' in' : ((GAP - V6 * t) / FT).toFixed(1) + ' ft'}.`);
      else if (u < 1.9) say(`Touch. The red hooks turn, catch and are blocked: ${Math.min(u, 1.9).toFixed(1)} s`);
      else if (u < 5.2) say('Locked and tug-tested in 1.1 to 2.1 seconds. The worst iced case takes 2.7.');
      else { say('Now they run as one. Up to 10 cars ride in a string.'); if (act2 < 2) { act2 = 2; peek(false); go('pair'); for (const c of [A, B]) { clear(c.load, 1); clear(c.body.parts.sensors, 1); clear(c.body.parts.frame, 1); } } roll = Math.min(66 * 12, (u - 5.2) * 240); if (u > 14) { roll = 0; act = null; } }
      return act;
    }
    if (act === 'slide') {
      const s = t * SPEED, list = M.port.moves;
      pose({ parts: port.parts, box: A.load }, list, s);
      const m = list.filter(q => q.start_s <= s && s < q.end_s).pop();
      const clock = `${Math.floor(Math.min(s, 92) / 60)}:${String(Math.floor(Math.min(s, 92) % 60)).padStart(2, '0')}`;
      if (s < 5) say('The car stops within an inch. No crane, and nobody steps in.');
      else if (s < 93) say(`${m ? m.what : 'Checking'}. Real time ${clock}, shown ${SPEED} times faster.`);
      else { say('Done. A box takes about 2 minutes, or 4.4 in the slowest ordinary case. The car can go.'); A.g.position.y = ease((s - 95) / 60) * 1500; const k = A.load.matrix; if (s > 95) { A.load.matrix.elements[13] = -A.g.position.y; } if (s > 155) act = null; }
      return act;
    }
  }

  // labels
  const pick = ['Servo motor, front left', 'Servo motor, rear left', 'Battery 1, 60 kWh', 'Battery 2, 60 kWh', 'Fire wall', 'Radiator', 'Motor drives', 'Magnetic track brake', 'Pickup shoe', 'Side beam'];
  const inside = M.car.labels.filter(l => pick.includes(l.text)).concat([{ text: 'Lock', at: [0, 262, 36] }]).map(l => { const text = l.text.replace(/,.*/, ''); return { text, at: V(...l.at), tap: () => { say(F.parts[text]); wake(); } }; });
  const names3d = makeLabels(box), shell = [-1, 1].flatMap(x => [-1, 1].flatMap(y => [6, 52].map(z => V(x * 58, y * 262, z))));
  const makeTag = (text, at) => { const e = document.createElement('span'); e.className = 'tag'; e.textContent = text; $('tags').append(e); return { e, at }; };
  const tags = sizes.map(([a, b, , text]) => makeTag(text, a.clone().add(b).multiplyScalar(.5)));
  function label() {
    if (names === 'inside' && !act) { if (names3d.update(cam, shell, still)) busy = Math.max(busy, now() + .2); }
    const on = names === 'sizes' && !act, w = box.clientWidth, h = box.clientHeight, put = [];
    $('tags').hidden = !on; if (!on) return;
    for (const t of tags.map(t => ({ t, p: t.at.clone().project(cam) })).sort((a, b) => b.p.y - a.p.y)) {
      let x = (t.p.x * .5 + .5) * w, y = (-t.p.y * .5 + .5) * h - 13; const wd = t.t.e.offsetWidth || 90; x = Math.max(wd / 2 + 6, Math.min(w - wd / 2 - 6, x));
      for (let i = 0; i < 12; i++) if (put.some(q => Math.abs(q[0] - x) < (q[2] + wd) / 2 + 4 && Math.abs(q[1] - y) < 27)) y += 9;
      put.push([x, y, wd]); t.t.e.style.transform = `translate(${x - wd / 2}px,${Math.max(4, Math.min(h - 28, y))}px)`;
    }
  }

  function size() { const w = box.clientWidth, h = box.clientHeight; gl.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); wake(); }
  let shown = true, frame = 0;
  function wake() { busy = now() + 1.5; if (!frame && shown) frame = requestAnimationFrame(draw); }
  api.wake = wake;
  function draw() {
    frame = 0; const n = now(), dt = Math.min(.1, n - last || .016); last = n;
    if (act) { step(n - t0); busy = n + 1; }
    const k = still ? 1 : 1 - Math.exp(-dt * 4.2);
    for (const q of ['yaw', 'tilt', 'far']) view[q] += (want[q] - view[q]) * k;
    view.at.lerp(want.at, k);
    if (roll) { ties.position.y = -((n * roll) % 50); for (const c of [A, B]) for (const w of ['wheels-front', 'wheels-rear']) c.body.parts[w].rotation.x = -(n * roll / 16.5) % 6.283; }
    const r = view.far * Math.cos(view.tilt); cam.position.set(view.at.x + r * Math.cos(view.yaw), view.at.y + r * Math.sin(view.yaw), view.at.z + view.far * Math.sin(view.tilt)); cam.lookAt(view.at);
    sun.position.set(view.at.x - 420, view.at.y + 260, 900); sun.target.position.copy(view.at);
    gl.render(scene, cam); label();
    if (shown && n < busy) frame = requestAnimationFrame(draw);
  }

  const touch = new Map(); let gap = 0, mid = 0;
  box.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; touch.set(e.pointerId, [e.clientX, e.clientY]); gap = 0; box.setPointerCapture && gl.domElement.setPointerCapture(e.pointerId); });
  addEventListener('pointerup', e => touch.delete(e.pointerId)); addEventListener('pointercancel', e => touch.delete(e.pointerId));
  box.addEventListener('pointermove', e => {
    const p = touch.get(e.pointerId); if (!p) return;
    if (touch.size === 1) { want.yaw -= (e.clientX - p[0]) * .007; if (e.pointerType === 'mouse') want.tilt = Math.max(.02, Math.min(1.45, want.tilt + (e.clientY - p[1]) * .005)); }
    touch.set(e.pointerId, [e.clientX, e.clientY]);
    if (touch.size === 2) { const [a, b] = [...touch.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), m = (a[1] + b[1]) / 2; if (gap) { want.far = Math.max(90, Math.min(3200, want.far * gap / d)); want.tilt = Math.max(.02, Math.min(1.45, want.tilt + (m - mid) * .006)); } gap = d; mid = m; }
    wake();
  });
  box.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey && !e.altKey) return; e.preventDefault(); want.far = Math.max(90, Math.min(3200, want.far * Math.exp(e.deltaY * .002))); wake(); }, { passive: false });
  box.addEventListener('keydown', e => { const k = { ArrowLeft: [-.15, 0, 1], ArrowRight: [.15, 0, 1], ArrowUp: [0, .1, 1], ArrowDown: [0, -.1, 1], '+': [0, 0, .85], '=': [0, 0, .85], '-': [0, 0, 1.18] }[e.key]; if (!k) return; e.preventDefault(); want.yaw += k[0]; want.tilt = Math.max(.02, Math.min(1.45, want.tilt + k[1])); want.far = Math.max(90, Math.min(3200, want.far * k[2])); wake(); });

  api.run = name => { names = name === 'inside' || name === 'sizes' ? name : ''; names3d.set(names === 'inside' ? inside : []); roll = 0; acts[name](); document.querySelectorAll('[data-act]').forEach(b => b.setAttribute('aria-pressed', b.dataset.act === name)); wake(); };
  api.jump = (name, t) => { api.run(name); for (let q = 0; q < t; q += .05) if (act) step(q); t0 = now() - t; Object.assign(view, want, { at: want.at.clone() }); wake(); }; // for testing
  document.querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => api.run(b.dataset.act)));
  new ResizeObserver(size).observe(box);
  new IntersectionObserver(es => { shown = es[0].isIntersecting; if (shown) wake(); }).observe(box);
  size(); api.run('look'); go('look', true);
}
