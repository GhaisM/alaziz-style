#!/usr/bin/env node
/* Looks at a page with the browser that is already installed (Chrome, Edge, Brave or Chromium). Needs Node 22 or newer, nothing else.
   sheet <url> --look a.css --look b.css … --out sheet.png   proposals side by side in ONE picture; the site itself is not touched
     --size 1440x900 --size 390x844   one or more sizes      --clip ".hero" only that part      --full the whole page
     --do "js" (any number, in order)  puts the page in a state first, e.g. --do "document.querySelector('#menu').click()"
   check <url>                                                 what breaks the style or the page, in a few lines (--do for other states)
   same <old> <new> --do "js" --do "js" …                      did words, links or behaviour change? steps run on both pages
   paint <marble|stone|silk|metal> --out f.webp --size WxH    a material drawn by the graphics chip, for when Blender is missing
   letters "<text>" --out f.png [--font f --weight .012 --space .16]       joined letters (Arabic) as a shape for render.sh "chisel --mask f.png"
   <url> may be a file. A look may also be a folder with look.css and pictures, or "none" for the page as it is. */
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [, , command, target, ...rest] = process.argv, here = dirname(fileURLToPath(import.meta.url));
const all = name => rest.flatMap((a, i) => a === `--${name}` ? [rest[i + 1]] : []), one = (name, fallback) => all(name)[0] ?? fallback, has = name => rest.includes(`--${name}`);
const wait = ms => new Promise(done => setTimeout(done, ms)), fail = text => { console.log('FAIL ' + text); process.exit(1); };
if (!command || !target) { console.log(readFileSync(fileURLToPath(import.meta.url), 'utf8').match(/\/\*([\s\S]*?)\*\//)[1].trim()); process.exit(0); }
if (typeof WebSocket === 'undefined') fail('Node 22 or newer is needed.');

const env = process.env, homes = [env.PROGRAMFILES, env['PROGRAMFILES(X86)'], env.LOCALAPPDATA].filter(Boolean);
const browser = env.BROWSER_PATH || [...homes.flatMap(h => ['Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe', 'BraveSoftware/Brave-Browser/Application/brave.exe'].map(p => join(h, p))),
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium', '/usr/bin/microsoft-edge'].find(existsSync);
if (!browser) fail('no Chrome, Edge, Brave or Chromium found; set BROWSER_PATH.');

const profile = mkdtempSync(join(tmpdir(), 'alaziz-look-')), run = spawn(browser, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--force-color-profile=srgb', '--allow-file-access-from-files', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const stop = async code => { try { await send('Browser.close'); } catch { run.kill(); } await wait(250); try { rmSync(profile, { recursive: true, force: true, maxRetries: 4, retryDelay: 200 }); } catch { /* The system clears it later. */ } process.exit(code); };
setTimeout(() => { console.log('FAIL took more than 90 seconds'); run.kill(); process.exit(1); }, 90000).unref();
const address = await new Promise((done, no) => { let text = ''; run.stderr.on('data', d => { text += d; const m = text.match(/ws:\/\/\S+/); if (m) done(m[0]); }); run.on('exit', () => no(new Error('the browser closed'))); }).catch(e => fail(e.message));
const socket = new WebSocket(address), waiting = new Map(), hears = new Set(); let id = 0; await new Promise(done => socket.addEventListener('open', done));
socket.addEventListener('message', ({ data }) => { const m = JSON.parse(data); if (m.id) { const [done, no] = waiting.get(m.id); waiting.delete(m.id); m.error ? no(new Error(m.error.message)) : done(m.result); } else for (const f of hears) f(m); });
function send(method, params = {}, sessionId) { return new Promise((done, no) => { waiting.set(++id, [done, no]); socket.send(JSON.stringify({ id, method, params, sessionId })); }); }

/** Opens a page and gives back a few plain tools for it. */
async function open(url, width, height, scale = 1) {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' }), { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true }), $ = (m, p) => send(m, p, sessionId), errors = [], sizes = new Map(), kinds = new Map(), sent = new Map(); let busy = 0, last = Date.now();
  hears.add(m => { if (m.sessionId !== sessionId) return; last = Date.now(); if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description?.split('\n')[0] || m.params.exceptionDetails.text); if (m.method === 'Network.requestWillBeSent') { busy++; sent.set(m.params.requestId, m.params.request.url.slice(0, 300)); } if (m.method === 'Network.loadingFailed') { busy--; if (!m.params.canceled) errors.push(`not found: ${basename(sent.get(m.params.requestId) || '?')}`); } if (m.method === 'Network.responseReceived') { kinds.set(m.params.requestId, m.params); if (m.params.response.status >= 400 && !m.params.response.url.endsWith('/favicon.ico')) errors.push(`${m.params.response.status} ${m.params.response.url}`); } if (m.method === 'Network.loadingFinished') { busy--; sizes.set(m.params.requestId, m.params.encodedDataLength); } });
  await Promise.all(['Page.enable', 'Runtime.enable', 'Network.enable'].map(m => $(m))); await $('Page.setBypassCSP', { enabled: true }); await $('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile: width < 700 });
  const run = async code => { const r = await $('Runtime.evaluate', { expression: code, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  const still = async () => { const start = Date.now(); while (Date.now() - start < 9000 && (busy > 0 || Date.now() - last < 350)) await wait(80); await run('document.fonts.ready.then(() => 1)'); };
  await $('Page.navigate', { url }); await wait(200); await still();
  return { run, still, errors, sizes, kinds, shot: async clip => (await $('Page.captureScreenshot', { format: 'png', captureBeyondViewport: !!clip, ...(clip && { clip: { ...clip, scale: 1 } }) })).data, size: (width, height) => $('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile: width < 700 }), close: () => send('Target.closeTarget', { targetId }) };
}
const web = t => /^(https?|file|data):/.test(t) ? t : pathToFileURL(resolve(t)).href, pair = (t, d) => (t || d).split('x').map(Number);
const type = { '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
/** A look with its pictures packed in, so it can be laid on any page without a server. */
function dress(path) { const file = existsSync(path) && statSync(path).isDirectory() ? join(path, 'look.css') : path; return readFileSync(file, 'utf8').replace(/url\(\s*["']?(?!data:|https?:|#)([^"')]+)["']?\s*\)/g, (whole, p) => { const f = resolve(dirname(file), p.split(/[?#]/)[0]); return existsSync(f) ? `url("data:${type[extname(f)] || 'application/octet-stream'};base64,${readFileSync(f).toString('base64')}")` : whole; }); }

const act = async p => { for (const step of all('do')) { await p.run(step); await wait(120); } };
async function sheet() {
  const sizes = (all('size').length ? all('size') : ['1440x900']).map(s => pair(s)), looks = all('look').length ? all('look') : ['none'], out = one('out', 'sheet.png'), names = all('name'), phone = sizes.every(([w]) => w < 700);
  const jobs = looks.flatMap((look, i) => sizes.map(([w, h]) => ({ look, w, h, name: (names[i] || (look === 'none' ? 'Before' : basename(look).replace(/\.css$/, ''))) + (sizes.length > 1 ? `, ${w}` : '') })));
  const shots = await Promise.all(jobs.map(async ({ look, w, h }) => {
    const phone = w < 700, p = await open(web(target), w, h, phone ? 2 : 1);
    if (look !== 'none') await p.run(`{ const s = document.createElement('style'); s.textContent = ${JSON.stringify(dress(look))}; document.head.append(s); document.documentElement.dataset.look = ${JSON.stringify(basename(look).replace(/\.css$/, ''))}; }`);
    await act(p); await wait(Number(one('wait', 500))); await p.still(); let clip;
    if (one('clip')) clip = await p.run(`(() => { const r = document.querySelector(${JSON.stringify(one('clip'))}).getBoundingClientRect(); return { x: Math.max(0, r.x + scrollX), y: Math.max(0, r.y + scrollY), width: Math.min(r.width, innerWidth), height: Math.min(r.height, 2400) }; })()`); else if (has('full')) clip = await p.run('({ x: 0, y: 0, width: innerWidth, height: Math.min(document.documentElement.scrollHeight, 5200) })');
    const png = await p.shot(clip); if (p.errors.length) console.log(`NOTE ${look}: ${p.errors.slice(0, 2).join(' | ')}`); await p.close(); return png;
  }));
  if (jobs.length === 1) writeFileSync(out, Buffer.from(shots[0], 'base64'));
  else { // One picture under 1600 px wide costs far fewer tokens than several, and is easier to choose from
    const n = jobs.length, mixed = sizes.length > 1, columns = phone ? n : mixed ? sizes.length : n === 2 || n === 4 ? 2 : n > 4 ? 3 : 1, wide = phone ? Math.min(330 * columns + 40, 1500) : columns === 1 ? 1000 : 1500, tracks = mixed ? sizes.map(([w, h]) => `${(w / h).toFixed(3)}fr`).join(' ') : `repeat(${columns},1fr)`, p = await open('about:blank', wide, 200);
    await p.run(`document.body.style.cssText = 'margin:0;padding:18px;background:#101012;display:grid;gap:18px;align-items:start;grid-template-columns:${tracks};font:600 19px Georgia,serif;color:#eadfc8'; document.body.innerHTML = ${JSON.stringify(shots.map((s, i) => `<figure style="margin:0"><img style="width:100%;display:block" src="data:image/png;base64,${s}"><figcaption style="padding:9px 2px">${i + 1}  ${jobs[i].name.replace(/</g, '&lt;')}</figcaption></figure>`).join(''))}; Promise.all([...document.images].map(i => i.decode())).then(() => 1)`);
    const high = await p.run('document.body.scrollHeight'); writeFileSync(out, Buffer.from(await p.shot({ x: 0, y: 0, width: wide, height: high }), 'base64'));
  }
  console.log(`DONE ${out} (${jobs.length} ${jobs.length === 1 ? 'picture' : 'pictures'}, ${sizes.map(s => s.join('x')).join(' and ')})`);
}

/* Runs inside the page. Everything here is a fact that can be measured; taste is left to the eyes. */
const inspect = () => {
  const found = [], add = (rank, text) => found.push([rank, text]), lum = ([r, g, b]) => { const f = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
  const board = document.createElement('canvas').getContext('2d', { willReadFrequently: true }), color = c => { board.clearRect(0, 0, 1, 1); board.fillStyle = '#000'; board.fillStyle = c; board.fillRect(0, 0, 1, 1); const [r, g, b, a] = board.getImageData(0, 0, 1, 1).data; return [r, g, b, a / 255]; };
  const name = e => e.tagName.toLowerCase() + (e.id ? `#${e.id}` : e.classList.length ? `.${[...e.classList].slice(0, 2).join('.')}` : ''), seen = e => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > .05; };
  const ground = e => { const stack = []; let picture = false; for (let n = e; n; n = n.parentElement) { const s = getComputedStyle(n), c = color(s.backgroundColor); if (c[3] > 0) stack.push(c); if (c[3] > .97) break; if (s.backgroundImage !== 'none') { picture = true; if (!c[3]) break; } } let base = stack.length && stack.at(-1)[3] > .97 ? stack.pop() : [255, 255, 255, 1]; for (const c of stack.reverse()) base = base.map((v, i) => i < 3 ? c[i] * c[3] + v * (1 - c[3]) : 1); return { base, picture }; };
  const words = [...document.querySelectorAll('body *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1) && seen(e) && !e.closest('script,style,noscript,svg')), weak = new Map(), faces = new Map(), photo = [];
  for (const e of words) { const s = getComputedStyle(e), size = parseFloat(s.fontSize), { base, picture } = ground(e), ink = color(s.color), a = lum(ink), b = lum(base), ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05), big = size >= 24 || size >= 18.6 && +s.fontWeight >= 700; faces.set(s.fontFamily.split(',')[0].replace(/["']/g, ''), (faces.get(s.fontFamily.split(',')[0].replace(/["']/g, '')) || 0) + 1); if (picture) { const range = document.createRange(); range.setStartBefore([...e.childNodes].find(n => n.nodeType === 3 && n.textContent.trim())); range.setEndAfter([...e.childNodes].findLast(n => n.nodeType === 3 && n.textContent.trim())); const r = range.getBoundingClientRect(); // Only the words themselves, not the whole button
      photo.push({ name: name(e), ink: ink.slice(0, 3), big, x: r.x + scrollX, y: r.y + scrollY, width: r.width, height: r.height }); } else if (ratio < (big ? 3 : 4.5)) weak.set(name(e), ratio.toFixed(1)); if (size < 13) add(2, `small text ${size}px: ${name(e)}`); }
  if (weak.size) add(1, `hard to read (contrast): ${[...weak].slice(0, 6).map(([n, r]) => `${n} ${r}`).join(', ')}${weak.size > 6 ? ` +${weak.size - 6}` : ''}`);
  if (document.documentElement.scrollWidth > innerWidth + 1) { const far = [...document.querySelectorAll('body *')].filter(e => seen(e) && e.getBoundingClientRect().right > innerWidth + 1 && getComputedStyle(e).position !== 'fixed').slice(0, 3).map(name); add(1, `wider than the screen by ${document.documentElement.scrollWidth - innerWidth}px: ${far.join(', ')}`); }
  const cut = [...document.querySelectorAll('h1,h2,h3,p,a,button,input,select,li,img')].filter(e => { if (!seen(e)) return false; const r = e.getBoundingClientRect(); for (let n = e.parentElement; n && n !== document.body; n = n.parentElement) { const s = getComputedStyle(n), q = n.getBoundingClientRect(); if (/auto|scroll/.test(s.overflowX)) return false; if (/hidden|clip/.test(s.overflowX) && (r.right > q.right + 2 || r.left < q.left - 2) && q.width > 40) return e.tagName !== 'IMG'; } return false; }); if (cut.length) add(1, `cut off at the edge: ${[...new Set(cut.map(name))].slice(0, 4).join(', ')}`);
  const small = [...document.querySelectorAll('button,a,input,select,[role=button]')].filter(e => { if (!seen(e) || e.tagName === 'A' && getComputedStyle(e).display === 'inline') return false; const r = e.getBoundingClientRect(); return Math.min(r.width, r.height) < 40 && !/hidden|checkbox|radio/.test(e.type || ''); }); if (small.length) add(innerWidth < 700 ? 1 : 3, `small to tap (<40px): ${[...new Set(small.map(name))].slice(0, 5).join(', ')}`);
  const dark = lum(ground(document.body).base) < .2 || !!document.querySelector('[data-alaziz="full"]'), white = [...document.querySelectorAll('body *')].filter(e => { const c = color(getComputedStyle(e).backgroundColor), r = e.getBoundingClientRect(); return seen(e) && c[3] > .8 && lum(c) > .75 && r.width * r.height > 24000; }); if (dark && white.length) add(1, `light boxes on a dark page: ${[...new Set(white.map(name))].slice(0, 5).join(', ')}`);
  const area = innerWidth * innerHeight, brown = [...document.querySelectorAll('html,body,body *')].filter(e => { const [r, g, b, a] = color(getComputedStyle(e).backgroundColor), q = e.getBoundingClientRect(), hi = Math.max(r, g, b), lo = Math.min(r, g, b); return a > .8 && q.width * q.height > area * .12 && r === hi && b === lo && g > b && (hi - lo) / (hi || 1) > .28 && hi < 190 && hi > 34 && (g - lo) / (hi - lo || 1) < .72 && (g - lo) / (hi - lo || 1) > .2; }); if (brown.length) add(2, `brown surfaces: ${[...new Set(brown.map(name))].slice(0, 4).join(', ')}`);
  const emoji = words.filter(e => /(?![©®™])\p{Extended_Pictographic}/u.test([...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(''))); if (emoji.length) add(2, `emoji used as decoration: ${[...new Set(emoji.map(name))].slice(0, 4).join(', ')}`);
  const main = [...faces].filter(([, n]) => n > 1).map(([f]) => f); if (main.length > 3) add(2, `${main.length} typefaces: ${main.join(', ')}`);
  const missing = [...document.images].filter(i => !i.hasAttribute('alt')).length; if (missing) add(2, `${missing} pictures without alt`);
  const css = [...document.styleSheets].flatMap(s => { try { return [...s.cssRules]; } catch { return []; } }).map(r => r.cssText).join('\n'); if (/@keyframes|transition/.test(css) && !/prefers-reduced-motion/.test(css)) add(2, 'motion without a prefers-reduced-motion rule'); if (/(button|a|\.btn)[^{]*\{[^}]*outline:\s*(none|0)/.test(css) && !/:focus-visible/.test(css)) add(2, 'focus ring removed without a :focus-visible style');
  const arab = words.filter(e => /[\u0620-\u064a]/.test([...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(''))); if (arab.length) { // Arabic letters hang together and stand higher and lower than Latin ones
    const apart = arab.filter(e => parseFloat(getComputedStyle(e).letterSpacing)); if (apart.length) add(1, `letter-spacing tears Arabic letters apart: ${[...new Set(apart.map(name))].slice(0, 4).join(', ')}`);
    const way = arab.filter(e => getComputedStyle(e).direction !== 'rtl'); if (way.length > arab.length / 2) add(1, 'Arabic text without dir="rtl"');
    const east = words.filter(e => /[\u0660-\u0669]/.test(e.textContent)); if (east.length) add(2, `eastern digits, this style uses 0-9: ${name(east[0])}`);
    const tight = arab.filter(e => { const s = getComputedStyle(e); return s.overflowY !== 'visible' && parseFloat(s.lineHeight) < parseFloat(s.fontSize) * 1.45; }); if (tight.length) add(1, `dots and hamza may be cut off (overflow, low line-height): ${[...new Set(tight.map(name))].slice(0, 4).join(', ')}`);
    if (document.documentElement.lang.startsWith('ar')) { const left = words.filter(e => !e.closest('[lang]:not(html),[translate=no]') && /[a-zA-Z\u00c0-\u017f]{3,}/.test([...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').replace(/\S+@\S+|https?:\S+/g, ''))); if (left.length) add(2, `not in Arabic (mark names that shall stay with translate="no"): ${[...new Set(left.map(e => '"' + e.textContent.trim().slice(0, 24) + '"'))].slice(0, 5).join(', ')}`); const pic = [...document.querySelectorAll('[alt],[aria-label],[placeholder],[title]')].flatMap(e => ['alt', 'aria-label', 'placeholder', 'title'].map(a => e.getAttribute(a)).filter(t => t && /[a-zA-Z\u00c0-\u017f]{3,}/.test(t) && !/@/.test(t))); if (pic.length) add(2, `hidden texts not in Arabic: "${[...new Set(pic)].slice(0, 3).join('", "')}"`); }
  }
  const spread = [...document.querySelectorAll('body *')].filter(e => seen(e) && /bounce|elastic|wobble|jello/i.test(getComputedStyle(e).animationName)); if (spread.length) add(2, `toy-like motion: ${name(spread[0])}`);
  return { found, photo: photo.filter(p => p.width * p.height > 200).slice(0, 26) };
};
async function check() {
  const lines = [];
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const p = await open(web(target), w, h); await act(p); await wait(500); const { found, photo } = await p.run(`(${inspect})()`);
    if (photo.length) { // Text on a picture is measured against the real pixels behind it, with the words hidden
      await p.run(`{ const s = document.createElement('style'); s.textContent = '*{color:#0000!important;text-shadow:none!important;-webkit-text-fill-color:#0000!important;transition:none!important}'; document.head.append(s); }`); await wait(150); const high = await p.run('Math.min(document.documentElement.scrollHeight, 6000)'), png = await p.shot({ x: 0, y: 0, width: w, height: high });
      const weak = await p.run(`(async () => { const i = new Image(); i.src = 'data:image/png;base64,${png}'; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const t = c.getContext('2d', { willReadFrequently: true }); t.drawImage(i, 0, 0); const f = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, L = (r, g, b) => .2126 * f(r) + .7152 * f(g) + .0722 * f(b); return ${JSON.stringify(photo)}.flatMap(q => { if (q.y + q.height > c.height || q.x < 0) return []; const d = t.getImageData(q.x, q.y, Math.max(1, Math.min(q.width, c.width - q.x)), Math.max(1, q.height)).data, a = L(...q.ink), r = []; for (let k = 0; k < d.length; k += 4 * 7) { const b = L(d[k], d[k + 1], d[k + 2]); r.push((Math.max(a, b) + .05) / (Math.min(a, b) + .05)); } r.sort((x, y) => x - y); const v = r[Math.floor(r.length * .08)]; return v < (q.big ? 3 : 4.5) ? [q.name + ' ' + v.toFixed(1)] : []; }); })()`); if (weak.length) found.push([1, `hard to read on the picture: ${[...new Set(weak)].slice(0, 6).join(', ')}`]);
    }
    if (p.errors.length) found.push([1, `errors: ${[...new Set(p.errors)].slice(0, 3).join(' | ')}`]); if (w > 700) { let pictures = 0; const heavy = []; for (const [k, r] of p.kinds) if (r.type === 'Image') { const n = p.sizes.get(k) || 0; pictures += n; if (n > 350e3) heavy.push(`${basename(new URL(r.response.url).pathname)} ${Math.round(n / 1024)}kB`); } if (pictures > 1.6e6 || heavy.length) found.push([2, `heavy pictures (${Math.round(pictures / 1024)}kB): ${heavy.slice(0, 3).join(', ')}`]); }
    for (const [rank, text] of found.sort((a, b) => a[0] - b[0])) lines.push(`${['', 'FIX ', 'LOOK', 'note'][rank]} ${w > 700 ? 'desktop' : 'phone  '} ${text}`); await p.close();
  }
  console.log(lines.length ? [...new Set(lines)].slice(0, 22).join('\n') : 'OK nothing to fix on desktop or phone');
}

/** Compares what a visitor can read and do: all words and links at the start, then what changes on the page after every step. */
async function same() {
  const read = `(() => { const w = document.createTreeWalker(document.body, 4), parts = []; while (w.nextNode()) { const e = w.currentNode.parentElement; if (!e.closest('script,style,noscript') && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden') parts.push(w.currentNode.data); } const t = parts.join(' ').toLowerCase().replace(/[^\\p{L}\\p{N}\\s.,:%-]/gu, ' ').split(/\\s+/).filter(w => /[\\p{L}\\p{N}]/u.test(w)).map(w => w.replace(/^[.,:-]+|[.,:-]+$/g, '')); return { words: t, links: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')), locked: [...document.querySelectorAll('button,input,select,textarea')].filter(e => e.disabled).length, fields: [...document.querySelectorAll('input,select,textarea')].map(e => (e.name || e.id) + (e.required ? '*' : '')) }; })()`;
  const pages = await Promise.all([target, rest[0]].map(u => open(web(u), 1280, 900))), [a, b] = await Promise.all(pages.map(p => p.run(read))), less = (x, y) => { const n = new Map(); for (const w of y) n.set(w, (n.get(w) || 0) + 1); return x.filter(w => { const c = n.get(w) || 0; n.set(w, c - 1); return c < 1; }); }, lines = [];
  for (const [what, x, y] of [['words gone', a.words, b.words], ['words new', b.words, a.words], ['links gone', a.links, b.links], ['fields gone', a.fields, b.fields]]) { const d = less(x, y); if (d.length) lines.push(`${what}: ${d.slice(0, 24).join(' ')}${d.length > 24 ? ` +${d.length - 24}` : ''}`); }
  let old = [a, b]; for (const [i, step] of all('do').entries()) { const now = await Promise.all(pages.map(async p => { try { await p.run(step); await wait(400); return await p.run(read); } catch (e) { return { words: ['error:', e.message.split('\n')[0]], links: [], locked: -1, fields: [] }; } })), told = now.map((n, k) => less(n.words, old[k].words).join(' ') + ` (${n.locked} locked)`); lines.push(`${told[0] === told[1] ? 'same     ' : 'DIFFERENT'} step ${i + 1}: ${told[0]}${told[0] === told[1] ? '' : `  <->  ${told[1]}`}`.slice(0, 260)); old = now; }
  for (const [k, p] of pages.entries()) if (p.errors.length) lines.push(`errors ${k ? 'new' : 'old'}: ${p.errors.slice(0, 2).join(' | ')}`); console.log(lines.join('\n') || 'same words, links and fields');
}

async function paint() {
  const [w, h] = pair(one('size'), '1600x900'), out = one('out', `${target}.webp`), p = await open(web(join(here, 'paint.html')), 400, 300), data = await p.run(`paint(${JSON.stringify({ kind: target, w, h, colors: one('colors', '').split(',').filter(Boolean), seed: Number(one('seed', 1)), scale: Number(one('scale', 1)), calm: one('calm', '').split(',').filter(Boolean).map(Number) })})`);
  if (!data) { console.log('FAIL the graphics chip refused; use a smaller --size'); return 1; } mkdirSync(dirname(resolve(out)), { recursive: true }); writeFileSync(out, Buffer.from(data.split(',')[1], 'base64')); console.log(`DONE ${out} ${w}x${h} ${Math.round(statSync(out).size / 1024)}kB`);
}
/** The browser joins Arabic letters, which Blender does not. White on nothing, 2400 wide. --weight thickens the strokes a little, so that thin joints survive the chisel; --space sets words further apart. */
async function letters() {
  const arabic = /[\u0590-\u08ff]/.test(target), font = one('font', join(here, '../assets/fonts', arabic ? 'reem-kufi-600.woff2' : 'cinzel-600.woff2')), out = one('out', 'letters.png'), p = await open('about:blank', 400, 300);
  const data = await p.run(`(async () => { const f = new FontFace('L', 'url(data:font/woff2;base64,${readFileSync(font).toString('base64')})'); document.fonts.add(await f.load()); const text = ${JSON.stringify(target)}, w = ${Number(one('weight', arabic ? .012 : 0))}, c = document.createElement('canvas'), x = c.getContext('2d'), set = s => { x.font = s + 'px L'; x.direction = ${arabic} ? 'rtl' : 'ltr'; x.textAlign = 'left'; x.wordSpacing = s * ${Number(one('space', arabic ? .16 : 0))} + 'px'; }; set(400);
    const m = x.measureText(text), e = w * 200, wide = m.actualBoundingBoxLeft + m.actualBoundingBoxRight + 2 * e, s = 2380 / wide; c.width = 2400; c.height = Math.round((m.actualBoundingBoxAscent + m.actualBoundingBoxDescent + 2 * e) * s + 20); set(400 * s); x.fillStyle = x.strokeStyle = '#fff'; x.lineWidth = Math.max(.01, w * 400 * s); x.miterLimit = 3;
    const at = [10 + (m.actualBoundingBoxLeft + e) * s, 10 + (m.actualBoundingBoxAscent + e) * s]; x.fillText(text, ...at); if (w) x.strokeText(text, ...at); return c.toDataURL('image/png'); })()`);
  mkdirSync(dirname(resolve(out)), { recursive: true }); writeFileSync(out, Buffer.from(data.split(',')[1], 'base64')); console.log(`DONE ${out}`);
}
try { await stop(await ({ sheet, check, same, paint, letters }[command] || (() => { console.log('FAIL unknown command'); return 1; }))() || 0); } catch (e) { console.log('FAIL ' + e.message.split('\n')[0]); await stop(1); }
