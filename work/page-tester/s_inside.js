// "Look inside": how many names show, second by second, at several screen sizes. No picture is taken until the end.
module.exports = async (b, args) => {
  for (const s of args) {
    const [w, h] = s.split('x').map(Number); await b.open('http://localhost:8765/index.html?n=-1', { w, h, scale: 1 }); await b.wait(600);
    const see = () => b.ask(`(()=>{const t=[...document.querySelectorAll('#stage button.tag')];return t.filter(q=>q.style.visibility!=='hidden').length+'/'+t.length})()`);
    await b.tapOn('[data-act="inside"]'); await b.ask('scrollTo(0,0)'); const line = []; for (let i = 0; i < 14; i++) { await b.wait(350); line.push(await see()); }
    const st = await b.ask(`(()=>{const r=document.getElementById('stage').getBoundingClientRect();return Math.round(r.width)+'x'+Math.round(r.height)})()`);
    console.log(s, 'stage', st, 'names seen:', line.join(' ')); await b.shot('I_' + s);
    // does a small turn bring them back?
    await b.ask(`document.getElementById('stage').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft',bubbles:true}))`); await b.wait(900); console.log('   after a small turn:', await see()); await b.shot('I_' + s + '_turned');
  }
  console.log('ERR', JSON.stringify(b.errs));
};
