# What the style means for each kind of site

Pick the row, then the strength. The texts, links and behaviour of the site stay. "The one thing" is where the expensive element goes; the rest is order, type and space.

| Site | The one thing | Quiet | Clear | Full |
|---|---|---|---|---|
| Restaurant, café | The first view, or the menu's title | Ivory or graphite, menu as a fine list with aligned prices | Dark stone or silk behind the name; menu calm on plain ground | Entrance that opens, menu on a framed sheet, plaque for booking |
| Clinic, therapist | The booking button | Pearl, much air, hairlines, staff photos in the same light, and one light picture of what is done here (`relief`) | The same on stone or dark ground, larger | Rarely right; suggest clear |
| Shop | The product photo | Neutral ground, small type, prices in `--name` figures | One material for the season's collection | Each collection its own stone; products lie on it with a real shadow |
| Hotel, property | The first photo | Large photo, one line of text | Arched or cut opening around the photo, metal line | Gate that opens, rooms as a family of stones |
| Law, finance, consulting | The heading | Graphite or lapis, very strict grid | One inlaid motif on stone in the first view | Suggest clear |
| Dashboard, internal tool | The one number that matters | Graphite or pearl; colour only for state; figures tabular | Metal edge on the main figure, engraved section titles | Not on data; frame the shell, keep tables plain |
| Portfolio | The work itself | Work on empty ground, name in good type | One gem or thread that follows the pages | Each project a cabinet with its own material |
| School, course | "Start" | Clear steps, one accent | Doors or arches as chapters | A path of rooms for children is a toy; for adults use a library of stones |
| Event, launch | Date and place | One line, one button | Name chiselled in metal over dark silk | Doors, sound if asked, a countdown in number reels |
| Game, app | The table or main stage | Same rules, calm surface | Pieces and buttons in metal | Everything is a thing in a room: table, plaques, cards, reels, deep sound |

## Order of work on a page

1. **Type and space first.** Two families, clear steps in size, lines of 45–70 characters, more space above a heading than below it. Many pages are half finished here.
2. **Colour.** One deep ground, one surface, ink, soft ink, metal. Take the ground from the business (its food, its street, its product) rather than from habit. A brand colour the user owns is kept and deepened, never swapped out.
3. **The one thing.** Material, picture or lettering, in final quality.
4. **Buttons, fields, cards.** Same edge, same light, same height.
5. **Details.** Icons in one line weight, drawn simply; aligned figures; empty states, errors, loading and 404 in the same voice.

## Layout habits

- Avoid the page every generator makes: centred heading, two buttons, three equal cards, big gradient. Let one side be heavier, let the picture run off the edge, let one section be nearly empty.
- Different sizes for different importance. Three equal cards say that nothing matters.
- Line up on few edges. Everything else is allowed to be free.
- On a phone: the one thing in the first view, the main action within reach of the thumb, 46 px or more to tap, nothing wider than the screen.
- Do not turn every list into cards. A fine list with hairlines is calmer and looks more expensive.

## Keep in the site

Contrast 4.5:1 for text (3:1 for large), visible focus ring, `alt` that says what is seen, real `<button>` and `<a>`, reduced motion respected, pictures as WebP under about 200 kB with width and height set, the first picture preloaded (with separate phone and desktop pictures, one preload each, with the same `media` as in the CSS) and the rest `loading="lazy"`. Keep frameworks and class names; do not add a library for the look.

## Two languages

The style recommends a second edition in Arabic, in one sentence, and makes it only after a yes (`arabic.md`). Building with `margin-inline`, `inset-inline-start` and `text-align: start` from the first day costs nothing and leaves the door open.

## Photos the user already has

Real photos beat made ones when they show the actual place or people. Bring them into one family: same darkness, same warmth, same crop. In CSS a shared treatment is enough: `filter: saturate(.85) contrast(1.05) brightness(.92)` and a gradient from `--bg` where words stand. Never change people's faces or bodies.
