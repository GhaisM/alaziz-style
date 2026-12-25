# Rendering: true materials, fast

`render.sh` starts Blender Cycles in the background, renders every quoted job in one process and prints one line per picture. `render.sh help` lists recipes, default colours and options. You need this file for the calm area, own motifs, speed and new recipes.

## Options that decide the result

- `--size WxH` in the pixels it will be shown at, times 1.5 for a full-width first view (1920x1080 is enough), times 2 for small parts. Bigger only costs time and weight.
- `--colors a,b,c` in the order the recipe names them. Leave out the last ones to keep the defaults.
- `--calm x,y,w,h` where words will stand, as fractions from the top left: middle point, then size. The material becomes quieter and darker there, so no box is needed. `--quiet 0-1` says how much (default .6).
- `--seed n` another piece of the same material. Try three seeds as drafts rather than tuning one.
- `--scale` finer (above 1) or larger (below 1). Larger looks more expensive on a first view. `--line` thinner or thicker metal.
- `--exposure` in steps of light, `--vignette 0-1` darker towards the edges.
- `plate`, `frame`, `chisel` and `gem` have a transparent background; the page supplies the shadow with `filter: drop-shadow()`.

## Own motifs and logos

A picture with meaning is drawn as a simple SVG (write the curves with a few lines of code when they follow a movement or a number) and becomes a thing:

```bash
bash S/render.sh "inlay --svg motif.svg --out hero.webp --size 1600x900 --colors #071f19,#e8c988"   # strokes: gold wire. closed shapes with a fill: enamel in that colour, edged with gold
bash S/render.sh "relief --svg motif.svg --out hero.webp --size 1600x900 --colors #e3e6e8,#fbfbfa,#1f4a78"  # strokes: smooth rods on matt plaster, true shadows. For light, calm pages. An element with id="accent…" gets the third colour
bash S/render.sh "chisel --svg logo.svg --out logo.webp --size 900"                                  # filled shapes: cut metal
bash S/render.sh "chisel --text NOORA --font brand.ttf --out name.webp --size 1200 --colors #e8c988"
node S/look.mjs letters "نورة" --out letters.png && bash S/render.sh "chisel --mask letters.png --out name-ar.webp --size 1200"   # Arabic: the browser joins the letters, Blender cuts them
```

Draw with a `viewBox` in the picture's own proportions, one line weight, few and long lines, large empty parts, and something that runs off the edge. Use plain `path`, `circle`, `rect`, `line`; no text, gradients, masks or `<use>`. Lettering keeps the real words in the HTML (`<h1>` with the picture as `background`, or `alt`).

## Fast without losing quality

These are built in, and measured: `render.sh verify "<job>"` renders a part at full size with the normal settings and again with 512 samples on every pixel, and says how far apart they are. All recipes differ by about 1–4 steps of 255 on average, which the eye cannot tell apart; `gem` is the hardest, and gets the most samples.

| What | Why it is safe | Measured |
|---|---|---|
| Few samples + denoising with colour and normal as guides | Plain surfaces are finished at 24 samples; threads need 160, gems 256 | marble 0.4 s against 7.1 s, stone 0.5 / 8.7, velvet 1.1 / 12.8, clockwork 1.5 / 12.4, threads 1.8 / 11.1 (same part, same machine) |
| Adaptive sampling (threshold .02) | Finished pixels stop, difficult ones go on | included above |
| Material as height, colour and metal maps, not as geometry | From above, the light cannot tell the difference | scene ready in 0–1.5 s |
| Drafts at half size and 24 samples | Colour and shape are judged, not grain | 1–5 s each |
| Several jobs in one call | Start-up is paid once | 40 s against 72 s for three pictures started one by one |
| Two or three processes at once with `THREADS=` a share of the cores each | Same picture, but only about 10 % faster in total | for many small pictures |
| Processor or graphics card chosen by itself | Built-in graphics gave no gain on plain materials; a separate card is chosen when there is one | not measured with a separate card |

On a 16-thread laptop without a graphics card a 1600x900 final took about 5 s (marble, stone), 8–12 s (silk, velvet, lattice), up to 30 s (threads). Plates, frames and lettering take 1–2 s.

Never do these to save time: fewer samples without denoising, denoising without guides, scaling a small render up, or saving below WebP quality 75 on smooth dark surfaces (it gives bands).

Long lists: run them in the background and go on with the page meanwhile.

## A painting that lives

When the user wants a painted scene, or has one (their own, or made with AI at their wish), do not paint it again: cut it into layers by distance (sky, hills, houses, bridge, water, tree), set them in true depth in Blender, and move only what moves in life: water, smoke, leaves, a lit window, slowly. Eight seconds that end where they began, 24 frames a second, H.264, silent, under about 3 MB; the still picture is the first frame and stands there at once. Reduced motion and slow lines keep the still one. One upright edition for phones, cropped so that the important things are seen. iPhones only play a film from a server that answers requests for parts of a file (`206`). Look for rings in windows that turn into eyes, and for letters that are not letters, and mend them.

