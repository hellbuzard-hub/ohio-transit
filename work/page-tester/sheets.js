// Puts pictures side by side on one sheet, with the hidden browser. node probe.js sheets.js <columns> <name,name,...:out> ...
const fs = require('fs');
module.exports = async (b, [cols, ...sheets]) => {
  for (const s of sheets) {
    const [ins, out] = s.split(':'), src = ins.split(',').map(n => 'data:image/png;base64,' + fs.readFileSync(`${b.OUT}/${n}.png`).toString('base64'));
    await b.send('Page.navigate', { url: 'about:blank' }); await b.wait(150);
    await b.ask(`document.body.style.cssText='margin:0;background:#777;display:flex;gap:10px;align-items:flex-start;width:max-content'`);
    for (const q of src) await b.ask(`new Promise(r=>{const i=new Image();i.onload=()=>{document.body.append(i);r(1)};i.src=${JSON.stringify(q)}})`);
    const z = JSON.parse(await b.ask(`JSON.stringify([document.body.scrollWidth,Math.max(...[...document.images].map(i=>i.height))])`));
    await b.size(z[0], z[1], 1); await b.wait(150); await b.shot(out); console.log(out, z.join('x'));
  }
};
