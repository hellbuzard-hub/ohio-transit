// Pictures of single parts at a given width: node probe.js s_spots.js 320 light "#branchmap" "#when" ...
module.exports = async (b, args) => {
  const [w, look, ...sel] = args; await b.open('http://localhost:8765/index.html?n=-1', { w: +w, h: w < 500 ? 640 : 900, scale: 1, dark: look === 'dark' }); await b.ask(`document.documentElement.style.scrollBehavior='auto'`); await b.wait(300);
  for (const s of sel) { const [q, up = 0, max = 1100] = s.split('@'); await b.ask(`document.querySelector('${q}').scrollIntoView()`); await b.wait(350); const r = JSON.parse(await b.ask(`(()=>{const r=document.querySelector('${q}').getBoundingClientRect();return JSON.stringify([r.left+scrollX,r.top+scrollY,r.width,r.height])})()`)); const n = `V${w}${look === 'dark' ? 'd' : ''}_` + q.replace(/[^a-z0-9]/gi, ''); await b.shot(n, { x: 0, y: Math.max(0, r[1] - +up), width: +w, height: Math.min(+max, r[3] + +up + 16) }); console.log(n, Math.round(r[3])); }
  console.log('ERR', JSON.stringify(b.errs));
};
