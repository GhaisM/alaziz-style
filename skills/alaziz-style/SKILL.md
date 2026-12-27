---
name: alaziz-style
description: >-
  Restyles websites, apps, dashboards, shops, portfolios and games so they feel exclusive, expensive and calm,
  with real materials (marble, silk, layered stone, gold, geometric arabesque), pictures that carry a hidden
  meaning, heavy unhurried motion and, on request, deep sounds. Includes ready Blender recipes, a tool that
  shows several proposals side by side on the real page, a page checker, and how to write an Arabic edition. Use it whenever someone says alaziz
  style, or wants a page to look luxurious, exclusive, premium, fancy, elegant, high-end or less childish,
  cheap, boring, generic or AI-made, also in other languages (Norwegian: eksklusivt, fancy, dyrt, luksus,
  stilrent, "gjør den finere", "ser barnslig ut"), even if they only ask for a nicer background, button, card,
  icon, font or sound, or for an Arabic edition of such a page. Not for plain bug fixes or for work where the look should stay as it is.
---

# alaziz-style

One strong, expensive element is allowed to shine. Everything else is calm. Reading and using the page always wins over decoration. Answer in the user's language.

## Before anything else: how strong?

If the user has not said it, ask first, in one short question. The three strengths give very different results, and a wrong guess wastes everyone's time.

| Strength | What it is | Fits |
|---|---|---|
| **quiet** | Order, space, fine type, hairlines. No textures; at most one light picture (`relief`, a thin drawing) | Clinics, companies, dashboards, public services |
| **clear** | One real material in one place, metal buttons, a picture with meaning | Restaurants, shops, hotels, portfolios, launches |
| **full** | A whole room of materials, frames, plaques, an entrance | Games, events, private clubs, luxury brands |

If nobody can answer (an automated run, or the user said so), choose the strength from the table, and later your own recommended proposal; say what you chose and go on.

## The way of working

1. **See.** `look.mjs sheet <page> --look none --out before.png` and look at it. Read only the files that decide the look. Find the one or two places where a visitor's eye should land; that is where the expensive element goes.
2. **Propose, before changing the project.** Make 3–4 proposals that differ in *idea* (material, colour, picture), not just in shade. The user's own idea comes first if there is one, then yours. For each: a folder with `look.css` and draft pictures (`--draft`). Put them on one sheet, show it, name each in a few words, recommend one, and wait for the choice. For something small (one icon, one button) a sheet with `--clip` is enough. If the markup itself is poor (emoji in the HTML, old CSS that fights every look), clean a draft copy of the page first and lay the looks on that.
3. **Build** only what was chosen, inside the project's own structure and naming. Final renders replace drafts. Behaviour, texts, links and rules stay as they were unless the user asks.
4. **Check.** `look.mjs check <page>`; mend every FIX, judge every LOOK. `look.mjs same <old> <new>` with a `--do` for each thing a visitor does proves that words, links and behaviour are unchanged. Run the project's tests. Then one sheet of the result, desktop and phone, and look at it critically: what is the cheapest-looking thing left? Mend that.
5. **Show, then ask before publishing.** Nothing goes live, is pushed or is posted without a clear yes.

The user's comments are about a feeling, so find the cause behind them: "childish" is usually bright colour, thick outlines, bouncing or emoji; "messy" is too many edges; "flat" is missing light and shadow; "too much" means remove, not shrink. Change only what was pointed at, plus the same fault elsewhere.

## Two languages: theirs, and Arabic

This style recommends that a site speaks two languages: first the user's own, and second always Arabic. **Recommend it, once, in one sentence**, when you show the proposals or the finished page, for instance: "I would give this a second language, Arabic; say the word and I will show you the names first." Do not make any of it before the user says yes: no texts, no switch, no fonts, no `dir`. A site that already is in Arabic, or has it, needs no recommendation, and a no is not asked again.

After a yes, read `references/arabic.md` before writing a single word: how texts are translated, the tone, digits 0–9, what turns and what does not, the letters.

**Translate indirectly, always, into any language:** say what the thing does or shows, in the word a native host would choose. Never the original's words carried over, never a loanword, never the sound of a name, and never a word so rare that it needs explaining. Only names of real places stay close to what the name itself means.

## Rules that hold every time

