// A stage for scale models. While you turn it, it draws fast. When you stop, it adds up many pictures, each with the sun and sky moved a little, so shade turns soft and real.
'use strict';
window.makeStage = function (host, opt) {
  const T = THREE, o = opt || {}, V = (x, y, z) => new T.Vector3(x, y, z), still = o.still || matchMedia('(prefers-reduced-motion: reduce)').matches;
  const gl = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: !!o.keep }); host.prepend(gl.domElement);
  gl.outputEncoding = T.sRGBEncoding; gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFShadowMap; gl.setClearColor(0, 0); gl.autoClear = false;
  const ctx = gl.getContext(); ['EXT_color_buffer_float', 'EXT_color_buffer_half_float', 'OES_texture_float_linear'].forEach(e => ctx.getExtension(e));
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(26, 1, 1, 100); cam.up.set(0, 0, 1);
  const lin = c => new T.Color(c).convertSRGBToLinear(), sun = new T.DirectionalLight(lin('#fff0dc'), .88), sky = new T.DirectionalLight(lin('#dfe9fb'), 0), hemi = new T.HemisphereLight(lin('#eaf0fb'), lin('#cdbfb0'), .5), table = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShadowMaterial({ opacity: .42 }));
  for (const l of [sun, sky]) { l.castShadow = true; l.shadow.autoUpdate = false; scene.add(l, l.target); l.shadow.mapSize.set(o.map || 2048, o.map || 2048); } sky.shadow.mapSize.set(1024, 1024); [sun, sky, hemi].forEach(l => l.layers.enableAll()); scene.add(hemi, table); table.receiveShadow = true;
  const SUN = V(-.52, -.62, .82).normalize();

  // the pile of pictures
  const flat = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(); qs.add(quad); quad.frustumCulled = false;
  const vs = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const add = new T.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 u;uniform sampler2D t;uniform float a;void main(){gl_FragColor=texture2D(t,u)*a;}', uniforms: { t: { value: null }, a: { value: 1 } }, depthTest: false, depthWrite: false, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor });
  const show = new T.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 u;uniform sampler2D t;uniform float k,a;void main(){vec4 c=texture2D(t,u)*k;float w=clamp(c.a,0.,1.);vec3 q=w>.001?c.rgb/w:vec3(0.);q=mix(q*12.92,1.055*pow(max(q,vec3(.0031308)),vec3(1./2.4))-.055,step(.0031308,q));q=clamp(q,0.,1.);q=mix(q,q*q*(3.-2.*q),.16);gl_FragColor=vec4(q*w,w)*a;}', uniforms: { t: { value: null }, k: { value: 1 }, a: { value: 1 } }, depthTest: false, depthWrite: false, transparent: true, premultipliedAlpha: true });
  let one = null, pile = null, n = 0, soft = !o.flat; const N = o.samples || 96;
  const target = (w, h, d, fine) => { const q = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: d, stencilBuffer: false }); if (fine) q.depthTexture = new T.DepthTexture(w, h, T.UnsignedIntType); return q; }; // fine: 24 bits of depth, not 16, so that thin layers of a big model don't flicker
  const pass = (m, to) => { quad.material = m; gl.setRenderTarget(to); gl.render(qs, flat); };

  // the model on the stage
  let model = null, moving = null, R = 100, mid = V(0, 0, 0), half = [0, 0, 0, 0], corners = [], tick = null, clock = 0;
  const pose = (l, dir) => { // the shadow picture follows the camera, so shade stays sharp close up
    const r = Math.min(R, want.far * 2), c = l.shadow.camera, m = r < R ? want.at : mid; if (c.top !== r * 1.05) { c.left = c.bottom = -r * 1.05; c.right = c.top = r * 1.05; c.updateProjectionMatrix(); l.shadow.bias = -.0004; l.shadow.normalBias = r / 1100; }
    l.position.copy(m).addScaledVector(dir, R * 3); l.target.position.copy(m); l.target.updateMatrixWorld(); l.shadow.needsUpdate = true; };
  const depth = new T.MeshBasicMaterial({ colorWrite: false });
  const drop = g => g && g.traverse(m => { if (m.isMesh && !m.keep) { m.geometry.dispose(); if (m.material.map && m.material.map.image && m.material.map.image.width > 600) { m.material.map.dispose(); m.material.dispose(); } } });
  function put(q) { // q: { root, movers, box: [lx, ly, up, down], tick }
    if (model) { scene.remove(model); drop(model); } if (moving) { scene.remove(moving); drop(moving); }
    model = q.root; moving = q.movers || null; tick = q.tick || null; clock = 0; scene.add(model); if (moving) { moving.traverse(m => m.layers.set(1)); scene.add(moving); }
    const [a, b, up, down] = q.box; half = [a / 2, b / 2, up, down]; R = Math.hypot(a, b, up + down) / 2; mid.set(0, 0, (up - down) / 2 * .5); corners = [-1, 1].flatMap(x => [-1, 1].flatMap(y => [-down, up].map(z => V(x * a / 2, y * b / 2, z)))); if (q.corners) corners = q.corners; api.corners = corners;
    for (const l of [sun, sky]) { const c = l.shadow.camera; c.top = 0; c.near = R * 1.5; c.far = R * 4.6; }
    table.scale.set(R * 7, R * 7, 1); table.position.z = -down - R * .004; reset();
  }
  const reset = () => { n = 0; pose(sun, SUN); };

  // camera: turn, tilt, distance, and the point it looks at
  const view = { yaw: -1.2, tilt: .5, far: 900, at: V(0, 0, 0) }, want = { ...view, at: V(0, 0, 0) };
  const eye = v => { const r = v.far * Math.cos(v.tilt); return V(v.at.x + r * Math.cos(v.yaw), v.at.y + r * Math.sin(v.yaw), v.at.z + v.far * Math.sin(v.tilt)); };
  function fit(yaw, tilt, pad = 1.06, pts = corners, low = 0) { // the closest spot from which the whole model shows
    const f = V(Math.cos(tilt) * Math.cos(yaw), Math.cos(tilt) * Math.sin(yaw), Math.sin(tilt)), r = V(-Math.sin(yaw), Math.cos(yaw), 0), u = f.clone().cross(r), ty = Math.tan(cam.fov * Math.PI / 360), tx = ty * cam.aspect; const q = pts.map(p => [p.dot(r), p.dot(u), p.dot(f)]);
    const solve = (i, t) => { let a = -1e9, b = -1e9; for (const p of q) { a = Math.max(a, p[i] + p[2] * t); b = Math.max(b, -p[i] + p[2] * t); } return [(a + b) / 2 / t, (a - b) / 2]; }, X = solve(0, tx / pad), Y = solve(1, ty / pad), far0 = Math.max(X[0], Y[0]);
    const m = q.reduce((s, p) => s + p[2], 0) / q.length, at = r.clone().multiplyScalar(X[1]).addScaledVector(u, Y[1] - low * ty * far0).addScaledVector(f, m); return { yaw, tilt, far: far0 - m, at }; // m: turn the model round the middle of what is shown
  }
  function lens() { const e = eye(view), d = e.distanceTo(mid), gap = Math.hypot(Math.max(0, Math.abs(e.x) - half[0]), Math.max(0, Math.abs(e.y) - half[1]), Math.max(0, e.z - half[2], -half[3] - e.z)); cam.near = Math.max(R * .002, d - R * 1.6, gap * .7); // gap: from the eye to the box round the model
    cam.far = d + R * 5; cam.position.copy(e); cam.lookAt(view.at); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }

  const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
  function sample() {
    const w = one.width, h = one.height, i = n + 1; cam.setViewOffset(w, h, halton(i, 2) - .5, halton(i, 3) - .5, w, h);
    const a = halton(i, 5) * 6.2832, b = Math.sqrt(halton(i, 7)) * .035, g = halton(i, 2) * 6.2832, z = .06 + .94 * halton(i, 3), s = Math.sqrt(1 - z * z), t1 = V(-SUN.y, SUN.x, 0).normalize(), t2 = SUN.clone().cross(t1);
    pose(sun, SUN.clone().addScaledVector(t1, b * Math.cos(a)).addScaledVector(t2, b * Math.sin(a)).normalize()); pose(sky, V(s * Math.cos(g), s * Math.sin(g), z));
    sky.intensity = .98; hemi.intensity = .14; cam.layers.set(0); gl.setRenderTarget(one); gl.clear(); gl.render(scene, cam); cam.clearViewOffset();
    if (!n) { gl.setRenderTarget(pile); gl.clear(); } add.uniforms.t.value = one.texture; add.uniforms.a.value = 1 / 64; pass(add, pile); n++;
    sky.intensity = 0; hemi.intensity = .5;
  }
  function fast() { cam.layers.set(0); gl.setRenderTarget(null); gl.clear(); gl.render(scene, cam); }
  function pictures(a) { show.uniforms.t.value = pile.texture; show.uniforms.k.value = 64 / Math.max(1, n); show.uniforms.a.value = a; pass(show, null); }
  function people() { // the things that move, drawn over the still picture, hidden behind the model where they should be
    if (!moving) return; cam.layers.set(1); gl.render(scene, cam);
  }
  function under() { const hid = []; model.traverse(m => { if (m.isMesh && (m.name === 'mesh' || m.name === 'see')) { hid.push(m); m.visible = false; } }); table.visible = false; scene.overrideMaterial = depth; cam.layers.set(0); gl.render(scene, cam); scene.overrideMaterial = null; table.visible = true; hid.forEach(m => m.visible = true); }

  let shown = false, frame = 0, last = 0, quiet = 0; const now = () => performance.now() / 1000;
  function draw() {
    frame = 0; if (!model) return; const t = now(), dt = Math.min(.1, t - last || .016); last = t; const k = still ? 1 : 1 - Math.exp(-dt * 4); let d = 0;
    for (const q of ['yaw', 'tilt', 'far']) { const s = want[q] - view[q]; d += Math.abs(s) / (q === 'far' ? view.far : 1); view[q] += s * k; } d += view.at.distanceTo(want.at) / view.far; view.at.lerp(want.at, k);
    const turning = d > .0012; if (!turning) { Object.assign(view, { yaw: want.yaw, tilt: want.tilt, far: want.far }); view.at.copy(want.at); } if (turning && n) reset(); quiet = turning ? 0 : quiet + 1; lens();
    if (tick && moving && !still) { clock += dt; tick(clock); }
    const a = soft ? Math.max(0, Math.min(1, (n - 5) / 16)) : 0;
    if (soft && quiet > 2 && n < N) { sample(); for (let i = 1; i < (o.each || 1) && n < N; i++) sample(); }
    if (a < 1) fast(); else { gl.setRenderTarget(null); gl.clear(); } if (a > 0) pictures(a); if (moving) { if (a >= 1) under(); people(); }
    const names = o.after ? o.after(cam, turning) : false;
    if (shown && (turning || names || quiet < 4 || (soft && n < N) || (tick && moving && !still))) frame = requestAnimationFrame(draw);
  }
  const wake = () => { if (!frame && shown) frame = requestAnimationFrame(draw); };
  function size() {
    const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; const r = o.ratio || Math.min(devicePixelRatio || 1, 2); gl.setPixelRatio(r); gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
    if (one) { one.dispose(); pile.dispose(); } const W = Math.round(w * r), H = Math.round(h * r); const whole = () => { gl.setRenderTarget(one); return ctx.checkFramebufferStatus(ctx.FRAMEBUFFER) === ctx.FRAMEBUFFER_COMPLETE; }; one = target(W, H, true, gl.capabilities.isWebGL2); pile = target(W, H, false); if (!whole()) { one.dispose(); one = target(W, H, true); if (!whole()) soft = false; } gl.setRenderTarget(null);
    if (model) reset(); if (o.sized) o.sized(); wake();
  }
  const go = (q, jump) => { Object.assign(want, { yaw: q.yaw, tilt: q.tilt, far: q.far }); want.at.copy(q.at); if (jump || still) { Object.assign(view, { yaw: q.yaw, tilt: q.tilt, far: q.far }); view.at.copy(q.at); n = 0; if (model) reset(); } quiet = 0; wake(); };

  const touch = new Map(); let gap = 0, my = 0, moved = 0; const lim = () => { want.tilt = Math.max(.03, Math.min(1.5, want.tilt)); want.far = Math.max(Math.min(R * .12, 120), Math.min(R * 9, want.far)); };
  host.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; touch.set(e.pointerId, [e.clientX, e.clientY]); gap = 0; moved = 0; gl.domElement.setPointerCapture(e.pointerId); }); for (const q of ['pointerup', 'pointercancel']) addEventListener(q, e => touch.delete(e.pointerId));
  host.addEventListener('pointermove', e => {
    const p = touch.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; moved += Math.abs(dx);
    if (touch.size === 1) { if (e.shiftKey || e.buttons === 2) { const r = V(-Math.sin(want.yaw), Math.cos(want.yaw), 0), f = V(-Math.cos(want.yaw), -Math.sin(want.yaw), 0), s = want.far * .0011; want.at.addScaledVector(r, -dx * s).addScaledVector(f, dy * s); } else { want.yaw -= dx * .006; if (e.pointerType === 'mouse') want.tilt += dy * .005; } }
    touch.set(e.pointerId, [e.clientX, e.clientY]); if (touch.size === 2) { const [a, b] = [...touch.values()], g = Math.hypot(a[0] - b[0], a[1] - b[1]), m = (a[1] + b[1]) / 2; if (gap) { want.far *= gap / g; want.tilt += (m - my) * .006; } gap = g; my = m; } lim(); wake();
  });
  host.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey && !e.altKey) return; e.preventDefault(); want.far *= Math.exp(e.deltaY * .002); lim(); wake(); }, { passive: false });
  host.addEventListener('keydown', e => { const k = { ArrowLeft: [-.15, 0, 1], ArrowRight: [.15, 0, 1], ArrowUp: [0, .1, 1], ArrowDown: [0, -.1, 1], '+': [0, 0, .85], '=': [0, 0, .85], '-': [0, 0, 1.18] }[e.key]; if (!k) return; e.preventDefault(); want.yaw += k[0]; want.tilt += k[1]; want.far *= k[2]; lim(); wake(); });
  new ResizeObserver(size).observe(host); new IntersectionObserver(es => { shown = es[0].isIntersecting; if (shown) wake(); }).observe(host);
  const api = { T, gl, scene, cam, put, go, fit, view, want, wake, size, still, corners, get n() { return n; }, get one() { return one; }, get pile() { return pile; }, get ready() { return n >= N; }, get R() { return R; }, zoom(k) { want.far *= k; lim(); wake(); }, show(v) { shown = v; wake(); } };
  size(); return api;
};
