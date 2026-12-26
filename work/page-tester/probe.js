// A hidden browser for testing the page, built on the idea of work/lead/shots.js. One browser, one tab at a time.
// node probe.js <scenario.js> [args...]      the scenario exports async (b, args) => {...}
// b.open(url, {w, h, dark, reduce, block}), b.ask(js), b.shot(name), b.tap(x, y), b.key(name), b.wait(ms), b.errs, b.logs, b.net
'use strict';
const { spawn } = require('child_process'), fs = require('fs'), os = require('os'), path = require('path');
const OUT = process.env.TESTER_OUT || require('path').join(require('os').tmpdir(), 'tester');   // the lead took this computer's own path out
const [scen, ...args] = process.argv.slice(2), S = require(path.resolve(scen)), wait = ms => new Promise(r => setTimeout(r, ms));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'ptest-')); fs.mkdirSync(OUT, { recursive: true });
const flags = ['--headless=new', '--no-first-run', '--hide-scrollbars', '--mute-audio', '--remote-debugging-port=0', '--user-data-dir=' + prof, ...(S.flags || ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader']), 'about:blank'];
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', flags, { stdio: 'ignore' });
(async () => {
  const f = path.join(prof, 'DevToolsActivePort'); for (let i = 0; i < 100 && !fs.existsSync(f); i++) await wait(100); await wait(200);
  const port = fs.readFileSync(f, 'utf8').split('\n')[0], tab = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json(), ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const back = {}, b = { errs: [], logs: [], net: new Map(), wait, OUT, fs };
  ws.onmessage = e => {
    const m = JSON.parse(e.data), p = m.params; if (m.id) { back[m.id](m); delete back[m.id]; return; }
    if (m.method === 'Runtime.exceptionThrown') b.errs.push((p.exceptionDetails.exception?.description || p.exceptionDetails.text).slice(0, 400));
    if (m.method === 'Runtime.consoleAPICalled') b.logs.push(p.type + ': ' + p.args.map(a => a.value ?? a.description ?? '').join(' ').slice(0, 300));
    if (m.method === 'Log.entryAdded') b.logs.push('log ' + p.entry.level + ': ' + p.entry.text.slice(0, 300) + ' ' + (p.entry.url || ''));
    if (m.method === 'Network.responseReceived') b.net.set(p.requestId, { url: p.response.url, status: p.response.status, type: p.type, mime: p.response.mimeType, enc: p.response.headers['content-encoding'] || p.response.headers['Content-Encoding'] || '', bytes: 0, plain: 0, t: p.timestamp });
    if (m.method === 'Network.dataReceived') { const n = b.net.get(p.requestId); if (n) n.plain += p.dataLength; }
    if (m.method === 'Network.loadingFinished') { const n = b.net.get(p.requestId); if (n) { n.bytes = p.encodedDataLength; n.end = p.timestamp; } }
    if (m.method === 'Network.loadingFailed') b.logs.push('net failed: ' + (b.net.get(p.requestId)?.url || p.requestId) + ' ' + p.errorText);
  };
  b.send = (method, params = {}) => new Promise(r => { back[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
  b.ask = async x => { const r = await b.send('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true, userGesture: true }); if (r.result?.exceptionDetails) return 'ASK ERROR ' + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text).slice(0, 400); return r.result?.result?.value; };
  for (const d of ['Page', 'Runtime', 'Log', 'Network']) await b.send(d + '.enable');
  b.size = async (w, h, scale) => { b.w = w; b.h = h; await b.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: scale || (w < 500 ? 2 : 1), mobile: w < 500 }); await b.send('Emulation.setTouchEmulationEnabled', { enabled: w < 500 }); };
  b.open = async (url, o = {}) => {
    b.errs.length = b.logs.length = 0; b.net.clear(); await b.size(o.w || 390, o.h || 844, o.scale);
    await b.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: o.dark ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: o.reduce ? 'reduce' : 'no-preference' }] });
    await b.send('Network.setBlockedURLs', { urls: o.block || [] }); await b.send('Network.setCacheDisabled', { cacheDisabled: !!o.nocache });
    if (o.before) await b.send('Page.addScriptToEvaluateOnNewDocument', { source: o.before });
    await b.send('Page.navigate', { url }); for (let i = 0; i < 100; i++) { await wait(100); if (await b.ask('document.readyState') === 'complete' && (await b.ask('location.href')) !== 'about:blank') break; } await b.ask('document.fonts.ready.then(()=>1)'); await wait(o.settle ?? 700);
  };
  b.shot = async (name, clip) => { const s = await b.send('Page.captureScreenshot', { format: 'png', ...(clip ? { clip: { scale: 1, ...clip }, captureBeyondViewport: true } : {}) }); if (!s.result) { console.log('no picture', name, JSON.stringify(s).slice(0, 200)); return; } fs.writeFileSync(path.join(OUT, name + '.png'), Buffer.from(s.result.data, 'base64')); };
  b.tap = async (x, y) => { if (b.w < 500) { await b.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await wait(40); await b.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); } else { for (const type of ['mousePressed', 'mouseReleased']) await b.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }); } await wait(60); };
  b.tapOn = async sel => { const r = await b.ask(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});if(!e)return null;document.documentElement.style.scrollBehavior='auto';const q=e.getBoundingClientRect();if(q.top<0||q.bottom>innerHeight){e.scrollIntoView({block:'center'})}const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()`); if (!r) return false; await wait(60); await b.tap(r[0], r[1]); return true; };
  b.key = async (key, o = {}) => { const code = { Tab: 9, Enter: 13, ' ': 32, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40, Home: 36, End: 35 }[key] || key.toUpperCase().charCodeAt(0), p = { key, code: key === ' ' ? 'Space' : key, windowsVirtualKeyCode: code, modifiers: o.shift ? 8 : 0, ...(key === 'Enter' ? { text: '\r' } : key === ' ' ? { text: ' ' } : {}) }; await b.send('Input.dispatchKeyEvent', { type: 'keyDown', ...p }); await b.send('Input.dispatchKeyEvent', { type: 'keyUp', ...p }); await wait(o.wait ?? 30); };
  const t0 = Date.now(); await S(b, args); console.log(`(${((Date.now() - t0) / 1000).toFixed(1)} s)`);
})().catch(e => { console.error(e.stack || String(e)); process.exitCode = 1; }).finally(async () => { edge.kill(); await wait(600); for (let i = 0; i < 6; i++) try { fs.rmSync(prof, { recursive: true, force: true }); break; } catch { await wait(400); } process.exit(); });
