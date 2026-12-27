# alaziz-style

A skill for Claude that makes websites, apps and games feel exclusive, expensive and calm.

> One strong, expensive element is allowed to shine. Everything else is calm. Materials look real. Pictures carry a meaning that each person reads in their own way, and it is never explained.

![The entrance of a board game, before and after](docs/before-after-entrance.webp)
![The board itself, before and after](docs/before-after-game.webp)

*Sarpspoly, the online board game this style grew out of. Left: the first version. Right: today. The same town, the same squares and the same prices. The game is in Norwegian; its text is translated for these pictures.*

## What it does

- **Asks how strong you want it**: quiet (a clinic, a company), clear (a restaurant, a shop) or full (a game, an event).
- **Shows 3–4 proposals side by side** on your real page before anything is changed. Your own idea comes first.
- **Makes real materials**: marble, silk, layered stone, velvet, gold threads, geometric arabesque, watch movements, gems, evening tables, plaques, frames and chiselled lettering, with one short command each.
- **Turns your own drawings and logos into things**: gold laid into stone, a relief in plaster, cut metal.
- **Checks the page**: contrast (also on pictures), overflow, tap targets, light boxes, missing pictures, on desktop and phone, and proves that words, links and behaviour are the same as before.
- **Makes deep sounds** when asked: oak, leather, stone, gold and iron. Never an instrument, never a bright ping.
- **Recommends two languages**: yours first, and Arabic second. It only recommends it, in one sentence; nothing is made before you say yes.

It never draws faces, never uses Christian symbols, and never publishes anything without asking you.

![Some of the materials](docs/materials.webp)

## Arabic, thought out and not carried over

![The same game in Arabic](docs/arabic.webp)

When you say yes, the skill knows how: names are translated by what they mean and never by how they sound (Kulåsgata, the street of the hill, becomes شارع الربوة), everything else says what the thing does and not what the words were ("Roll the numbers" becomes لفّ العجلتين, spin the two wheels), without loanwords, the tone is that of a host, digits stay 0–9, real prices stay real, the page turns while boards, maps and photos do not, and a name can be chiselled in gold in Kufic letters. You see a table of names first and change what you like.

## Install

**Claude Code**

```
/plugin marketplace add OWNER/alaziz-style
/plugin install alaziz-style@alaziz-style
```

`OWNER` is the account name in the address of this page.

You can also copy the folder `skills/alaziz-style` to `~/.claude/skills/` (Windows: `C:\Users\<you>\.claude\skills\`).

**Claude app or claude.ai**: download `alaziz-style.skill` under Releases and upload it where you manage your skills. Rendering needs a computer with the tools below, so there you get the principles, colours, type and CSS.

## Use

Say it in your own words, in any language:

- "Make this page alaziz style, strength: clear"
- "The buttons look childish, make them expensive"
- "Give each service its own background, so that one can feel they belong together"
- "Gjør siden eksklusiv, men rolig"
- "Yes, make the Arabic edition too"

## What it uses

| | Needed for | Without it |
|---|---|---|
| Node.js 22 or newer and Chrome, Edge, Brave or Chromium | Proposals side by side, page check, painted materials, sound check | Claude works from the principles and the CSS alone |
| [Blender](https://www.blender.org/download/) (free; made and tested with 5.3) | The best materials, threads, gems, frames, lettering | Marble, stone, silk and brushed metal are painted by the graphics chip instead |
| bash (on Windows: Git Bash, which comes with Git) | Starting Blender | See above |
| ffmpeg | Measuring mp3 and other recorded sounds | The built-in sounds need nothing |
| ElevenLabs | Only if you want recorded sounds | The built-in sounds are used |

## Fast and light

A full-width picture takes about 5–12 seconds on an ordinary laptop, up to 30 for gold threads, and drafts take a few seconds. `render.sh verify "<job>"` measures the difference from a slow reference picture, so speed never costs quality unseen. Claude reads one short file to begin with and opens the others only when they are needed; the scripts are run, not read.

Tried on two ordinary websites (a restaurant and a clinic), the same request with and without the skill, one run each:

| | With | Without |
|---|---|---|
| Requirements met | 18 of 18 | 17 of 18 |
| Tokens on average | 140,000 | 158,000 |
| Time on average | 7 minutes | 17 minutes |

The requirement missed without the skill is "no brown", which is a rule of this style and not a fault in itself. One run each is a small test, so take the numbers as a hint. They are from before the last changes: afterwards the instructions were shortened, and that version has not been through the same test. The clinic made *without* the skill had the more inventive picture; the recipes `relief` and `evening` and the rule that a picture must belong to one place only were added because of that. Version 1.1 (Arabic, new sounds, more lessons) was tried by hand on a restaurant page and with the tools' own checks, not with new independent runs. Version 1.2 (translating indirectly) builds on one owner's corrections of a whole game and has not been run as a test; the cases are in `evals/`.

## What is inside

```
skills/alaziz-style/
  SKILL.md                 the way of working and the rules
  references/              philosophy · sites · materials · render · motion and sound · Arabic
  scripts/                 render.sh + studio.py (Blender) · look.mjs (proposals, checks, joined letters) · sound.mjs
  assets/                  alaziz.css (three strengths, seven palettes) · fonts · sound engine
docs/demo/index.html       all the parts on one page
```

## Licence

MIT, © Alaziz-Style. The bundled fonts Cinzel, Fraunces, EB Garamond, Reem Kufi, El Messiri and Amiri are under the SIL Open Font License.
