// Gain on a phone when a model is turned a little more upright. node work/model3d-design/tools/tall2.js [fixed=1] [only=farm,line] yaws=-.35,-.45,-.55 tilt=.66
'use strict';
process.argv.splice(2, 0, 'x'); const { load, build, camera, O, num } = require('./look.js'), ctx = load(), list = O.only ? O.only.split(',') : Object.keys(ctx.SCENES), W = 390, H = 557, ys = (O.yaws || '-.3,-.4,-.5,-.6').split(',').map(Number);
for (const key of list) { const { S, d } = build(ctx, key), C = camera(W, H, d.box, d.corners), at = (y, t) => C.fit(y, t, 1.18).far, e = S.tall || S.view, now = at(...e); console.log(`${key.padEnd(14)} [${e}]  ` + ys.map(y => { const y2 = e[0] < -1.571 ? -Math.PI - y : y; return `${y2.toFixed(2)}: x${(now / at(y2, num('tilt', e[1]))).toFixed(2)}`; }).join('  ')); }
