#!/usr/bin/env node
// Runs page_measure.js on a page at phone, desktop and short laptop size in a light and a dark theme. Cuts out a picture of
// each finding. It needs Node 22 or newer and a Chrome, Edge or Chromium that is already installed. Nothing else to install.
//
//   node page_measure.mjs http://localhost:3000/pricing
//   node page_measure.mjs https://example.com --shots shots/ --sizes 390x844,1440x900
//   node page_measure.mjs http://localhost:3000 --dark class=dark       the site turns dark by a class on <html>
//   node page_measure.mjs ./page.html --json
//
// It opens the address you give in a new, signed-out browser profile, reads the page and changes nothing. That profile lies
// in the system's temporary folder and is removed at the end. A page that answers 400 or more is not measured. --shots needs a
// new or empty folder. A page behind a login: paste page_measure.js into the console of your own browser.
// Exit codes: 0 no finding, 1 findings, 2 nothing was measured.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const HERE = new URL('.', import.meta.url);
const BROWSERS = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/Applications/Chromium.app/Contents/MacOS/Chromium', '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe', 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe'];

export class Stop extends Error {}

export function options(argv) {
  const o = { url: '', sizes: [[390, 844], [1440, 900], [1470, 700]], shots: '', dark: '', json: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i], next = () => { if (argv[i + 1] === undefined) throw new Stop(`${a} needs a value`); return argv[++i]; };
    if (a === '--json') o.json = true;
    else if (a === '--shots') o.shots = next();
    else if (a === '--dark') { o.dark = next(); if (!/^[\w-]+=[\w-]+$/.test(o.dark)) throw new Stop('--dark looks like class=dark or data-theme=dark'); }
    else if (a === '--sizes') {
      o.sizes = next().split(',').map((s) => {
        const m = /^(\d{3,4})x(\d{3,4})$/.exec(s.trim());
        if (!m) throw new Stop(`--sizes: "${s}" is not a size such as 390x844`);
        return [Number(m[1]), Number(m[2])];
      });
    } else if (a.startsWith('-')) throw new Stop(`unknown option ${a}`);
    else if (o.url) throw new Stop('one address at a time');
    else o.url = a;
  }
  if (!o.url) throw new Stop('give one address or one .html file');
  if (/^[a-z]+:\/\//i.test(o.url)) { if (!/^(https?|file):/i.test(o.url)) throw new Stop('the address must start with http, https or file'); }
  else if (existsSync(o.url)) o.url = pathToFileURL(resolve(o.url)).href;
  else if (/^(localhost|[\w-]+(\.[\w-]+)+)(:\d+)?(\/|$)/.test(o.url) && !/\.html?$/i.test(o.url)) o.url = (/^(localhost|\d+(\.\d+){3})(?=[:/]|$)/.test(o.url) ? 'http://' : 'https://') + o.url;
  else throw new Stop(`${o.url} is no file and no address`);
  return o;
}

// The same finding on several screens is one line.
export function merge(views) {
  const out = new Map();
  for (const v of views) for (const f of v.findings) {
    const key = f.kind + '|' + f.where + '|' + (/contrast|tiny/.test(f.kind) ? f.detail : '');
    if (!out.has(key)) out.set(key, { ...f, on: [] });
    if (!out.get(key).on.includes(v.label)) out.get(key).on.push(v.label);
  }
  const order = { Critical: 0, Major: 1, Minor: 2 };
  return [...out.values()].sort((a, b) => order[a.level] - order[b.level]);
}

function open(ws) {
  let id = 0;
  const wait = new Map(), on = new Map();
  ws.addEventListener('message', (m) => {
    const d = JSON.parse(m.data);
    if (d.id && wait.has(d.id)) { const [ok, no] = wait.get(d.id); wait.delete(d.id); d.error ? no(new Stop(d.error.message)) : ok(d.result); }
    else if (on.has(d.method)) on.get(d.method)(d.params);
  });
  return {
    // A page can keep the browser busy for good, so no answer is waited for longer than LIMIT.
    send: (method, params = {}, sessionId) => new Promise((ok, no) => {
      const mine = ++id, t = setTimeout(() => { wait.delete(mine); no(new Stop(`the page or the browser gave no answer in ${LIMIT / 1000} seconds (${method})`)); }, LIMIT);
      wait.set(mine, [(r) => { clearTimeout(t); ok(r); }, (e) => { clearTimeout(t); no(e); }]);
      ws.send(JSON.stringify({ id: mine, method, params, sessionId }));
    }),
    on: (method, f) => on.set(method, f),
    once: (method, ms) => new Promise((ok) => { const t = setTimeout(() => ok(null), ms); on.set(method, (p) => { clearTimeout(t); ok(p); }); }),
  };
}