## A new recipe

If the place deals in something no recipe has (fire, water, a loom), make it: one well-made picture of the right thing is worth more than any ready material. Put it in a file of your own and pass it with `--recipes`; the skill stays unchanged and nothing in `studio.py` has to be read:

```python
# hearth.py  →  bash S/render.sh "coals --recipes hearth.py --out hero.webp --size 1600x900 --colors #3a0c17,#e8b36a --draft"
@recipe('#12080a,#d8bd84', 'glowing coals in an eight-pointed star')
def coals():
    c = S.colors; X, Y = grid()                                  # position of every point; the picture is 10 wide, S.H high
    ground = material(Base_Color=c[0], Roughness=.7)             # any input of Blender's Principled shader, with _ for space
    sheet(height(ground, .5 + .1 * rough(1.2, 3), .4, .05))      # full surface with an uneven relief: (array, strength, distance)
    size = np.minimum(np.maximum(abs(X), abs(Y)), (abs(X) + abs(Y)) / math.sqrt(2)); star = step(1.36, 1.33, size)   # two squares make the star
    lumps = rough(1.4, 7, low=7); heat = np.clip(.38 - .4 * lumps, 0, 1) ** 2 * star       # numpy arrays 0–1 steer colour, metal, roughness, light
    coal = material(Base_Color='#050303', Roughness=.9, Emission_Strength=1.5); height(coal, .5 + .16 * lumps, .8, .12)
    layer(coal, np.stack([heat, heat ** 1.9 * .34, heat ** 3 * .05], -1), 'Emission Color'); layer(coal, star, 'Alpha'); sheet(coal, .02)
    wire([[(q * math.cos(TAU * i / 8 + t), q * math.sin(TAU * i / 8 + t), .05) for i in range(8) for q, t in ((1.35 * math.sqrt(2), 0), (1.35 * 1.0824, TAU / 16))]], metal(c[1], .2), .03, True)
    wire([[(math.cos(TAU * i / 34) * 2.6, math.sin(TAU * i / 34) * 2.6, .1), (math.cos(TAU * (i + 13) / 34) * 2.6, math.sin(TAU * (i + 13) / 34) * 2.6, .1)] for i in range(34)], metal(c[1], .2), .008)
    for i in range(34): turned([(.05, 0), (.05, .1), (.03, .14)], metal(c[1], .2), (math.cos(TAU * i / 34) * 2.6, math.sin(TAU * i / 34) * 2.6, 0), 32)
    salon(.8)                                                    # standard light, here a little lower; add light(at, w, h, power, colour, to)
```

More to build with: `soft(waves, seed, stretch, angle)` smooth fields and `rough(beta, seed)` cloudy ones (both around 0, spread 1) · `shift(a, dx, dy)` bends a field · `step(from, to, x)` soft edge · `rgb('#…')` colour as numbers · `mesh(points, faces, m, at, smooth=30)` · `turned([(radius, z), …], m, at)` anything round · `wire([[(x, y, z), …], …], m, thickness, closed)` · `room(colour, strength)` light from everywhere · `calm_mask(X, Y)` 1 where words stand · `S.a.line`, `S.scale`, `S.seed` the user's options · `S.exposure = -.3`. Render as `--draft` until it is right.

**At eye level.** What people want to touch or eat is better photographed than seen from above: `view(at, to, lens, blur, focus)` puts the camera low with a soft background, `table(colour)` lays a polished stone top, `sparks(count, (x0, x1, y0, y1, z0, z1), colour)` hangs lamps far behind, `dish(at, r, colour, glow)` sets down a bowl of light (y goes away from the camera, z is up). `evening` is ready to use. For the owner's own things: `table('#0b0d10'); …mesh, turned, wire…; sparks(70, (-9, 9, 13, 24, .6, 4.2), '#ffb35c'); view((-.5, -9, 1.45), (0, 0, .8), 58, 2.6)`. Keep things few, heavy and cropped by the edge, and cool the darkness, so that warm light does not turn the whole picture brown.

Otherwise the camera looks straight down; light comes from the upper left; darkness is neutral, not warm. On red grounds keep the green value very low (`#3a0c17`, not `#351019`), or warm light turns them brown.

What makes a material look real: unevenness in more than one size, edges with a small bevel that catch light, one soft key light and one narrow edge light, contact shadows, and slightly different roughness across the surface. What makes it look fake: perfect repetition, a glow without a source, pure black or white, and everything equally sharp.

## Without Blender

`look.mjs paint marble|stone|silk|metal` uses the graphics chip through the installed browser, in about a second, with the same options (`--colors --seed --scale --calm`). It is good for grounds and cards. For lettering use engraved text in CSS (`materials.md`), for frames a metal border, and leave gems and threads out rather than faking them.
