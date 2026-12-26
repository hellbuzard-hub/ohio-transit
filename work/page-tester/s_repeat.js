// Repeats "sizes, then inside" while asking the page often, with and without pictures in between, to see when the names go missing.
module.exports = async (b, args) => {
  const see = () => b.ask(`(()=>{const t=[...document.querySelectorAll('#stage button.tag')],s=document.getElementById('stage');return t.filter(q=>q.style.visibility!=='hidden').length+'/'+t.length+' '+s.clientWidth+'x'+s.clientHeight+' win '+innerWidth+'x'+innerHeight+' y'+Math.round(scrollY)})()`);
  for (const mode of args) {
    await b.open('http://localhost:8765/index.html?n=-1', { w: 390, h: 844, scale: 1 }); await b.wait(500);
    const act = async k => { await b.ask('scrollTo(0,0)'); await b.tapOn(`[data-act="${k}"]`); await b.ask('scrollTo(0,0)'); };
    if (mode.includes('S')) { await act('sizes'); await b.wait(2000); if (mode.includes('p')) await b.shot('R_sizes', { x: 0, y: 0, width: 390, height: 830 }); await b.wait(400); }
    await act('inside'); const line = []; for (let i = 0; i < 6; i++) { await b.wait(400); line.push(await see()); } if (mode.includes('P')) { await b.shot('R_in_' + mode, { x: 0, y: 0, width: 390, height: 830 }); await b.wait(200); line.push('after picture: ' + await see()); await b.wait(1200); line.push('later: ' + await see()); }
    console.log(mode, '\n   ' + line.join('\n   '));
  }
};
