# Materials, colour, pattern and type

## Which material says what

| Material | Feels like | Good for | Take care |
|---|---|---|---|
| `silk` | Soft, evening, close | First views, invitations | One fold direction; darker where words stand |
| `stone` | Old, patient, rich | Collections, families of cards | Rings are busy: use `--scale .6`, `--calm` |
| `marble` | Cool, exact | Finance, headers, tables | Few veins; no blots |
| `velvet` | Private, warm, heavy | Doors, entrances | Never behind text |
| `threads` | Hand work, connection | Around a number, a name, a ring | Ends must leave the picture |
| `lattice` | Order, shade, palace | Pattern, borders, dividers | Small area or strong `--calm` |
| `clockwork` | Precision, time | One detail, never the whole page | Keep it in the dark |
| `inlay` | A story in stone | Pictures with meaning, dark pages | One line weight |
| `relief` | Light, air, honesty | Pictures with meaning, light and quiet pages | Few rods, one in colour |
| `evening` | Warmth, waiting, tonight | First views: food, hotels, events | Words on the dark side; no brown in the ground |
| `gem` | The rare one | One mark: the chosen, the best | One per view |
| `plate`, `frame`, `chisel` | Authority | Buttons, windows, names | Full strength, or one place at clear |

One or two materials per page. The same light everywhere: soft from the upper left, a thin edge from the right.

**One stone, many places.** Give a gem that people choose the same look small and large, each colour its own cut, standing free. A panel for choosing it is a small hall in the same marble as the page, with the stone on a turning table.

**On a surface for work or play the stone rules.** A motif is laid into it as thin gold, with colour only in the few things that carry the meaning. More picture is not more expensive.

## Colour

Large areas are dark and nearly neutral (or, on ivory and pearl, light and nearly neutral). The rich colour appears where light hits. Metal is under 5 % of the view. Colours that work with the recipes, dark, middle, light:

| | stone `--colors` | silk | goes with |
|---|---|---|---|
| Malachite | `#03261c,#0b6b4b,#4fb58c` | `#0c4a38` | emerald |
| Amethyst | `#0d0418,#34105a,#6f3da2` | `#4a1f5e` | plum |
| Lapis | `#050d24,#12306e,#3f6fc0` | `#16325f` | lapis |
| Garnet | `#1a0408,#5c0f1f,#a83446` | `#5c1524` | oxblood |
| Onyx | `#08090b,#1c1f24,#4a5058` | `#2a2d33` | graphite |
| Pearl | `#b9bec2,#dfe2e4,#f8f9f9` | `#c9ced2` | ivory, pearl |

Metals: gold `#e8c988`, pure 24-carat gold `#ffcb70` (names, one small treasure), pale gold `#f2dfb4`, platinum `#d5d9dc`, rose gold `#e2b39a`. One metal per page. Warm light on dark neutral grounds turns brown on screen: cool the ground slightly (`#0a0f10` rather than `#120d08`).

Colour for state (error, success) stays muted and always comes with a word or a shape.

## Pattern

Geometric arabesque: stars of 8 or 12 points, woven bands, spirals of leaves, tile fields as in Granada. Inspiration, not copy: simple, large, calm, one level of detail. `render.sh lattice` makes the woven star field. In CSS a border or divider may carry it as a small SVG in one thin line.

- Small and dense looks more expensive than large. When a pattern feels wrong, first make it half as big. For empty surfaces a micro ornament of 20–24 px (a star net, a fine tendril) at 4–8 % strength: found from close by, never noticed from afar. Tendrils, star nets and spirals, not pyramids or plain checks.
- A pattern never competes with words. Let it fade out towards the text (`--calm x,y,w,h`), or keep it to an edge.
- Not: church windows, fleur-de-lis, coats of arms, baroque scrolls, playing-card ornament.
- Mirrored organic patterns grow eyes and faces. Turn or shift instead of mirroring. A round glowing thing with a dark rim, and rings in stone, also look like eyes: use a star or an eight-sided shape, or another `--seed`.

## Type

Names and headings have character, text is quiet, figures are strong. Bundled under the Open Font License: **Cinzel** (titles, names; short words only), **Fraunces** (headings, figures, buttons), **EB Garamond** (text). They cover western European letters, including æ ø å; for Arabic there are three partners in the same folder (Reem Kufi, El Messiri, Amiri; see `arabic.md`), for others check first.

- A site that already has a good typeface keeps it, above all at quiet strength and in dashboards. Change sizes, weight and space instead.
- At most three families. Capitals only for short titles, with a little extra spacing. Text never under 13 px, body 17–19 px.
- Fancy must still be easy to read: no script faces, no hairline weights on dark, no gold text in long lines.

## In CSS, without a picture

Metal line: `background:linear-gradient(90deg,var(--metal),transparent)`, 1 px high. Metal edge: `border:1px solid var(--hairline)` plus `outline` 8 px inside.
Metal surface: three close tones, light at the top edge, dark hairline below; never a rainbow from white to brown.
Stone-like depth: two large radial gradients in neighbouring tones over `--bg`, 6–10 % apart, plus a dark vignette.
Pressed into the surface: `box-shadow: 0 1px 0 #fff1, 0 2px 6px #0008 inset`. Resting on it: one short dark shadow and one long soft one.
Engraved letters: `text-shadow: 0 1px 0 #ffffff26, 0 -1px 0 #0009` on a middle tone.
Icons: one drawn set, 1.5 px line, round ends, metal or ink; no emoji, no mixed sets, no filled clip-art.
