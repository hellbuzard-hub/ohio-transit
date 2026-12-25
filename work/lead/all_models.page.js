// Opens every 3D model on the page, taps one name on each, goes back, and reports what failed. node work/lead/shots.js <out> "all|http://localhost:8765/index.html?n=0|390|844|@work/lead/all_models.page.js"
(async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), out = [], $ = q => document.querySelector(q);
  document.getElementById('plan').scrollIntoView();
  for (const b of document.querySelectorAll('#wpick [data-plan]')) {
    const t0 = performance.now(), key = b.dataset.plan; b.click();
    for (let i = 0; i < 100 && !(b.getAttribute('aria-pressed') === 'true' && document.querySelectorAll('#world .tag').length); i++) await wait(50);
    await wait(250); const ms = Math.round(performance.now() - t0 - 250), title = $('#wtitle').textContent, tags = [...document.querySelectorAll('#world .tag')].filter(t => !t.hidden && t.offsetWidth);
    const off = tags.filter(t => { const r = t.getBoundingClientRect(), w = $('#world').getBoundingClientRect(); return r.left < w.left - 1 || r.right > w.right + 1 || r.top < w.top - 1 || r.bottom > w.bottom + 1; }).length;
    let near = 'no name to tap'; if (tags.length) { const pick = tags[Math.floor(tags.length / 2)], name = pick.textContent; pick.click(); await wait(300); near = $('#wtitle').textContent.trim() === name.trim() ? 'tap ok' : `tapped "${name}", title says "${$('#wtitle').textContent}"`; const back = !$('#wback').hidden; $('#wback').click(); await wait(150); if (!back) near += ', no way back'; if ($('#wtitle').textContent !== title) near += ', back failed'; }
    out.push(`${key}: ${ms} ms, "${title}", ${tags.length} names, ${off} off the edge, ${near}`);
  }
  return out.join('\n');
})()
