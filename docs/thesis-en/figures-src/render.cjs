// Screenshot every <section class="fig"> of figures.html to ../figures/<id>.png at 2x (headless Chrome over CDP, no npm deps).
// node docs/thesis-en/figures-src/render.cjs [id ...]
const { spawn } = require('node:child_process');
const fs = require('node:fs'); const os = require('node:os'); const path = require('node:path');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const page = require('node:url').pathToFileURL(path.join(__dirname, 'figures.html')).href;
const out = path.join(__dirname, '..', 'figures');
(async () => {
  const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => fs.existsSync(p));
  const port = 9300 + Math.floor(Math.random() * 500);
  const proc = spawn(chrome, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${fs.mkdtempSync(path.join(os.tmpdir(), 'fig-'))}`, '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
  let target;
  for (let i = 0; i < 60 && !target; i++) { try { target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json(); } catch { await sleep(200); } }
  const ws = new WebSocket(target.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
  let id = 0; const pending = new Map(); const errors = [];
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description); };
  const send = (method, params = {}) => new Promise((r) => { const n = ++id; pending.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  await send('Runtime.enable'); await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1240, height: 1000, deviceScaleFactor: 2, mobile: false });
  await send('Page.navigate', { url: page }); await sleep(1500);
  const ids = (await send('Runtime.evaluate', { expression: '[...document.querySelectorAll("section.fig")].map((s) => s.id)', returnByValue: true })).result.result.value;
  const wanted = process.argv.slice(2);
  for (const fig of ids.filter((f) => !wanted.length || wanted.includes(f))) {
    const r = (await send('Runtime.evaluate', { expression: `(() => { const b = document.getElementById('${fig}').getBoundingClientRect(); return {x: b.x + scrollX, y: b.y + scrollY, width: b.width, height: b.height}; })()`, returnByValue: true })).result.result.value;
    const { result } = await send('Page.captureScreenshot', { format: 'png', clip: { ...r, scale: 1 }, captureBeyondViewport: true });
    fs.writeFileSync(path.join(out, `${fig}.png`), Buffer.from(result.data, 'base64'));
    console.log(fig, Math.round(r.width), 'x', Math.round(r.height));
  }
  if (errors.length) console.log('errors', errors);
  ws.close(); proc.kill();
})();
