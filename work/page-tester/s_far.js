// On a phone: when you tap the map, is the answer on the screen? When you tap "Follow a box", is the map on the screen, and does it run? And the same for the 3D buttons.
module.exports = async (b) => {
  const J = async x => JSON.parse(await b.ask(`JSON.stringify(${x})`)), seen = id => `(()=>{const r=document.getElementById('${id}').getBoundingClientRect();const v=Math.min(innerHeight,r.bottom)-Math.max(0,r.top);return Math.max(0,Math.round(100*v/r.height))})()`;
  for (const [w, h] of [[390, 844], [390, 700], [320, 640]]) {
    await b.open('http://localhost:8765/index.html?n=-1', { w, h, scale: 1 }); await b.ask(`document.documentElement.style.scrollBehavior='auto'`); await b.wait(300);
    await b.ask(`document.getElementById('map').scrollIntoView({block:'center'})`); await b.wait(500); const m = await J(`(()=>{const r=document.getElementById('map').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()`);
    let hit = ''; for (let gy = .15; gy < .8 && !hit; gy += .04) for (let gx = .1; gx < .9; gx += .08) { await b.tap(m[0] + m[2] * gx, m[1] + m[3] * gy); const s = await b.ask(`document.getElementById('mapsay').textContent`); if (!/^Tap a town/.test(s)) { hit = s; break; } }
    console.log(`${w}x${h} map in the middle, tapped a town: "${hit.slice(0, 90)}" | answer on screen: ${await b.ask(seen('mapsay'))}%`);
    await b.shot('F_tap_' + w + '_' + h);
    await b.ask(`document.getElementById('follow').scrollIntoView({block:'end'})`); await b.wait(400); const r = await J(`(()=>{const r=document.getElementById('follow').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()`); await b.tap(r[0], r[1]); await b.wait(300); const c1 = await b.ask(`document.getElementById('clock').textContent`); await b.wait(4000); const c2 = await b.ask(`document.getElementById('clock').textContent`);
    console.log(`   tapped "Follow a box" at the foot of the screen: map on screen ${await b.ask(seen('map'))}%, clock ${c1} -> ${c2}, says "${await b.ask(`document.getElementById('mapsay').textContent`)}"`); await b.shot('F_follow_' + w + '_' + h);
    await b.ask(`document.getElementById('map').scrollIntoView({block:'center'})`); await b.wait(2500); console.log('   back at the map:', await b.ask(`document.getElementById('clock').textContent`), await b.ask(`document.getElementById('mapsay').textContent`)); await b.shot('F_back_' + w + '_' + h);
    // the car's buttons and its sentence
    await b.ask('scrollTo(0,0)'); await b.wait(200); console.log('   first screen: car', await b.ask(seen('stage')) + '%', 'sentence', await b.ask(seen('say')) + '%', 'buttons', JSON.stringify(await J(`[...document.querySelectorAll('[data-act]')].map(e=>{const r=e.getBoundingClientRect();return r.bottom<=innerHeight?'seen':'below'})`)));
  }
  // ring colour against its background
  console.log(await b.ask(`(()=>{const c=s=>{const d=document.createElement('canvas').getContext('2d');d.fillStyle=s;d.fillRect(0,0,1,1);return [...d.getImageData(0,0,1,1).data].slice(0,3)},L=a=>{const f=a.map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*f[0]+.7152*f[1]+.0722*f[2]},k=(a,b)=>{const x=L(a),y=L(b);return ((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(2)};const e=document.querySelector('[data-act="lock"]');e.focus();const o=getComputedStyle(e);let p=e.parentElement;while(p&&/rgba\\(0, 0, 0, 0\\)|transparent/.test(getComputedStyle(p).backgroundColor))p=p.parentElement;const bg=getComputedStyle(p).backgroundColor;return 'ring '+o.outlineColor+' '+o.outlineWidth+' offset '+o.outlineOffset+' on '+bg+' = '+k(c(o.outlineColor),c(bg))+' ; on the white button '+k(c(o.outlineColor),c(getComputedStyle(e).backgroundColor))})()`));
  console.log('ERR', JSON.stringify(b.errs));
};