const LIMIT = Number(process.env.PAGE_MEASURE_LIMIT_MS) || 30000;
const clean = (s) => String(s).replace(/[\p{Cc}\p{Cf}]/gu, '');
const pause = (ms) => new Promise((r) => setTimeout(r, ms));

async function start() {
  if (typeof WebSocket === 'undefined') throw new Stop(`Node ${process.versions.node} is too old, 22 or newer is needed. Or paste page_measure.js into your browser's console`);
  const exe = BROWSERS.find((b) => b && existsSync(b));
  if (!exe) throw new Stop("no Chrome, Edge or Chromium found. Set CHROME_PATH, or paste page_measure.js into your browser's console");
  const profile = mkdtempSync(join(tmpdir(), 'page-measure-'));
  const child = spawn(exe, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check',
    '--disable-extensions', '--disable-sync', '--hide-scrollbars', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const gone = new Promise((ok) => child.once('close', ok));
  const end = async () => {
    child.kill('SIGKILL');
    await Promise.race([gone, pause(3000)]);
    try { rmSync(profile, { recursive: true, force: true, maxRetries: 20, retryDelay: 100 }); } catch { console.error(`note: the browser profile could not be removed: ${profile}`); }
  };
  try {
    const address = await new Promise((ok, no) => {
      let text = '';
      const t = setTimeout(() => no(new Stop('the browser did not start in 20 seconds')), 20000);
      child.stderr.on('data', (d) => { text += d; const m = /ws:\/\/\S+/.exec(text); if (m) { clearTimeout(t); ok(m[0]); } });
      child.on('exit', () => { clearTimeout(t); no(new Stop('the browser closed at once')); });
    });
    const ws = new WebSocket(address);
    await new Promise((ok, no) => { ws.addEventListener('open', ok); ws.addEventListener('error', () => no(new Stop('no connection to the browser'))); });
    return { cdp: open(ws), gone, end };
  } catch (e) { await end(); throw e; }
}

async function measure(o) {
  const code = readFileSync(new URL('page_measure.js', HERE), 'utf8');
  if (o.shots && existsSync(o.shots) && readdirSync(o.shots).length) throw new Stop(`${o.shots} is not empty. Give --shots a new folder, so that no picture is written over`);
  const { cdp, gone, end } = await start();
  const views = [];
  try {
    const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
    const send = (m, p) => cdp.send(m, p, sessionId);
    const run = async (expression) => {
      const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
      if (r.exceptionDetails) throw new Stop(`the page stopped the measurement: ${r.exceptionDetails.exception?.description?.split('\n')[0] || r.exceptionDetails.text}`);
      return r.result.value;
    };
    await send('Page.enable');
    await send('Network.enable');
    let answer = null;   // the last answer for the page itself, not for its pictures or frames
    cdp.on('Network.responseReceived', (p) => { if (p.type === 'Document' && p.frameId === targetId) answer = p.response; });
    for (const [width, height] of o.sizes) {
      for (const theme of ['light', 'dark']) {
        const phone = width < 600;
        await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: phone ? 3 : 1, mobile: phone });
        await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: theme }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
        answer = null;
        const loaded = cdp.once('Page.loadEventFired', 20000);
        const nav = await send('Page.navigate', { url: o.url });
        if (nav.errorText) throw new Stop(`${o.url}: ${nav.errorText}`);
        if (!await loaded) console.error(`note: ${width}x${height} ${theme}: still loading after 20 seconds, measured as it was`);
        if (o.dark && theme === 'dark') {
          const [k, v] = o.dark.split('=');
          await run(k === 'class' ? `document.documentElement.classList.add(${JSON.stringify(v)})` : `document.documentElement.setAttribute(${JSON.stringify(k)}, ${JSON.stringify(v)})`);
        }
        // Down once, so that pictures and blocks that wait for scrolling are there.
        await run(`(async () => { const h = document.documentElement.scrollHeight; for (let y = 0; y < Math.min(h, 30000); y += innerHeight) { scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 60)); } scrollTo({ top: 0, behavior: 'instant' }); await document.fonts.ready; })()`);
        await pause(300);
        const got = await run(`window.__pageMeasureQuiet = true;\n${code}`);
        if (answer?.status >= 400) throw new Stop(`${o.url} answered ${answer.status}: that is an error page, so nothing was measured`);
        got.label = `${width} ${theme}`;
        got.address = await run('location.origin === "null" ? location.href.split(/[?#]/)[0] : location.origin + location.pathname');
        if (o.shots) {
          mkdirSync(o.shots, { recursive: true });
          const known = new Set(views.flatMap((v) => v.findings.filter((f) => f.shot).map((f) => f.kind + f.where)));
          for (const [i, f] of got.findings.slice(0, 20).entries()) {
            if (known.has(f.kind + f.where)) continue;
            const x = Math.max(0, f.box.x - 24), y = Math.max(0, f.box.y - 24);
            const clip = { x, y, width: Math.max(40, Math.min(f.box.w + 48, width - Math.min(x, width - 40))), height: Math.min(f.box.h + 48, 900), scale: 1 };
            const { data } = await send('Page.captureScreenshot', { format: 'png', clip, captureBeyondViewport: true });
            f.shot = join(o.shots, `${width}-${theme}-${String(i + 1).padStart(2, '0')}-${f.kind.replace(/\W+/g, '-')}.png`);
            writeFileSync(f.shot, Buffer.from(data, 'base64'), { flag: 'wx' });
          }
        }
        views.push(got);
      }
    }
    cdp.send('Browser.close').catch(() => {});
    await Promise.race([gone, pause(2000)]);
  } finally { await end(); }
  return views;
}

