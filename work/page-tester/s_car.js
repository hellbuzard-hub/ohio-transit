// The car on top: taps each of its five buttons like a finger, writes down what it says, and takes pictures. node probe.js s_car.js [lock|slide|rest] [reduce]
module.exports = async (b, args) => {
  await b.open('http://localhost:8765/index.html?n=-1', { w: 390, h: 844, scale: 1, reduce: args.includes('reduce') }); const say = () => b.ask(`document.getElementById('say').textContent`), pressed = () => b.ask(`[...document.querySelectorAll('[data-act]')].map(q=>q.textContent+':'+q.getAttribute('aria-pressed')).join(', ')`);
  console.log('at start:', await say(), '|', await pressed());
  const run = async (sel, name, secs, at) => {
    await b.ask('scrollTo(0,0)'); await b.tapOn(`[data-act="${sel}"]`); await b.ask('scrollTo(0,0)'); const t0 = Date.now(); let last = '', shots = [...at]; const seen = [];
    while (Date.now() - t0 < secs * 1000) { const s = await say(), t = (Date.now() - t0) / 1000; const k = s.replace(/[\d.:]+/g, '#'); if (k !== last) { seen.push(t.toFixed(1) + ' s: ' + s); last = k; } if (shots.length && t >= shots[0]) await b.shot(`${name}_${shots.shift()}`, { x: 0, y: 0, width: 390, height: 830 }); await b.wait(120); }
    console.log(sel, '\n  ' + seen.join('\n  '), '\n  pressed', await pressed());
  };
  if (args.includes('lock')) await run('lock', 'C_lock', 27, [1, 5, 8, 12, 16, 25]);
  if (args.includes('slide')) await run('slide', 'C_slide', 34, [1, 6, 12, 18, 24, 32]);
  if (args.includes('rest')) { await run('sizes', 'C_sizes', 2.5, [2]); await run('inside', 'C_inside', 3, [2.5]); const tags = JSON.parse(await b.ask(`JSON.stringify([...document.querySelectorAll('#stage button.tag')].map(q=>{const r=q.getBoundingClientRect();return [q.textContent,q.style.visibility,Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)]}))`)); for (const t of tags) { await b.tap(t[2] + t[4] / 2, t[3] + t[5] / 2); await b.wait(150); console.log(t.join(' '), '->', await say()); } await run('look', 'C_look', 1.5, [1]); }
  console.log('ERR', JSON.stringify(b.errs));
};
