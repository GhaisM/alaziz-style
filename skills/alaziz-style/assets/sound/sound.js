/* Deep sounds of expensive things: oak, leather, silk, stone, thick crystal, heavy gold and iron. No instruments. Nothing chimes and nothing beeps.
   Every sound is worked out from materials.js when it is first needed (no files to load) and played a hair higher or lower each time.
     import { createSound } from './sound.js';  const sound = createSound({ enabled: saved });  button.onclick = () => sound.play('press');
   Browsers allow sound only after the first tap. Always offer a switch, and remember the choice. */
import { RATE, bench } from './materials.js';
export const LOUDNESS = 1.5;

/** name: [seconds, loudness, how it is built]. Neighbouring sounds differ in material, rhythm AND length, not only in pitch. */
export const SOUNDS = {
  // Touch
  press: [.2, .2, b => b.strike('leather', { f: 175, contact: .003 }).strike('oak', { f: 210, g: .4, ring: .5 })],
  toggle: [.24, .3, b => b.strike('gold', { f: 196, ring: .3, contact: .003 }).strike('leather', { f: 120, g: .7 })],
  select: [.3, .3, b => b.brush({ f: 520, to: 380, d: .07, g: .5, attack: .02 }).strike('silk', { f: 190, at: .05 }).strike('oak', { f: 165, at: .05, g: .6, ring: .6 })],
  error: [.5, .5, b => [[0, 117], [.13, 92]].forEach(([at, f]) => b.strike('oak', { f, at, contact: .006 }).strike('leather', { f: f * .7, at, g: .7 }))],
  // Moving: a weighted foot on felt, one per step, then the arrival
  step: [.12, .5, b => b.sink({ f: 168, to: 104, d: .07, g: .5 }).brush({ f: 620, d: .02, g: .12 }), 0],
  arrive: [.3, .66, b => b.sink({ f: 118, to: 66, d: .2, g: .65 }).brush({ f: 420, d: .05, g: .12 }), 0],
  tick: [.12, .24, b => b.strike('oak', { f: 205, contact: .002, ring: .4 }).brush({ f: 620, d: .014, g: .3 })],
  stop: [.7, .75, (b, { nr = 0 } = {}) => b.sink({ f: 96, to: 60, d: .22, g: .7 }).brush({ f: 250 + nr * 40, d: .045, g: .6, q: 2.4 }).strike('oak', { f: 122 + nr * 22, g: .6, ring: 1.2 })],
  // Panels and pages
  open: [.9, .5, b => b.brush({ f: 260, to: 470, d: .42, g: .8, attack: .2, q: .8 }).strike('leather', { f: 104, at: .36, g: .7, contact: .007 })],
  close: [.6, .5, b => b.brush({ f: 420, to: 220, d: .2, g: .6, attack: .05 }).strike('oak', { f: 104, at: .17, contact: .006 }).strike('leather', { f: 82, at: .17, g: .8 })],
  page: [.5, .36, b => b.brush({ f: 340, to: 540, d: .24, g: .9, attack: .1, q: 1 }).strike('silk', { f: 150, at: .2, g: 1.1 })],
  // Things that count
  add: [.6, .5, b => b.strike('glass', { f: 262, g: .5, contact: .005 }).strike('leather', { f: 98, g: 1, contact: .006 })],
  remove: [.5, .45, b => b.brush({ f: 300, to: 190, d: .16, g: .5, attack: .05 }).strike('leather', { f: 88, at: .13, g: 1, contact: .008 })],
  coin: [.9, .55, b => [[0, 165], [.1, 147]].forEach(([at, f]) => b.strike('gold', { f, at, contact: .003 }).strike('leather', { f: 92, at, g: .8, contact: .006 }))],
  gain: [1.2, .65, b => [[0, 139], [.13, 156], [.26, 185]].forEach(([at, f], i) => b.strike('gold', { f, at, g: .8 + i * .1, contact: .003 }).strike('leather', { f: 84, at, g: .8, contact: .006 }))],
  pay: [.8, .5, b => b.brush({ f: 340, to: 220, d: .24, g: .5, attack: .07 }).strike('gold', { f: 131, at: .2, g: .8, contact: .005 }).strike('leather', { f: 82, at: .2, contact: .006 })],
  build: [.7, .7, b => [[0, 139], [.16, 124]].forEach(([at, f]) => b.strike('oak', { f, at, contact: .003 }).strike('stone', { f: f * .72, at, g: .9 }))],
  // Moments
  seal: [1.2, .8, b => b.sink({ f: 110, to: 60, d: .22, g: .9 }).strike('oak', { f: 116, g: .8, contact: .005 }).strike('leather', { f: 82, at: .02, g: .8 }).strike('iron', { f: 98, at: .12, g: .4, contact: .01, ring: .5 }).strike('stone', { f: 92, at: .12, g: .6, contact: .006, ring: 1.6 })],
  notice: [1, .5, b => [[0, 156, 1], [.3, 124, .85]].forEach(([at, f, g]) => b.strike('stone', { f, at, g, contact: .005, ring: 2.4 }).strike('leather', { f: f * .66, at, g: .7 * g, contact: .006 }))],
  knock: [1, .65, b => [[0, 1], [.24, .85]].forEach(([at, g]) => b.strike('oak', { f: 117, at, g, contact: .005, ring: 1.5 }).strike('leather', { f: 87, at, g: .6 * g }))],
  warning: [.8, .7, b => [[0, 92, 1], [.24, 80, .8]].forEach(([at, f, g]) => b.strike('stone', { f, at, g, contact: .007, ring: 2.2 }).strike('oak', { f: f * 1.3, at, g: .6 * g, contact: .006 }).sink({ f, to: f * .7, d: .16, g: .6 * g, at }))],
  success: [1.9, .7, b => { [[0, 98], [.18, 123], [.36, 147]].forEach(([at, f]) => b.strike('gold', { f, at, g: .7, contact: .005 }).strike('leather', { f: 82, at, g: .6 })); b.sink({ f: 104, to: 62, d: .5, g: .9, at: .58, attack: .01 }).strike('stone', { f: 87, at: .58, g: .9, contact: .008, ring: 3 }).strike('iron', { f: 98, at: .6, g: .35, contact: .012, ring: .9 }); }],
  triumph: [4.2, .85, b => { [[0, 1], [.2, .8], [.4, .9]].forEach(([at, g]) => b.strike('iron', { f: 116, at, g: .6 * g, contact: .005, ring: .3 }).strike('oak', { f: 98, at, g: .8 * g, contact: .005 })); b.brush({ f: 110, to: 210, d: 1.7, g: .8, at: .6, q: .8, attack: .6 }).sink({ f: 70, to: 58, d: 1.7, g: .5, at: .6, attack: .5 }); for (let i = 0; i < 9; i++) b.strike('stone', { f: 96 + i % 3 * 9, at: .75 + i * .16, g: .18 + .03 * i, contact: .008, ring: 1.6 }); b.sink({ f: 98, to: 54, d: .9, g: 1.2, at: 2.3, attack: .006 }).strike('stone', { f: 78, at: 2.3, g: 1.2, contact: .01, ring: 4 }).strike('gold', { f: 131, at: 2.32, g: .5, contact: .006, ring: 3 }).strike('iron', { f: 87, at: 2.3, g: .45, contact: .014, ring: 1.4 }); }], // Three bolts are drawn, a stone door rolls aside and comes to rest
  door: [3, .75, b => b.strike('iron', { f: 131, g: .7, contact: .004, ring: .12 }).strike('oak', { f: 110, g: .8 }).strike('iron', { f: 104, at: .24, g: .8, contact: .005, ring: .2 }).strike('oak', { f: 87, at: .24 }).brush({ f: 120, to: 190, d: 1.5, g: .5, at: .45, q: .8, attack: .5 }).sink({ f: 76, to: 54, d: 1.4, g: .4, at: .45, attack: .3 }).strike('leather', { f: 70, at: 1.85, g: .9, contact: .012, ring: 2 })]
};

