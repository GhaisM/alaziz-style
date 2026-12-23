/* Heavy things being struck, worked out rather than recorded: nothing to load, and the same on every device.
   A body rings in a handful of modes. Each has a pitch relative to the lowest one, a strength and a time to die away.
   What touches it decides the rest: a soft, slow contact cannot wake the high modes, so everything stays deep. */
export const RATE = 44100;
const TAU = Math.PI * 2, SILENT = .0001, GRAIN = { oak: [620, 1.1], stone: [820, 1.2], gold: [700, .6], iron: [680, .9], leather: [360, 1.3], bronze: [450, .2], drum: [320, .6], silk: [540, 1.6], glass: [900, .3] };

/** [pitch, strength, seconds] for every mode. */
export const MATERIALS = {
  oak: [[1, 1, .07], [1.52, .7, .055], [2.04, .62, .045], [2.71, .5, .034], [3.55, .36, .025], [4.4, .2, .018]],
  leather: [[1, 1, .06], [1.72, .42, .036], [2.6, .2, .024]],
  stone: [[1, 1, .05], [1.83, .66, .038], [2.64, .52, .03], [3.7, .36, .02], [5, .18, .014]],
  gold: [[1, 1, .14], [1.008, .5, .13], [2.32, .72, .11], [3.4, .46, .075], [4.9, .2, .04]],
  bronze: [[.5, .3, 1.5], [1, 1, 1.4], [1.006, .55, 1.3], [1.5, .4, .95], [2, .55, .8], [2.74, .36, .5], [3.6, .22, .3], [4.7, .09, .16]],
  iron: [[1, 1, .5], [1.012, .5, .46], [1.59, .74, .38], [2.42, .56, .28], [3.3, .38, .18], [4.5, .2, .1]],
  silk: [[1, .5, .04], [1.9, .2, .02]],
  glass: [[1, 1, .34], [1.51, .3, .22], [2.32, .22, .12]], // Thick crystal set down on cloth: keep it under 330 Hz
  drum: [[1, 1, .42], [1.5, .66, .34], [1.98, .5, .27], [2.44, .34, .19], [2.9, .2, .14], [3.9, .1, .08]]
};

function dice(seed) { return () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/** A stretch of silence to build one sound on. Times are in seconds, pitches in hertz. */
export function bench(seconds, seed = 1) {
  const data = new Float32Array(Math.ceil(seconds * RATE)), random = dice(seed);
  const b = {
    data,
    /** `contact` is how long the two things touch: short is hard, long is soft. */
    strike(material, { f, g = 1, at = 0, contact = .004, ring = 1, bend = 0 }) {
      const start = Math.round(at * RATE), rise = Math.exp(-3 / (contact * RATE));
      for (const [ratio, strength, seconds] of MATERIALS[material]) {
        const pitch = f * ratio, amp = g * strength / (1 + (.7 * pitch * contact) ** 2), fade = Math.exp(-1 / (seconds * ring * RATE)), length = Math.min(data.length - start, Math.ceil(seconds * ring * RATE * 6.5));
        // A steady mode is one multiplication per sample; only a drum skin that slackens needs the slow way.
        const turn = TAU * pitch / RATE, twice = 2 * Math.cos(turn); let phase = 0, level = amp, open = 1, now = 0, before = -Math.sin(turn);
        for (let i = 0; i < length; i++) {
          let wave = now;
          if (bend) { phase += turn * (1 + bend * Math.exp(-i / (.02 * RATE))); wave = Math.sin(phase); } else { const next = twice * now - before; before = now; now = next; }
          open *= rise; data[start + i] += wave * level * (1 - open); level *= fade;
        }
      }
      const [f0, amount] = GRAIN[material]; // The surface itself, heard for a moment as they meet
      return b.brush({ f: f0, d: .012 + contact * 3, g: g * amount, at, q: .9 });
    },
    /** A note that sinks: the weight in a thud. */
    sink({ f, to = f, d, g = 1, at = 0, attack = .004 }) {
      const start = Math.round(at * RATE), n = Math.round(d * RATE), up = Math.round(attack * RATE); let phase = 0;
      for (let i = 0; i < n && start + i < data.length; i++) { phase += TAU * f * (to / f) ** (i / n) / RATE; data[start + i] += Math.sin(phase) * (i < up ? SILENT * (g / SILENT) ** (i / up) : g * (SILENT / g) ** ((i - up) / (n - up))); }
      return b;
    },
    /** Something sliding over something else: noise around one pitch. */
    brush({ f, to = f, d, g = 1, at = 0, q = 1.1, attack = .003 }) {
      const start = Math.round(at * RATE), n = Math.round(d * RATE), up = Math.round(attack * RATE); let low = 0, band = 0;
      for (let i = 0; i < n && start + i < data.length; i++) { const k = 2 * Math.sin(Math.PI * f * (to / f) ** (i / n) / RATE), high = random() * 2 - 1 - low - band / q; band += k * high; low += k * band; data[start + i] += band / q * 2.2 * (i < up ? g * i / up : g * (SILENT / g) ** ((i - up) / (n - up))); }
      return b;
    },
    /** Rounds off the top, presses a little harder (small speakers need the overtones) and sets the loudness. */
    finish({ level, press = 1.6, ceiling = 2200 }) {
      const a = 1 - Math.exp(-TAU * ceiling / RATE); let peak = 0, one = 0, two = 0;
      for (const v of data) peak = Math.max(peak, Math.abs(v));
      const scale = press / (peak || 1), top = Math.tanh(press), end = Math.min(data.length, Math.round(.03 * RATE)); peak = 0;
      for (let i = 0; i < data.length; i++) { one += a * (Math.tanh(data[i] * scale) / top - one); two += a * (one - two); data[i] = two * Math.min(1, (data.length - i) / end); peak = Math.max(peak, Math.abs(data[i])); }
      for (let i = 0; i < data.length; i++) data[i] *= level / (peak || 1);
      return data;
    }
  };
  return b;
}
