// A look at whole sections, wide and dark: node probe.js s_glance.js 1280 light day mega ... Each picture is the section's first <max> px.
module.exports = async (b, args) => {
  const [w, look, max, ...ids] = args; await b.open('http://localhost:8765/index.html?n=-1', { w: +w, h: w < 500 ? 844 : 900, scale: 1, dark: look === 'dark' }); await b.ask(`document.documentElement.style.scrollBehavior='auto'`); await b.wait(300);
  for (const id of ids) { await b.ask(`document.getElementById('${id}').scrollIntoView()`); await b.wait(700); const r = JSON.parse(await b.ask(`(()=>{const r=document.getElementById('${id}').getBoundingClientRect();return JSON.stringify([r.top+scrollY,r.height])})()`)); await b.shot(`G${w}${look === 'dark' ? 'd' : ''}_${id}`, { x: 0, y: Math.max(0, r[0] - 60), width: +w, height: Math.min(+max, r[1] + 80) }); console.log(id, Math.round(r[1])); }
  // space above each heading: distance from the block above to the first heading
  console.log('space above headings:', await b.ask(`JSON.stringify([...document.querySelectorAll('main section')].map(s=>{const h=s.querySelector('h2');return h?s.id+' '+Math.round(h.getBoundingClientRect().top-s.getBoundingClientRect().top)+' (top padding '+getComputedStyle(s).paddingTop+')':s.id}))`));
  console.log('ERR', JSON.stringify(b.errs));
};