export function report(o, views) {
  const rows = merge(views), lines = [];
  for (const f of rows) {
    lines.push(`${f.level.toUpperCase().padEnd(8)}  ${f.kind}: ${f.where}${f.text ? ` "${f.text}"` : ''}${f.times > 1 ? `, ${f.times} times` : ''}`);
    lines.push(`          ${f.detail}`);
    lines.push(`          on ${f.on.length === views.length ? 'every screen' : f.on.join(', ')}${f.shot ? ` (${f.shot})` : ''}`);
  }
  const most = views.reduce((a, b) => (b.looked.texts > a.looked.texts ? b : a));
  const asked = o.url && new URL(o.url), at = [...new Set(views.map((v) => v.address).filter(Boolean))].filter((a) => a.replace(/\/$/, '') !== (asked.origin === 'null' ? asked.href.split(/[?#]/)[0] : asked.origin + asked.pathname).replace(/\/$/, ''));
  if (at.length) lines.push(`LOOK: you asked for ${o.url}, the page measured is ${at.join(' and ')}. Is that a sign-in page?`);
  lines.push(`Measured ${views.length} screens: ${views.map((v) => v.label).join(', ')}`);
  lines.push(`Up to ${most.looked.texts} texts, ${most.looked.targets} targets, ${most.looked.images} images. Font sizes: ${most.sizes.join(', ')} px. Families: ${most.families.join(', ')}`);
  const unread = Math.max(...views.map((v) => v.unread)), small = Math.max(...views.filter((v) => parseInt(v.label, 10) < 600).map((v) => v.under44), 0);
  if (unread) lines.push(`NOT MEASURED: ${unread} text(s) on a picture. Look at them yourself`);
  if (small) lines.push(`${small} target(s) under 44 px on the phone: allowed by the minimum rule, harder to hit`);
  const n = (l) => rows.filter((r) => r.level === l).length;
  lines.push(`${rows.length} finding(s): ${n('Critical')} critical, ${n('Major')} major, ${n('Minor')} minor`);
  return { rows, text: lines.map(clean).join('\n') };
}

async function main() {
  try {
    const o = options(process.argv.slice(2));
    const views = await measure(o);
    if (!views.some((v) => v.looked.texts)) throw new Stop('the page showed no text, so nothing was measured. Does it need a login or more time?');
    const { rows, text } = report(o, views);
    console.log(o.json ? JSON.stringify({ url: o.url, views, findings: rows }, null, 2) : text);
    process.exitCode = rows.length ? 1 : 0;
  } catch (e) {
    console.error(`page_measure: ${e instanceof Stop ? clean(e.message) : e.stack}`);
    process.exitCode = 2;
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await main();
