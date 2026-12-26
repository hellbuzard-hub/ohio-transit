// Turns the phone on its side and back while names are showing, many times. Do the names stay?
module.exports = async (b, args) => {
  const n = +(args[0] || 12); await b.open('http://localhost:8765/index.html?n=-1', { w: 390, h: 844, scale: 1 }); await b.wait(500);
  const see = sel => b.ask(`(()=>{const t=[...document.querySelectorAll('${sel} button.tag')],s=document.querySelector('${sel}');return t.filter(q=>q.style.visibility!=='hidden').length+'/'+t.length+' ('+s.clientWidth+'x'+s.clientHeight+')'})()`);
  const dim = (w, h) => b.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: true });
  for (const [sel, go] of [['#stage', `CAR3D.run('inside')`], ['#world', `document.querySelector('#wpick button[data-plan="steel"]').click()`]]) {
    await b.ask(`document.documentElement.style.scrollBehavior='auto';document.querySelector('${sel}').scrollIntoView()`); await b.wait(900); await b.ask(go); await b.wait(3500); await b.ask(`document.querySelector('${sel}').scrollIntoView()`); console.log(sel, 'before:', await see(sel)); const bad = [];
    for (let i = 0; i < n; i++) { await dim(844, 390); await b.ask(`document.querySelector('${sel}').scrollIntoView()`); await b.wait(500 + 37 * i); const side = await see(sel); await dim(390, 844); await b.ask(`document.querySelector('${sel}').scrollIntoView()`); await b.wait(1900); const up = await see(sel); bad.push(side + ' -> ' + up); if (/^0\//.test(up)) await b.shot(`T_${sel.slice(1)}_${i}`); }
    console.log('  ' + bad.join('\n  '));
  }
  console.log('ERR', JSON.stringify(b.errs));
};
