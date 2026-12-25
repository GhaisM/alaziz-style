# Motion and sound

## Motion: heavy things

Everything moves as if it had weight. It starts a little late, travels calmly and lands softly. It never bounces, spins for fun or hovers.

- Curves: `cubic-bezier(.22,.8,.25,1)` to land, `cubic-bezier(.5,0,.2,1)` to travel. Small answers .12–.2 s, panels .3–.45 s, an entrance up to 1.6 s and only once per visit.
- Move `transform` and `opacity` only. Let light follow: a shadow that shortens as a thing lands says more than a larger jump.
- Hover: a calm, warm light from within, or one gleam along the edge. The shape, the size and the picture stay as they are.
- One moving thing at a time. The eye follows it from where it was to where it will be; then the number changes.
- Feedback within 100 ms, even when the full movement takes longer.
- Never hide content until a script has run, never take over scrolling, never make anybody wait for an effect. A click during an animation finishes it.
- `prefers-reduced-motion`: the same change, at once.

By strength: **quiet**, only answers to touch. **Clear**, also panels, and one slow movement of light over the material. **Full**, also an entrance, objects that travel, and number reels.

Ideas that fit: doors or cloth that part; a bolt drawn before a panel opens; light that sweeps once over a chiselled name; a seal pressed down on confirmation; a card turned over with its thickness showing; an arch that grows lighter as one passes. Number reels: each figure is a cylinder behind one shared window; the cylinders stop one after another, .25 s apart, with a firm stop. No plus, no equals sign, no sum beside it if the figure is told elsewhere.

## Sound: deep and expensive

Only when asked for on ordinary sites. In games and apps it belongs, with a switch that is remembered. Everything comes from heavy things meeting soft things: oak, leather, silk, stone, thick crystal, gold bars, iron bolts, a padded door. Never instruments (drums, gongs, bowls, bells, chords), coins that tinkle, beeps, whooshes from films, or anything that resembles a system sound. Mechanical things are welcome: a lock, a bolt, a watch movement.

Ready to use, no files to load: copy `assets/sound/` into the project.

```js
import { createSound } from './sound/sound.js';
const sound = createSound({ enabled: localStorage.sound !== 'off', volume: .6 });
button.addEventListener('click', () => sound.play('press'));
```

Names: `press toggle select error` · `step arrive tick stop` (`{nr: 0…}` changes the tone per reel) · `open close page` · `add remove coin gain pay build` · `seal notice knock warning success triumph door`. Change or add in the `SOUNDS` list: a sound is a few strikes, for example `b.strike('oak', { f: 117, contact: .005 }).strike('leather', { f: 82, g: .7 })`.

What the ear told us:
- **Depth lies in the contact, not only in the pitch.** A soft, slow contact cannot wake the high tones. Lowest tones 75–210 Hz. Below 65 Hz nothing is heard on a phone, so keep overtones between 150 and 600 Hz.
- **Variation.** Sounds that are all deep in the same way become one sound. Let neighbours differ in material, in rhythm (one, two, uneven three) and in length.
- **The best loved is the smallest**: a weighted foot on felt, one per step, and a slightly deeper one on arrival.
- A short dark room around it all, about .3 of the level. No long tails.
- Level by importance: touch .2, events .5, big moments .8. Never the same sound more than about eight times a second.

Measure everything with `node S/sound.mjs measure <files>`: it says TOO BRIGHT, too deep for phones, clips, or ok. `deepen in.mp3 out.mp3` makes a recorded sound heavier; a thin, pure ping cannot be saved, so make another.

## Recorded sound from ElevenLabs

Use it when a connector or tool for ElevenLabs is present in the session, or the user asks. Otherwise the built-in sounds are used, and you may mention the possibility once. Never ask for, type or store the user's key.

The facts as of December 2026; look in the documentation if anything refuses (https://elevenlabs.io/docs/overview/capabilities/sound-effects, https://elevenlabs.io/docs/eleven-creative/mcp): text to sound effects, 0.5–30 seconds, `prompt_influence` 0–1 (default .3), `loop` for ambience. The connector from Claude's directory covers sound effects. The free plan asks for credit to elevenlabs.io and has limits for commercial use; say that before the user publishes.

Describe the material, the contact, the distance and the room, then what it must not be. `prompt_influence` .6–.75, shortest possible length, 2–3 variants, one sound per prompt:

| Use | Prompt |
|---|---|
| Press | Thumb pressing a thick leather-covered button set in solid oak, one soft low thud, very close, dry quiet room, no click, no high frequencies |
| Confirm, seal | Heavy brass seal pressed slowly into wax on a leather desk top, deep muffled thump with a short warm low resonance, close, no ringing |
| Value | Two solid gold bars laid gently on thick felt, dense low metallic knock, very short decay, not coins, not bright |
| Open | Heavy velvet curtain drawn aside, slow, soft and low, ending in a padded stop, large carpeted room |
| Door | Massive padded door with a well-oiled iron bolt, bolt slides, door swings slowly, low air movement, deep soft close |
| Notice | Two smooth river stones set down on a marble slab, one after the other, low and calm, close, dry stone room, no ringing |
| A great moment | A huge stone door rolls aside and comes to rest, deep rumble, one soft final thud, large marble hall, no music, no drums |
| Water, nature | A slow drop into a deep stone basin, dark and round, short, close, no splash |
| Step | Small weighted stone figure set down on thick felt, one tiny deep tap, extremely close and dry |
| Ambience | Very quiet marble courtyard at night, distant slow water, no birds, no music, seamless |

Then measure, deepen what is too bright, convert to mono at about 96 kbit/s, and load them under the same names: `await sound.use({ seal: '/sound/seal.mp3' })`. A file that is missing falls back to the built-in sound.