- **Less is more.** Every sign, line and word must earn its place. When in doubt, remove. No `+`, `=`, stars, badges or labels that only decorate.
- **Real or nothing.** A material has uneven grain, light from one side and a shadow. If it would look printed on, use a plain surface instead.
- **Words stand straight on the picture**, in a soft pool of shade (`.az-calm`), or the picture itself is dark and quiet there (`--calm`). No light or solid boxes over pictures.
- **No brown.** Not light, not dark, not wood or leather panelling. Use deep emerald, plum, lapis, oxblood, graphite, ivory or pearl. Gold only as thin lines, edges and small parts.
- **Never draw a face**, on anything: people, animals, statues, moons, masks. Figures without features are fine (a hand, a silhouette, distant birds). Check mirrored patterns too; they easily look back at you. The user's own photos of real people are fine.
- **Never Christian symbols or church ornament**: no crosses, angels, church windows, medieval tracery. When a pattern is needed, the first choice is geometric arabesque.
- **Hidden meaning stays hidden.** Pictures say something true about the place, open to more than one reading. Each picture belongs to this place only; a pretty pattern that could hang anywhere is not finished. Never explain it on the page, in alt texts or captions; tell the user only if they ask.
- **What belongs together looks alike.** Related things share a material or a pattern, and each has its own motif.
- **Gold on gold disappears.** Whatever has several colours (pieces, badges, states) is tried in *every* colour on *every* ground it can stand on. If one is lost, move it out in front of a dark ground and make it larger; do not put a box behind it.
- **A touch adds light, it never takes anything away.** Hover and press may warm, lift or brighten. The picture, the frame and the size stay (write `background-color` or `filter`, not `background`, which wipes the picture).
- **Nothing floats.** Things in one picture stand on the same ground, with the same light and a shadow where they touch.
- **Nothing toy-like**: no emoji as icons, no confetti, no bouncing, no neon, no glass blur everywhere, no purple-to-blue gradient.
- **Sound only when asked for** on ordinary sites (you may suggest it once). In games and apps: deep, heavy materials, never a bright ping. Always a switch.
- Pictures come from Blender, code or the user. AI-generated pictures only if the user asks.

## Tools (run them, do not read them)

`S` is this skill's `scripts` folder. Each explains itself when run without arguments.

```bash
bash S/render.sh "silk --out look-a/hero.webp --size 1600x900 --calm .3,.5,.4,.3 --draft" "lattice --out …"   # Blender: materials, own motifs, frames, lettering
node S/look.mjs sheet index.html --look none --look look-a --look look-b --name Before --name Silk --name Lapis --out sheet.png   # also --size 1440x900 --size 390x844, --full, --clip, --do
node S/look.mjs check index.html                                    # contrast, overflow, light boxes, brown, tap targets, errors
node S/look.mjs same old/index.html index.html --do "document.querySelector('form button').click()"
node S/look.mjs letters "الجمر" --out letters.png                    # joined Arabic letters, for render.sh "chisel --mask letters.png"
node S/look.mjs paint marble --out look-a/hero.webp --size 1600x900 # when Blender is missing
node S/sound.mjs measure sounds/                                    # is any sound too bright?
```

`render.sh` answers `NO_BLENDER` if it is missing. Then say in one sentence what Blender would add (truer light, threads, gems, lettering; free, blender.org), offer it, and carry on with `paint`; never wait for it and never install it without a yes.

`assets/alaziz.css` holds the palettes, type and parts in all three strengths. Copy it and `assets/fonts` into the project if the site has no design system; otherwise take only the values into the site's own variables. Delete what the site does not use. Use:
`<html data-alaziz="clear" data-palette="emerald">` (also plum, lapis, oxblood, graphite, ivory, pearl) · the owner's own colour: `--brand`, `--on-brand` · variables `--bg --surface --raised --ink --soft --metal --accent --title --name --text --step-0…3 --gap --room --hairline --lift --pace --settle` · classes `.az-btn` (`.line`, `.plate`) `.az-bar` (header) `.az-split` (heading beside content) `.az-list` (name, figure, text) `.az-card` `.az-form` `.az-field` (a label with its field) `.az-rule` `.az-title` (engraved capitals, 1–3 words) `.az-number` `.az-soft` `.az-material` `.az-calm` (`--shade`) `.az-frame`. Pictures are set beside them as `background-image` (`border-image-source` on the frame), never through a variable.

## Read only what the job needs

| File in `references/` | When |
|---|---|
| `philosophy.md` | Making pictures with meaning, choosing a direction, or when feedback is about a feeling |
| `sites.md` | Any whole page: what each strength means for this kind of site |
| `materials.md` | Choosing material, colour, pattern, type; recipes in CSS |
| `render.md` | Blender beyond the example above: own motifs, logos, speed, new recipes |
| `motion-sound.md` | Animations, entrances, number reels, sounds, ElevenLabs |
| `arabic.md` | Only after a yes to Arabic, or when asked about it |

## Spend few tokens, lose no quality

The quality comes from the renders and from looking once, carefully; not from many rounds. So: one sheet instead of several screenshots; drafts until the choice is made, final size only for the chosen one; several pictures in one `render.sh` call; `--clip` when only one part changed; let `check` find faults instead of hunting for them by eye; never print `alaziz.css` or a script to the screen: what they can do is written here, in `render.md` and in their own help. Do not skip the last critical look: it is the cheapest quality there is.
