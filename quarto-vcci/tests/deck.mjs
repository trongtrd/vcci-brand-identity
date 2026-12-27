/* node deck.mjs <msedge.exe> <deck.html> <out.pdf> : used by run_tests.py. Opens the deck in headless Edge, prints the PDF once
   the deck says its pages are laid out, and runs slide_probe.js on a projector, an upright phone and an upright tablet. JSON on stdout.
   (msedge --print-to-pdf cannot be used: it does not wait for Reveal.js and often prints a single blank page.) */
import { spawn } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [edge, deck, pdf] = process.argv.slice(2), url = pathToFileURL(deck).href;
const probe = readFileSync(join(dirname(fileURLToPath(import.meta.url)), 'slide_probe.js'), 'utf8');
const profile = mkdtempSync(join(tmpdir(), 'vcci-deck-')), wait = ms => new Promise(r => setTimeout(r, ms));
const browser = spawn(edge, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run',
  '--no-default-browser-check', '--disable-gpu', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });
const limit = setTimeout(() => { console.error('deck.mjs: no answer from Edge after 90 s'); browser.kill(); process.exit(1); }, 90000);

async function until(what, test) {
  for (let i = 0; i < 600; i++) { try { const v = await test(); if (v) return v; } catch { } await wait(50); }
  throw new Error(`${what}: not reached after 30 s`);
}
async function open() {
  const port = await until('Edge', () => readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]);
  const page = await until('page', async () => (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'));
  const socket = new WebSocket(page.webSocketDebuggerUrl), open_ = new Map(); let id = 0;
  await new Promise((ok, no) => { socket.onopen = ok; socket.onerror = no; });
  socket.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { const [ok, no] = open_.get(m.id); open_.delete(m.id); m.error ? no(new Error(m.error.message)) : ok(m.result); } };
  return (method, params = {}) => new Promise((ok, no) => { open_.set(++id, [ok, no]); socket.send(JSON.stringify({ id, method, params })); });
}
const out = {};
try {
  const send = await open();
  const run = async (expression, awaitPromise = false) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  await send('Page.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: "document.addEventListener('pdf-ready', () => { window.vcciPrinted = true; });" });
  await send('Page.navigate', { url: url + '?print-pdf' });
  await until('PDF layout', () => run('window.vcciPrinted === true'));
  await run('document.fonts.ready.then(() => true)', true);
  writeFileSync(pdf, Buffer.from((await send('Page.printToPDF', { printBackground: true, preferCSSPageSize: true })).data, 'base64'));
  for (const [name, width, height] of [['projector', 1600, 900], ['phone', 390, 844], ['tablet', 768, 1024]]) {
    await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url: `${url}?${name}` });
    await until(name, () => run(`location.search === '?${name}' && document.readyState === 'complete'`));
    out[name] = await run(probe, true);
  }
  send('Browser.close').catch(() => { });
} catch (e) { out.error = String(e.message || e); browser.kill(); }
clearTimeout(limit);
await Promise.race([new Promise(r => browser.on('exit', r)), wait(5000)]);
try { rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } catch { }
process.stdout.write(JSON.stringify(out), () => process.exit(0));
