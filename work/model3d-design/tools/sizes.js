// How tidy are the names of a scene on many screens at one view? node work/model3d-design/tools/sizes.js <scene> [yaw= tilt=] [hide="start|start"] [wide=1] [fixed=1]
'use strict';
const { load, build, camera, names, O, num } = require('./look.js'), key = process.argv[2], ctx = load(), { S, d } = build(ctx, key); if (O.hide) for (const l of d.labels) if (O.hide.split('|').some(t => l.text.startsWith(t))) l.wide = true;
const sizes = O.wide === '1' ? [[1280, 624], [1000, 470], [1440, 702], [1100, 560], [1920, 800], [1024, 600], [800, 500]] : [[390, 557], [390, 700], [360, 475], [375, 536], [375, 440], [412, 604], [430, 615], [320, 430], [320, 375], [768, 780]];
let bad = 0; for (const [W, H] of sizes) { const small = W / H < 1, e = small && S.tall || S.view, C = camera(W, H, d.box, d.corners), v = C.fit(num('yaw', e[0]), num('tilt', e[1]), small ? 1.18 : 1.1, small ? undefined : d.broad); C.set(v); const n = names(ctx, d, C, null, false); bad += n.say.length; if (n.say.length) console.log(`${W}x${H}: ${n.say.join('; ')}`); }
console.log(`${key}: ${bad} faults on ${sizes.length} screens`);
