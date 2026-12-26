// Several moments of a moving model on one picture. node work/model3d-design/tools/times.js <scene> out=file.png at="x,y,z,far,yaw,tilt" ts="0,1.2,5" [w=480] [h=340] [cols=4]
'use strict';
const D='./look.js';
const { load, build, gather, camera, draw, png, pen, V, O, num } = require(D), key = process.argv[2], ctx = load(), { S, d, root } = build(ctx, key), G = gather(root);
const w=num('w',480),h=num('h',340),ts=O.ts.split(',').map(Number),cols=num('cols',4),rows=Math.ceil(ts.length/cols),W=w*cols,H=h*rows,all=new Uint8Array(W*H*4).fill(255),[x,y,z,far,yaw,tilt]=O.at.split(',').map(Number),C=camera(w,h,d.box,d.corners);
C.set({yaw,tilt,far:far*2.2,at:V(x,y,z)});
ts.forEach((t,i)=>{ if(d.tick)d.tick(t); const M=d.movers?gather(d.movers,true):null, px=draw(G,M,C,{ss:2,sky:num('sky',6),down:d.box[3]}),ox=(i%cols)*w,oy=Math.floor(i/cols)*h; for(let r=0;r<h;r++)all.set(px.subarray(r*w*4,(r+1)*w*4),((oy+r)*W+ox)*4); const p=pen(all,W,H); p.rect(ox,oy,60,14,[255,255,255]); p.text('t '+t,ox+4,oy+3,[36,21,19]); });
png(O.out,W,H,all); console.log(key,ts.length,'moments');
