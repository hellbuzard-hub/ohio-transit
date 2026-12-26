// Long pictures of each section, cut into pieces small enough to read. node probe.js s_long.js <width> <light|dark> <section ids...>
module.exports = async (b, [w, look, ...ids]) => {
  w = +w; await b.open('http://localhost:8765/index.html?n=-1', { w, h: w < 500 ? 780 : 900, dark: look === 'dark', scale: 1 });
  await b.ask(`document.documentElement.style.scrollBehavior='auto';document.querySelectorAll('details').forEach(d=>d.open=false)`);
  for (const id of ids) {
    const r = JSON.parse(await b.ask(`(()=>{const e=document.getElementById('${id}').getBoundingClientRect();return JSON.stringify([e.top+scrollY,e.height])})()`)); const step = w < 500 ? 1560 : 1700;
    for (let i = 0, y = r[0]; y < r[0] + r[1]; i++, y += step) { await b.ask(`scrollTo(0,${y})`); await b.wait(120); await b.shot(`L${w}${look === 'dark' ? 'd' : ''}_${id}_${i}`, { x: 0, y, width: w, height: Math.min(step, r[0] + r[1] - y) }); }
    console.log(id, r.map(Math.round).join(' + '));
  }
  console.log('ERR', JSON.stringify(b.errs));
};
