#!/usr/bin/env node
/* Measures how deep a sound is, and writes the built-in sounds as files.
   measure <file or folder> …   wav directly; mp3, ogg and others through ffmpeg     measure built-in
   write <folder> [names …]     the built-in sounds as wav
   deepen <in> <out>            makes a recorded sound heavier (ffmpeg); a pure high ping cannot be saved, make a new one */
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, extname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const at = join(dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'sound'), { SOUNDS, make } = await import(pathToFileURL(join(at, 'sound.js'))), RATE = 44100, [, , what, ...args] = process.argv;
const tool = a => { try { return execFileSync('ffmpeg', ['-v', 'error', '-nostdin', ...a], { maxBuffer: 2e8 }); } catch (e) { console.log(e.code === 'ENOENT' ? 'FAIL ffmpeg is needed for this file type' : 'FAIL ' + String(e.stderr || e.message).trim().split('\n')[0]); process.exit(1); } };
function wav(d) { const b = Buffer.alloc(44 + d.length * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + d.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(RATE, 24); b.writeUInt32LE(RATE * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(d.length * 2, 40); d.forEach((v, i) => b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v)) * 32767), 44 + i * 2)); return b; }
function load(file) { const b = readFileSync(file); if (b.toString('latin1', 0, 4) === 'RIFF' && b.readUInt16LE(20) === 1 && b.readUInt16LE(34) === 16 && b.readUInt32LE(24) === RATE && b.readUInt16LE(22) === 1 && b.toString('latin1', 36, 40) === 'data') return Float32Array.from({ length: (b.length - 44) >> 1 }, (_, i) => b.readInt16LE(44 + i * 2) / 32768); const raw = tool(['-i', file, '-ac', '1', '-ar', String(RATE), '-f', 'f32le', '-']); return new Float32Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + (raw.length & ~3))); }
function fft(re, im) { const n = re.length; for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; } } for (let l = 2; l <= n; l <<= 1) { const a = -2 * Math.PI / l; for (let i = 0; i < n; i += l) for (let k = 0; k < l / 2; k++) { const c = Math.cos(a * k), s = Math.sin(a * k), p = i + k, q = p + l / 2, x = re[q] * c - im[q] * s, y = re[q] * s + im[q] * c; re[q] = re[p] - x; im[q] = im[p] - y; re[p] += x; im[p] += y; } } }
/** The verdict follows the ear: what counts is how much of the sound lies high, not the lowest note in it. */
function judge(d) {
  const n = 2 ** Math.ceil(Math.log2(Math.max(d.length, 8192))), re = new Float64Array(n), im = new Float64Array(n); re.set(d); fft(re, im); let sum = 0, high = 0, deep = 0, mean = 0, top = 0, peak = 0;
  for (let i = 1; i < n / 2; i++) { const f = i * RATE / n, e = re[i] ** 2 + im[i] ** 2; sum += e; mean += e * f; if (f > 1000) high += e; if (f < 60) deep += e; if (e > top) { top = e; peak = f; } } mean /= sum; high = 100 * high / sum; deep = 100 * deep / sum; const loud = d.reduce((m, v) => Math.max(m, Math.abs(v)), 0);
  return { mean, high, peak, seconds: d.length / RATE, loud, verdict: high > 8 || mean > 520 ? 'TOO BRIGHT: deepen it or ask for a heavier material' : deep > 55 ? 'too deep for phones: raise it a little' : loud > .985 ? 'clips: lower it' : 'ok' };
}
const row = (name, d) => { const j = judge(d); return `${name.padEnd(14)} ${j.seconds.toFixed(1)}s  centre ${String(Math.round(j.mean)).padStart(4)} Hz  above 1 kHz ${j.high.toFixed(1).padStart(4)}%  ${j.verdict}`; };
if (what === 'measure') { const list = !args.length || args[0] === 'built-in' ? Object.keys(SOUNDS).map(n => [n, () => make(n)]) : args.flatMap(p => statSync(p).isDirectory() ? readdirSync(p).filter(f => /\.(wav|mp3|ogg|m4a|flac|webm)$/i.test(f)).map(f => join(p, f)) : [p]).map(f => [basename(f, extname(f)), () => load(f)]); if (!list.length) console.log('No sound files found there'); for (const [name, get] of list) console.log(row(name, get())); }
else if (what === 'write') { const [folder = 'sounds', ...names] = args; mkdirSync(folder, { recursive: true }); for (const n of names.length ? names : Object.keys(SOUNDS)) writeFileSync(join(folder, n + '.wav'), wav(make(n))); console.log('DONE ' + folder); }
else if (what === 'deepen') { let slow = 1; const first = load(args[0]); while (judge(first).mean / slow > 1500 && slow < 4) slow *= 2; // Played slower it sounds larger and heavier; a filter alone cannot save a pure high note
  tool(['-y', '-i', args[0], '-af', `aresample=${RATE},asetrate=${RATE / slow},aresample=${RATE},highpass=f=45,lowpass=f=1100:p=2,lowpass=f=1800:p=2,equalizer=f=140:t=q:w=1:g=4,loudnorm=I=-18:TP=-1.5`, '-ar', String(RATE), args[1]]); console.log(row(basename(args[1]), load(args[1]))); }
else console.log(readFileSync(fileURLToPath(import.meta.url), 'utf8').match(/\/\*([\s\S]*?)\*\//)[1].trim());
