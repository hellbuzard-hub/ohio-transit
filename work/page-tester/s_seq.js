// "Look inside" after other buttons: which order loses the names? node probe.js s_seq.js "sizes:2.5,inside:3" ...
module.exports = async (b, args) => {
  for (const a of args) {
    await b.open('http://localhost:8765/index.html?n=-1', { w: 390, h: 844, scale: 1 }); await b.wait(500); const out = [];
    const see = () => b.ask(`(()=>{const t=[...document.querySelectorAll('#stage button.tag')];return t.filter(q=>q.style.visibility!=='hidden').length+'/'+t.length})()`);
    for (const st of a.split(',')) { const [k, s] = st.split(':'); if (k === 'shot') { await b.shot('Q_' + s, { x: 0, y: 0, width: 390, height: 830 }); out.push('shot'); continue; } await b.tapOn(`[data-act="${k}"]`); await b.ask('scrollTo(0,0)'); const line = []; for (let i = 0; i < +s / .5; i++) { await b.wait(500); line.push(await see()); } out.push(k + ' ' + line.slice(-6).join(' ')); }
    console.log(a, '=>', out.join(' | '), b.errs.length ? 'ERR ' + b.errs.join(';') : '');
  }
};
