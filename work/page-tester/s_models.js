// Opens 3D models one after another in ONE page visit, notes errors, labels and time. node probe.js s_models.js <width> <from> <to> [quick]
module.exports = async (b, [w, from, to, quick]) => {
  w = +w; await b.open('http://localhost:8765/index.html?n=-1', { w, h: w < 500 ? 780 : 900, scale: 1 });
  await b.ask(`document.documentElement.style.scrollBehavior='auto';document.getElementById('plan').scrollIntoView()`);
  for (let i = 0; i < 80 && !(await b.ask(`!!window.WORLD`)); i++) await b.wait(100); await b.wait(500);
  const keys = JSON.parse(await b.ask(`JSON.stringify([...document.querySelectorAll('#wpick button')].map(q=>[q.dataset.plan,q.textContent]))`)); console.log('buttons', keys.length); const seen = [];
  for (const [k, name] of keys.slice(+from, +to)) {
    const e0 = b.errs.length, l0 = b.logs.length, t0 = Date.now(); await b.ask(`document.querySelector('#wpick button[data-plan="${k}"]').click()`);
    let ms = 0; for (let i = 0; i < 140; i++) { await b.wait(100); if (await b.ask(`document.getElementById('wsay').textContent!=='Building the model…'&&WORLD.n>${quick ? 1 : 7}`)) { ms = Date.now() - t0; break; } }
    await b.wait(500); const q = JSON.parse(await b.ask(`(()=>{const h=document.getElementById('world').getBoundingClientRect(),W=h.width,H=h.height,tags=[...document.querySelectorAll('#world .tag')],r=tags.map(e=>({t:e.textContent,b:e.tagName==='BUTTON',v:e.style.visibility!=='hidden',r:e.getBoundingClientRect()})),v=r.filter(q=>q.v);
      const hit=[];for(let i=0;i<v.length;i++)for(let j=i+1;j<v.length;j++){const a=v[i].r,c=v[j].r;if(Math.min(a.right,c.right)-Math.max(a.left,c.left)>1&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>1)hit.push(v[i].t+' / '+v[j].t)}
      const tool=document.getElementById('wtools').getBoundingClientRect(),onTool=v.filter(q=>q.r.right>tool.left&&q.r.left<tool.right&&q.r.bottom>tool.top&&q.r.top<tool.bottom).map(q=>q.t);
      return JSON.stringify({title:document.getElementById('wtitle').textContent,say:document.getElementById('wsay').textContent,labels:tags.length,taps:r.filter(q=>q.b).length,hidden:r.filter(q=>!q.v).map(q=>q.t),out:v.filter(q=>q.r.left<h.left-1||q.r.right>h.right+1||q.r.top<h.top-1||q.r.bottom>h.bottom+1).map(q=>q.t),hit,onTool,names:v.map(q=>q.t),mem:performance.memory?Math.round(performance.memory.usedJSHeapSize/1e6):0,geo:WORLD.gl.info.memory.geometries,tex:WORLD.gl.info.memory.textures,tri:WORLD.gl.info.render.triangles,n:WORLD.n,wide:document.documentElement.scrollWidth-innerWidth})})()`));
    seen.push(k); console.log(`${k} [${name}] "${q.title}" ${ms} ms labels ${q.labels} (tap ${q.taps}) hidden ${JSON.stringify(q.hidden)} out ${JSON.stringify(q.out)} hit ${JSON.stringify(q.hit)} onTool ${JSON.stringify(q.onTool)} heap ${q.mem} MB geo ${q.geo} tex ${q.tex} tri ${q.tri} n ${q.n} wide ${q.wide}\n     say: ${q.say}\n     names: ${q.names.join(' | ')}` + (b.errs.length > e0 ? '\n     ERROR ' + b.errs.slice(e0).join(' ; ') : '') + (b.logs.length > l0 ? '\n     LOG ' + b.logs.slice(l0).join(' ; ') : ''));
    const r = JSON.parse(await b.ask(`(()=>{const a=document.getElementById('world').getBoundingClientRect(),c=document.getElementById('wdo').getBoundingClientRect();return JSON.stringify([a.top+scrollY,Math.min(c.top-a.top,780)])})()`)); await b.shot(`M${w}_${k}`, { x: 0, y: r[0], width: w, height: r[1] });
  }
};
