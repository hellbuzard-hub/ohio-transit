// The page with the browser's 3D switched off.
module.exports = async (b) => {
  await b.open('http://localhost:8765/index.html?n=-1', { w: 390, h: 844, scale: 1 }); await b.wait(600); const T = id => b.ask(`document.getElementById('${id}').textContent`);
  console.log('3D there?', await b.ask(`!!document.createElement('canvas').getContext('webgl')`)); console.log('car says:', await T('say')); await b.shot('N_top'); await b.tapOn('[data-act="lock"]'); await b.wait(500); console.log('after tapping "Lock two cars":', await T('say'), '| pressed', await b.ask(`document.querySelector('[data-act="lock"]').getAttribute('aria-pressed')`));
  await b.ask(`document.documentElement.style.scrollBehavior='auto';document.getElementById('plan').scrollIntoView()`); await b.wait(900); console.log('models:', await T('wtitle'), '/', await T('wsay')); await b.shot('N_plan'); await b.ask(`document.querySelector('#wpick button[data-plan="steel"]').click()`); await b.wait(700); console.log('after tapping a model:', await T('wtitle'), '/', await T('wsay'));
  console.log('words on the page:', await b.ask(`document.body.innerText.split(/\\s+/).length`), 'map clock', await T('clock'), 'chart', await T('beatsay'), 'empty', await b.ask(`[...document.querySelectorAll('[data-f],[data-c],[data-s]')].filter(e=>!e.textContent.trim()).length`));
  console.log('ERR', JSON.stringify(b.errs.map(q => q.slice(0, 160))));
};
module.exports.flags = ['--disable-3d-apis', '--disable-gpu'];
