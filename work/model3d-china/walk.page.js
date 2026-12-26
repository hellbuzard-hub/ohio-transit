// Opens my three models on the whole page, taps EVERY name on each, goes back, and lists anything the console complained about
(async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), out = [], $ = q => document.querySelector(q); for (let i = 0; i < 400 && !(document.readyState === 'complete' && $('#wpick button')); i++) await wait(50); if (!$('#wpick button')) return 'the page never loaded: ' + document.readyState + ' ' + (window.ERR || []).join(' | '); $('#plan').scrollIntoView();
  for (const key of ['beside', 'factorypark', 'factoryinside']) {
    const b = $(`#wpick [data-plan="${key}"]`); if (!b) { out.push(key + ': no button'); continue; } const t0 = performance.now(); b.click();
    for (let i = 0; i < 200 && !(b.getAttribute('aria-pressed') === 'true' && $('#wsay').textContent !== 'Building the model…' && document.querySelectorAll('#world .tag').length); i++) await wait(50);
    await wait(300); const ms = Math.round(performance.now() - t0 - 300), title = $('#wtitle').textContent, tags = () => [...document.querySelectorAll('#world .tag')].filter(t => !t.hidden && t.offsetWidth), names = tags().map(t => t.textContent), bad = [];
    const w = $('#world').getBoundingClientRect(), off = tags().filter(t => { const r = t.getBoundingClientRect(); return r.left < w.left - 1 || r.right > w.right + 1 || r.top < w.top - 1 || r.bottom > w.bottom + 1; }).map(t => t.textContent);
    for (const n of names) { const t = tags().find(q => q.textContent === n); if (!t) { bad.push(n + ' gone'); continue; } t.click(); await wait(120); if ($('#wtitle').textContent.trim() !== n.trim()) bad.push(n + ' shows ' + $('#wtitle').textContent); else if ($('#wsay').textContent.length < 20) bad.push(n + ' says nothing'); if (!$('#wopen').hidden) out.push(`   "${n}" offers: ${$('#wopen').textContent}`); $('#wback').click(); await wait(120); if ($('#wtitle').textContent !== title) bad.push(n + ': no way back'); }
    out.push(`${key}: ${ms} ms, button "${b.textContent}", "${title}", ${names.length} names, off the edge: ${off.join(', ') || 'none'}, wrong: ${bad.join('; ') || 'none'}\n   says: ${$('#wsay').textContent}`);
  }
  return out.join('\n') + '\nconsole: ' + (window.ERR.join(' | ') || 'clean');
})()
