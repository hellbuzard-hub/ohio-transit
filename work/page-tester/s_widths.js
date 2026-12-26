// Audit at the widths given: node probe.js s_widths.js 320 360 390 768 1280 [dark]
const fs = require('fs'), path = require('path');
module.exports = async (b, args) => {
  const dark = args.includes('dark'), code = fs.readFileSync(path.join(__dirname, 'audit.page.js'), 'utf8');
  for (const w of args.filter(a => /^\d+$/.test(a)).map(Number)) {
    await b.open('http://localhost:8765/index.html?n=-1', { w, h: w < 500 ? 780 : 900, dark });
    await b.ask(`document.querySelectorAll('details').forEach(d=>d.open=true)`); await b.wait(400);
    const r = await b.ask(code); console.log(`===== ${w} ${dark ? 'dark' : 'light'}\n` + r + '\nERR ' + JSON.stringify(b.errs) + ' LOG ' + JSON.stringify(b.logs));
  }
};