/** One finished sound as samples. */
export function make(name, options) {
  const [seconds, level, build, press] = SOUNDS[name], b = bench(seconds, name.length * 97 + name.charCodeAt(0));
  build(b, options);
  return b.finish({ level, press: press === 0 ? .2 : undefined });
}

export function createSound({ enabled = true, volume = .7, Context = globalThis.AudioContext || globalThis.webkitAudioContext } = {}) {
  let ctx = null, master = null;
  const made = new Map(), level = () => enabled ? volume * LOUDNESS : 0;
  function ready(name, options) {
    const key = name + (options?.nr || '');
    if (!made.has(key)) { const data = make(name, options), buffer = ctx.createBuffer(1, data.length, RATE); buffer.getChannelData(0).set(data); made.set(key, buffer); }
    return made.get(key);
  }
  /** The rest is worked out while the browser has nothing better to do. */
  function prepare(names = Object.keys(SOUNDS)) {
    const later = globalThis.requestIdleCallback || (f => setTimeout(f, 60));
    if (names.length) later(() => { try { ready(names[0]); } catch { /* Made when it is needed instead. */ } prepare(names.slice(1)); });
  }
  function wake() {
    if (!enabled || !Context) return false;
    try {
      if (!ctx) {
        ctx = new Context();
        master = ctx.createGain(); master.gain.value = level();
        const limit = ctx.createDynamicsCompressor(); limit.threshold.value = -12; limit.ratio.value = 5;
        // Last of all a soft stop, so the heaviest blows press against it instead of cracking.
        const half = ctx.createGain(), stop = ctx.createWaveShaper(); half.gain.value = .5;
        stop.curve = Float32Array.from({ length: 1025 }, (_, i) => { const v = (i / 512 - 1) * 2, size = Math.abs(v); return Math.sign(v) * (size < .6 ? size : .6 + .36 * Math.tanh((size - .6) / .36)); });
        master.connect(limit); limit.connect(half); half.connect(stop); stop.connect(ctx.destination);
        // A panelled room with carpets: the echo is short and dark.
        const echo = ctx.createConvolver(), room = ctx.createGain(), tail = ctx.createBuffer(2, ctx.sampleRate * 1.6, ctx.sampleRate);
        for (let c = 0; c < 2; c++) { const data = tail.getChannelData(c); let dark = 0; for (let i = 0; i < data.length; i++) { dark += .11 * (Math.random() * 2 - 1 - dark); data[i] = dark * (1 - i / data.length) ** 3.6; } }
        echo.buffer = tail; room.gain.value = .28;
        master.connect(room); room.connect(echo); echo.connect(limit);
        setTimeout(prepare, 2500);
      }
      if (ctx.state === 'suspended') ctx.resume().catch(() => {});
      return true;
    } catch { return false; }
  }
  const apply = () => { if (master) master.gain.value = level(); };
  const files = new Map();
  return {
    wake,
    /** Recorded sounds (ElevenLabs, a library) under the same names: await sound.use({ seal: '/sound/seal.mp3' }). Missing files fall back to the built-in one. */
    async use(list) { if (!wake()) return; await Promise.all(Object.entries(list).map(async ([name, url]) => { try { files.set(name, await ctx.decodeAudioData(await (await fetch(url)).arrayBuffer())); } catch { /* The built-in sound plays instead. */ } })); },
    get enabled() { return enabled; },
    get volume() { return volume; },
    setEnabled(value) { enabled = !!value; apply(); if (enabled) wake(); },
    setVolume(value) { volume = Math.min(1, Math.max(0, Number(value) || 0)); apply(); },
    play(name, options) {
      if (!enabled || !SOUNDS[name] && !files.has(name) || globalThis.document?.hidden) return;
      // Before the first tap browsers keep audio suspended; queued sounds would all fire at once.
      if (!wake() || ctx.state !== 'running') return;
      try { const source = ctx.createBufferSource(); source.buffer = files.get(name) || ready(name, options); source.playbackRate.value = .97 + Math.random() * .06; source.connect(master); source.start(); } catch { /* Sound must never get in the way. */ }
    }
  };
}
