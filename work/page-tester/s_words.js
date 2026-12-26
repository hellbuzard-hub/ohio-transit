// Every word: the page's text with all folds open, and what each 3D name says when tapped.
module.exports = async (b) => {
  await b.open('http://localhost:8765/index.html?n=-1', { w: 390, h: 780, scale: 1 });
  const keys = JSON.parse(await b.ask(`JSON.stringify(Object.keys(SCENES))`)); let t = '';
  for (const k of keys) { const r = await b.ask(`(()=>{const s=SCENES['${k}'],K=makeKit(THREE,11),d=s.build(K,moreParts(K));const o=JSON.stringify({name:s.name,title:s.title,note:s.note,labels:d.labels.map(l=>[l.text,l.why||'',l.go||'',l.wide?'wide':''])});K.done();return o})()`); let q; try { q = JSON.parse(r); } catch { t += `## ${k}: ${r}\n`; continue; } t += `## ${k} [${q.name}] ${q.title}\n${q.note}\n` + q.labels.map(l => `  - ${l[0]}${l[3] ? ' (wide only)' : ''}${l[2] ? ' -> ' + l[2] : ''}: ${l[1]}`).join('\n') + '\n'; }
  b.fs.writeFileSync(b.OUT + '/words_3d.txt', t); console.log('3D words', t.length, 'models', keys.length);
  await b.ask(`document.querySelectorAll('details').forEach(d=>d.open=true)`); const p = await b.ask(`document.body.innerText.replace(/\\n\\s*\\n+/g,'\\n')`); b.fs.writeFileSync(b.OUT + '/words_page.txt', p); console.log('page words', p.length); console.log('ERR', JSON.stringify(b.errs));
};
