"""alaziz-style studio: expensive materials in Blender Cycles. Started by render.sh; `render.sh help` lists everything.
A picture is always 10 units wide, seen straight from above. Procedural parts are worked out in numpy and laid on as
colour, metal and height, which is far faster than modelling them and just as real once the light hits them."""
import argparse, math, os, re, shlex, sys, tempfile, time, traceback
import bpy, bmesh, functools
print = functools.partial(print, flush=True)
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, '..', 'assets', 'fonts'); TAU = math.tau
RECIPES = {}
def recipe(colors, note, clear=False, size='1600x900'):
    """Registers a recipe with its default colours. `clear` means a transparent background."""
    def add(f): RECIPES[f.__name__] = (f, colors.split(','), note, clear, size); return f
    return add

# ---------- Scene, light and picture ----------
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)
rgb = lambda h: np.array(lin(h)[:3], np.float32)
step = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
def material(**inputs):
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); m['b'] = b.name
    for k, v in inputs.items(): b.inputs[k.replace('_', ' ')].default_value = lin(v) if isinstance(v, str) else v
    return m
shader = lambda m: m.node_tree.nodes[m['b']]
def node(m, kind, **inputs):
    n = m.node_tree.nodes.new(kind)
    for k, v in inputs.items(): n.inputs[k.replace('_', ' ')].default_value = v
    return n
link = lambda m, a, b: m.node_tree.links.new(a, b)
def layer(m, a, to=None):
    """A numpy array as a picture on the surface; plugs into `to` when given."""
    im = bpy.data.images.new('l', a.shape[1], a.shape[0], float_buffer=True); im.colorspace_settings.name = 'Non-Color'; q = np.ones((*a.shape[:2], 4), np.float32); q[..., :3] = a if a.ndim == 3 else a[..., None]; im.pixels.foreach_set(q.ravel()); im.update()
    t = node(m, 'ShaderNodeTexImage'); t.image = im; c = node(m, 'ShaderNodeTexCoord'); link(m, c.outputs['Generated'], t.inputs['Vector'])
    if to: link(m, t.outputs['Color'], shader(m).inputs[to])
    return t.outputs['Color']
def height(m, source, strength, distance):
    b = node(m, 'ShaderNodeBump', Strength=strength, Distance=distance); link(m, layer(m, source) if isinstance(source, np.ndarray) else source, b.inputs['Height']); link(m, b.outputs['Normal'], shader(m).inputs['Normal']); return m
def metal(color, rough=.2, brushed=False):
    """Never perfectly even: a hint of unevenness is what separates metal from plastic."""
    m = material(Base_Color=color, Metallic=1.0, Roughness=rough); n = node(m, 'ShaderNodeTexNoise', Scale=5 if brushed else 14, Detail=6 if brushed else 4); c = node(m, 'ShaderNodeTexCoord'); s = node(m, 'ShaderNodeMapping'); s.inputs['Scale'].default_value = (.12, 26, 1) if brushed else (1, 1, 1)
    link(m, c.outputs['Object'], s.inputs['Vector']); link(m, s.outputs['Vector'], n.inputs['Vector']); return height(m, n.outputs[0], .16 if brushed else .04, .02)
def add(name, me, m=None, at=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = at
    if m: me.materials.append(m)
    return o
def mesh(points, faces, m=None, at=(0, 0, 0), smooth=None):
    me = bpy.data.meshes.new('o'); me.from_pydata(points, [], faces); me.update(); o = add('o', me, m, at)
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    return o
def sheet(m, z=0, wide=1.): w, h = 5.05 * wide, S.H / 2 * 1.01 * wide; return mesh([(-w, -h, z), (w, -h, z), (w, h, z), (-w, h, z)], [(0, 1, 2, 3)], m)
def turned(profile, m, at=(0, 0, 0), n=128):
    v = [(r * math.cos(TAU * a / n), r * math.sin(TAU * a / n), z) for r, z in profile for a in range(n)]; f = [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(len(profile) - 1) for a in range(n)]
    return mesh(v, f + [tuple((len(profile) - 1) * n + a for a in range(n))], m, at, 40)
def curve(x, z, r, a0, a1, n=8): return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def wire(lines, m, thick, closed=False):
    c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = thick; c.bevel_resolution = 2
    for l in lines:
        s = c.splines.new('POLY'); s.points.add(len(l) - 1); s.points.foreach_set('co', np.column_stack([np.asarray(l, float), np.ones(len(l))]).ravel()); s.use_cyclic_u = closed
    return add('w', c, m)
def light(at, w, h, power, color='#fff1dc', to=(0, 0, 0)):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = w, h, power, lin(color)[:3]; o = add('a', l, at=at); o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o
def room(color, strength):
    w = bpy.data.worlds.new('r'); bpy.context.scene.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = lin(color); b.inputs[1].default_value = strength
def salon(k=1.0):
    """One soft key from the upper left, a narrow edge from the right, a low glow from below: depth without glare."""
    room('#f2f2ff', .3); light((-9, 7, 8), 7, 9, 1600 * k, '#fff7ee'); light((10, 3, 7), 3, 10, 380 * k, '#ffeed6'); light((1, -10, 6), 13, 3, 240 * k, '#ffe8cc') # Close to neutral: warm light turns every dark ground brown
def view(at=(0, -9, 1.6), to=(0, 0, .7), lens=60, blur=2.5, focus=None):
    """Photographs from the side instead of from above. More `blur` is a softer background; `focus` is the point that stays sharp."""
    S.view = dict(at=at, to=to, lens=lens, blur=blur, focus=focus)
def sparks(count, area, color, size=.075, strength=11.):
    """Small lamps far behind; out of focus they become soft discs. area: (x0, x1, y0, y1, z0, z1)."""
    g = np.random.default_rng(S.seed + 9); shades = [material(Base_Color='#000000', Emission_Color=color, Emission_Strength=strength * q) for q in (1, .45, .18)]
    for p in g.uniform(area[::2], area[1::2], (count, 3)): bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=size * g.uniform(.5, 1.6), location=p); bpy.context.object.data.materials.append(shades[g.choice(3, p=(.3, .4, .3))])
def load(path):
    im = bpy.data.images.load(path); im.colorspace_settings.name = 'Non-Color'; w, h = im.size # Raw values: a 16-bit picture is otherwise turned dark and orange
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)
def shoot(w, h, samples, clear=False, exposure=0., flat=False, wide=10., threshold=None, denoise=True, part=None):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; use_device(s); c = s.cycles; c.samples = samples; threshold = (.008 if samples > 200 else .02) if threshold is None else threshold; c.use_adaptive_sampling = threshold > 0; c.adaptive_threshold = threshold or .02; c.use_denoising = denoise
    if denoise: c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 12; c.glossy_bounces = 5; c.diffuse_bounces = 3; c.transmission_bounces = 12; c.use_light_tree = False
    r = s.render; r.film_transparent = clear; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_persistent_data = True; r.use_border = r.use_crop_to_border = bool(part)
    if part: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = part
    v = s.view_settings; v.view_transform = 'Standard' if flat else 'Khronos PBR Neutral'; v.look = 'None'; v.exposure = exposure
    cam = bpy.data.cameras.new('c'); v = getattr(S, 'view', None)
    if v and not flat: # At eye level, with one thing in focus
        cam.lens = v['lens']; s.camera = add('c', cam, at=v['at']); s.camera.rotation_euler = (Vector(v['to']) - Vector(v['at'])).to_track_quat('-Z', 'Y').to_euler(); cam.dof.use_dof = v['blur'] > 0; cam.dof.focus_distance = (Vector(v['focus'] or v['to']) - Vector(v['at'])).length; cam.dof.aperture_fstop = 1 / max(v['blur'], 1e-3)
    else: cam.type = 'ORTHO'; cam.ortho_scale = max(wide, wide * h / w); s.camera = add('c', cam, at=(0, 0, 40))
    i = r.image_settings; i.file_format = 'PNG'; i.color_mode = 'RGBA'; i.color_depth = '16'; i.compression = 0
    r.filepath = os.path.join(tempfile.gettempdir(), f'alaziz-{os.getpid()}.png'); bpy.ops.render.render(write_still=True); a = load(r.filepath); os.remove(r.filepath); bpy.data.objects.remove(s.camera); return a
def use_device(s):
    """A discrete graphics card wins clearly; built-in graphics usually lose to the processor. DEVICE=cpu|gpu overrides."""
    want = os.environ.get('DEVICE', 'auto').lower(); s.cycles.device = 'CPU'
    if want == 'cpu': return
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL') + (('ONEAPI',) if want == 'gpu' else ()):
        try: p.compute_device_type = kind; p.get_devices()
        except Exception: continue
        found = [d for d in p.devices if d.type == kind]
        if found:
            for d in p.devices: d.use = d.type == kind
            s.cycles.device = 'GPU'; return
def save(a, path, quality):
    h, w = a.shape[:2]; im = bpy.data.images.new('out', w, h, alpha=True); im.pixels.foreach_set(a.astype(np.float32).ravel()); im.file_format = {'.png': 'PNG', '.jpg': 'JPEG'}.get(os.path.splitext(path)[1].lower(), 'WEBP'); os.makedirs(os.path.dirname(path) or '.', exist_ok=True); im.filepath_raw = path; im.save(filepath=path, quality=quality); bpy.data.images.remove(im)

# ---------- Fields: the irregularity that makes a material look grown rather than drawn ----------
def grid(): return np.meshgrid((np.arange(S.tw) + .5) / S.ppu - 5, (np.arange(S.th) + .5) / S.ppu - S.H / 2)
def field(weight, seed, stretch=1., angle=0., top=1e9):
    """Random waves with the strength `weight(waves per 10 units)`. `top` is the finest wave needed: everything is worked
    out on a grid just big enough for that and unfolded once at the end, which is many times faster and exactly as sharp."""
    ppu = min(S.ppu, max(3., top * S.scale / 10 * 2.2)); h, w = 2 * math.ceil(S.th / S.ppu * ppu / 2), 2 * math.ceil(10 * ppu / 2); h, w = min(h, S.th), min(w, S.tw)
    fy, fx = np.meshgrid(np.fft.fftfreq(h, S.H / h), np.fft.rfftfreq(w, 10 / w), indexing='ij'); c, s = math.cos(angle), math.sin(angle); k = weight(np.hypot(fx * c + fy * s, (-fx * s + fy * c) / stretch) * 10 / S.scale); k[0, 0] = 0
    small = np.fft.rfft2(np.random.default_rng(seed + S.seed * 1000).standard_normal((h, w))) * k
    if (h, w) != (S.th, S.tw): big = np.zeros((S.th, S.tw // 2 + 1), complex); n = h // 2; m = min(small.shape[1], big.shape[1]); big[:n, :m] = small[:n, :m]; big[-n:, :m] = small[-n:, :m]; small = big
    a = np.fft.irfft2(small, (S.th, S.tw)).astype(np.float32); return (a - a.mean()) / a.std()
def rough(beta, seed, stretch=1., angle=0., low=0): return field(lambda f: np.maximum(f, .2) ** -beta * (f > low), seed, stretch, angle) # Cloudy, detail at every size
def soft(waves, seed, stretch=1., angle=0.): return field(lambda f: np.exp(-.5 * (f / waves) ** 2), seed, stretch, angle, waves * 3.6) # Only shapes larger than 10 / waves units
def shifter(dx, dy):
    """Moves every point by its own amount (in units), blending between pixels so nothing gets stair-steps. Reuse the result: finding the way is the slow part."""
    y, x = np.mgrid[:S.th, :S.tw].astype(np.float32); x = (x + dx * S.ppu) % S.tw; y = (y + dy * S.ppu) % S.th; i, j = x.astype(np.int32), y.astype(np.int32); u, v = x - i, y - j; i %= S.tw; j %= S.th; k, l = (i + 1) % S.tw, (j + 1) % S.th; at = [(q * S.tw + p, w) for q, p, w in ((j, i, (1 - u) * (1 - v)), (j, k, u * (1 - v)), (l, i, (1 - u) * v), (l, k, u * v))]
    return lambda a: sum(a.ravel().take(q) * w for q, w in at)
def shift(a, dx, dy): return shifter(dx, dy)(a)
def growth():
    """One shared, uneven pull for all the veins in a stone: wide bends and a fine frizz."""
    frizz = lambda seed: field(lambda f: np.maximum(f, .2) ** -1.5 * (f > 6), seed, top=160); return shifter(.3 * soft(3, 21) + .026 * frizz(23), .3 * soft(3, 22) + .026 * frizz(24))
def calm_mask(X, Y):
    """1 where words will stand, 0 elsewhere. --calm x,y,w,h in fractions from the top left; w and h are the size of the text."""
    if not S.a.calm: return np.zeros_like(X)
    x, y, w, h = S.a.calm; return np.exp(-(np.abs((X - (x - .5) * 10) / (w * 6.5)) ** 3 + np.abs((Y - (.5 - y) * S.H) / (h * S.H * .65)) ** 3))
def veins(move, waves, seed, width, gone, stretch, angle):
    """Lines where a field crosses zero. They swell, thin out and stop, and vanish where the field lies flat, so there are no blots."""
    f = soft(waves, seed, stretch, angle); gy, gx = np.gradient(f, 1 / S.ppu); g = np.hypot(gx, gy) + 1e-6; body = np.clip(move(soft(7, seed + 50)) - gone, 0, 1.6); f, g = move(f), move(g)
    return np.exp(-(np.abs(f) / (g * (width * .0055 * body + 1e-4))) ** 2) * np.clip(body * 4, 0, 1) * np.clip(g / np.median(g) * 1.6 - .5, 0, 1)

# ---------- Recipes ----------
@recipe('#0a0c0e,#efc577,#a8a49c', 'polished stone with metal veins. colours: stone, vein, faint second vein')
def marble():
    c = S.colors; v = -.7; move = growth(); q = lambda *k, **o: veins(move, *k, angle=v, **o)
    gold = np.clip(q(4, 31, 4.2, -.2, stretch=.38) + q(7, 34, 2.4, .1, stretch=.38) + .8 * q(12, 33, 1.3, .35, stretch=.38), 0, 1); pale = np.clip(q(6, 41, 1.6, .2, stretch=.38) * .55 + q(15, 42, 1., .5, stretch=.38) * .35, 0, 1) * (1 - gold)
    base = rgb(c[0]) * (1 + .5 * max(.09, 1 - 4 * float(rgb(c[0]).mean())) * np.clip(rough(1.3, 61, .5, v), -1, 1.4))[..., None]; mix = lambda a, b, k: a * (1 - k[..., None]) + rgb(b) * k[..., None]; m = material(Specular_IOR_Level=.3); layer(m, mix(mix(base, c[2], pale), c[1], gold), 'Base Color'); layer(m, gold, 'Metallic'); layer(m, .5 - .2 * gold, 'Roughness')
    sheet(height(m, .5 + (.35 + .05 * rough(.6, 71)) * gold, .4, .03)); room('#f1f3ff', .5); light((-9, 9, 10), 9, 9, 1900, '#fff3e0'); light((0, 0, 17), 12, 12, 700, '#fff0dc')

def layers(c, count=7.):
    """Colour that grew ring by ring, as in malachite and agate: bands follow the height lines of a soft landscape."""
    f = shift(soft(2.6, 3, .55, .9), .35 * soft(2.4, 4), .35 * soft(2.4, 5)) + .02 * rough(1.4, 6); q = f * count * .5 + .35 * soft(3, 7); ring = .5 + .5 * np.cos(TAU * q); fine = .5 + .5 * np.cos(TAU * q * 4.3 + 2 * soft(4, 8)); tone = np.clip(.5 * ring + .2 * fine + .2 * soft(1.8, 9) + .12, 0, 1)
    return np.stack([np.interp(tone, [0, .3, .68, 1], [rgb(c[0])[k] * .6, rgb(c[0])[k], rgb(c[1])[k], rgb(c[2])[k]]) for k in range(3)], -1)
@recipe('#0d0418,#34105a,#6f3da2,#eec67c', 'deep layered stone: amethyst, malachite, lapis, agate. colours: dark, middle, light, vein (vein "none" = no metal)')
def stone():
    c = S.colors; t = math.radians(38); color = layers(c); m = material(Roughness=.24, Coat_Weight=.6, Coat_Roughness=.04, Coat_IOR=1.45)
    if len(c) > 3 and c[3] != 'none':
        move = growth(); gold = np.clip(veins(move, 3.2, 31, 3.4, .1, .35, t) + veins(move, 7, 32, 1.4, .3, .4, t), 0, 1); color = color * (1 - gold[..., None]) + rgb(c[3]) * gold[..., None]; layer(m, gold * .92, 'Metallic'); height(m, gold, .35, .05)
    layer(m, color, 'Base Color'); sheet(m); room('#f4f4ff', .4); light((-9, 9, 10), 8, 9, 1900, '#fff6ea'); light((11, 2, 9), 3, 10, 420, '#fff0dc')

@recipe('#532066', 'draped satin in soft, irregular folds. colour: cloth')
def silk():
    n = 520; k = round(n * S.H / 10); old = S.tw, S.th, S.ppu; S.tw, S.th, S.ppu = n, k, n / 10; w = soft(1.6, 10) * .5; h = shift(soft(3.2, 8, .2, .55), w, w * .4); h = np.sqrt(1 + (h * 1.6) ** 2) * .62 + shift(soft(6.5, 9, .16, .7), w * .8, 0 * w) * .1; X, Y = grid(); h = h * (1 - .7 * calm_mask(X, Y)); S.tw, S.th, S.ppu = old
    m = material(Base_Color=S.colors[0], Metallic=.6, Roughness=.4, Sheen_Weight=.3); shader(m).inputs['Sheen Tint'].default_value = tuple(.5 + .5 * v for v in lin(S.colors[0])[:3]) + (1,); i = np.arange(n * k).reshape(k, n)
    o = mesh(np.stack([X * 1.03, Y * 1.03, h * 1.3], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), m); o.data.shade_smooth(); room('#efe6ff', .22); light((-13, 7, 7), 7, 14, 3200, '#ffeedd'); light((12, 7, 7), 5, 12, 1000, '#ffd9b0'); light((4, -13, 7), 13, 4, 620, '#e8d8ff')

@recipe('#360e4c,#f2d9a6', 'deep-buttoned velvet. colours: cloth, buttons (scale = more buttons)')
def velvet():
    a, b = 1.75 / S.scale, 2.15 / S.scale; n = 1300; k = round(n * S.H / 10); X, Y = np.meshgrid(np.linspace(-5.1, 5.1, n), np.linspace(-S.H / 2 - .1, S.H / 2 + .1, k)); r2 = np.random.default_rng(S.seed); wob = lambda s: sum(np.sin(X * q[0] + Y * q[1] + q[2]) for q in r2.uniform(-1.6, 1.6, (6, 3)) * [1, 1, 4]) / 6 * s; x, y = X + wob(.05), Y + wob(.05); p, q = x / a + y / b, x / a - y / b
    pad = np.abs(np.sin(math.pi * p) * np.sin(math.pi * q)) ** .42; pi, qi = np.round(p), np.round(q); dx, dy = x - a * (pi + qi) / 2, y - b * (pi - qi) / 2; r = np.hypot(dx, dy) / a; z = a * (.4 * pad - .11 * np.exp(-(r / .13) ** 2) + .022 * np.cos(9 * np.arctan2(dy, dx) + 3 * wob(1)) * np.exp(-(r / .17) ** 2) * step(.03, .1, r))
    m = material(Base_Color=S.colors[0], Roughness=.7, Sheen_Weight=1.0, Sheen_Roughness=.3, Specular_IOR_Level=.35); shader(m).inputs['Sheen Tint'].default_value = tuple(.35 + .65 * v for v in np.array(lin(S.colors[0])[:3]) / max(lin(S.colors[0])[:3])) + (1,); i = np.arange(n * k).reshape(k, n); o = mesh(np.stack([X, Y, z], -1).reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(), m); o.data.shade_smooth()
    g = metal(S.colors[1] if len(S.colors) > 1 else '#f2d9a6', .24); e = a * .06; dome = [(0, e * 1.6)] + [(e * math.sin(math.radians(w)), e * (.5 + 1.1 * math.cos(math.radians(w)))) for w in range(9, 82, 9)] + curve(e * 1.18, e * .4, e * .17, 180, 0, 8) + [(e * 1.36, -e * 3)]; dome = dome[::-1]
    for u in range(-60, 61):
        for v in range(-60, 61):
            if (u + v) % 2 == 0 and abs(a * u / 2) < 5.4 and abs(b * v / 2) < S.H / 2 + .4: turned(dome, g, (a * u / 2, b * v / 2, a * .1), 48)
    room('#f3ecff', .16); light((0, S.H / 2 + 6, 4), 13, 3, 1500, '#ffeedd'); light((-10, 4, 5), 3, 7, 420, '#fff0ee'); light((10, 4, 5), 3, 7, 420, '#fff0ee'); light((0, 0, 14), 9, 6, 420, '#fff2e2')

@recipe('#04130e,#f0cd86,#12805a,#c9b48a', 'loose metal and silk threads that drift around the calm area. colours: ground, metal, silk, second silk')
def threads():
    c = S.colors + S.colors[-1:] * 4; g = np.random.default_rng(11 + S.seed); warm = rgb(c[1]); tint = lambda k: '#%02x%02x%02x' % tuple(int(255 * min(1, max(0, v * k)) ** (1 / 2.2)) for v in warm); gold = [metal(t, .24) for t in (c[1], tint(.7), tint(1.35))]; silk_ = [material(Base_Color=q, Roughness=.3, Sheen_Weight=.7, Specular_IOR_Level=.9) for q in (c[2], c[2], c[3])]
    m = material(Base_Color=c[0], Roughness=.6, Specular_IOR_Level=.08); X, Y = grid(); sheet(height(m, rough(.15, 3, 12, .4) * .05 + .5, .3, .03)); t = np.linspace(0, 1, 150)
    x, y, w, h = S.a.calm or (.5, .5, .4, .4); cx, cy = (x - .5) * 10, (.5 - y) * S.H; ry = max(h * S.H * .62, .5); rx = max(w * 6.2, .5); far = lambda p: max((5.6 + abs(cx)) / rx, (S.H / 2 + .6 + abs(cy)) / ry); out = far(0) * 1.15 * np.abs(2 * t - 1) ** 7
    wave = lambda n, s: sum(g.normal(0, s / k ** .8) * np.sin(TAU * k * t * .5 + g.uniform(0, TAU)) for k in range(1, n)); unit = min(rx, ry)
    def around(start, turn, radius, drift, spread, count, share):
        """A loose skein on a crooked orbit. Every end leaves the picture, so no thread stops in mid-air."""
        a = start + turn * t; path = radius + drift * t + wave(5, .12); b = spread * (.45 + np.abs(wave(6, .6))); sx, sy = g.normal(0, .07, 2)
        for _ in range(count):
            q = abs(g.normal(0, .7)); f = g.uniform(0, TAU); v = f + g.uniform(.6, 1.5) * turn * .5 * t; r = path + b * q * np.cos(v) + wave(6, .03) + out; d = a + g.normal(0, .12); z = .04 + .09 * (1 + np.sin(v)) * min(q, 1.3)
            wire([np.column_stack([cx + (sx + r * np.cos(d)) * rx, cy + (sy + r * np.sin(d)) * ry, z])], (gold if g.random() < share else silk_)[g.choice(3, p=(.5, .35, .15))], float(np.clip(g.lognormal(-4.75, .4), .005, .022)) * S.a.line)
    k = S.scale; around(2.0, 4.6, 1.35, .3, .3, round(26 * k), .8); around(-1.1, 4.0, 1.6, -.15, .33, round(24 * k), .62); around(4.0, 4.2, 1.5, .1, .3, round(18 * k), .85)
    for _ in range(round(16 * k)): around(g.uniform(0, TAU), g.uniform(1.6, 3.6), g.uniform(1.05, 1.5), g.uniform(-.2, .3), .06, 1, .85)
    room('#fff0d8', .1); light((-10, 8, 8), 6, 12, 2300, '#fff0d4'); light((10, 7, 8), 3, 12, 900, '#ffe2b0'); light((3, -11, 7), 13, 3, 560, '#ffdca4')

@recipe('#0b1f2a,#14455a,#e3bd72', 'geometric star lattice, woven bands, no letters or figures. colours: enamel, light enamel, metal. --points 12 or 8, scale = smaller stars')
def lattice():
    c = S.colors; a = 2.4 / S.scale; w = .0316 * (a / 2.4) ** .45 * S.a.line; X, Y = grid(); D, Z, tone = np.full(X.shape, 9., np.float32), np.full(X.shape, -9., np.float32), np.zeros(X.shape, np.float32); gap = w * .5
    def meet(p, d, q, e): n = d[0] * e[1] - d[1] * e[0]; return None if abs(n) < 1e-9 else ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / n
    def band(p, q, zp, zq):
        r0 = w * 5; k = lambda v, o: max(0, int((v - o) * S.ppu)); u = (slice(k(min(p[1], q[1]) - r0, -S.H / 2), k(max(p[1], q[1]) + r0, -S.H / 2) + 1), slice(k(min(p[0], q[0]) - r0, -5), k(max(p[0], q[0]) + r0, -5) + 1)); x, y = X[u], Y[u]
        if not x.size: return
        d = q - p; t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1]) / (d @ d), 0, 1); r = np.hypot(x - p[0] - t * d[0], y - p[1] - t * d[1]); z = np.where(t < .5, zp, zq); m = r < w + gap; up = m & (z > Z[u]); same = m & (z == Z[u]); D[u][up] = r[up]; Z[u][up] = z[up]; D[u][same] = np.minimum(D[u][same], r[same])
    def cell(m, n, R, turn, lean, reach, fill):
        """An n-sided cell. From the middle of every side two straight bands lean inwards; where they meet there is a star."""
        m = np.asarray(m, float)
        if abs(m[0]) - R * 1.4 > 5 or abs(m[1]) - R * 1.4 > S.H / 2: return
        A = turn + TAU * np.arange(n) / n; M = m + R * np.stack([np.cos(A), np.sin(A)], -1); ray = lambda h: np.stack([np.cos(A + math.pi + h * (math.pi / 2 - lean)), np.sin(A + math.pi + h * (math.pi / 2 - lean))], -1); L, H = ray(1), ray(-1); T = [v for v in (meet(M[0], H[0], M[k], L[k]) for k in range(1, reach + 1)) if v is not None and v > 1e-6]; B = [meet(M[0], L[0], M[-k], H[-k]) for k in range(1, len(T) + 1)]
        if fill: r = np.hypot(X - m[0], Y - m[1]); near = math.hypot(*(M[0] + H[0] * T[-1] - m)); tone[r < near * .98] = 1
        for i in range(n):
            for d, ts, z in ((H[i], T, 1), (L[i], B, -1)):
                p = M[i]
                for k, v in enumerate(ts): q = M[i] + d * v; band(p, q, z, 1 if k == len(ts) - 1 else -z); p, z = q, -z
    N = math.ceil(6 / a) + 2
    for j in range(-N, N + 1):
        for i in range(-N, N + 1):
            if S.a.points == 8: s = a * math.tan(math.pi / 8); m = np.array([i * a, j * a]); cell(m, 8, a / 2, 0, math.radians(67.5), 2, True); cell(m + a / 2, 4, s / 2, math.pi / 4, math.radians(67.5), 1, False)
            else:
                s = a * math.tan(math.pi / 12); m = np.array([i + .5 * (j % 2), j * math.sqrt(3) / 2]) * a; cell(m, 12, a / 2, 0, math.radians(68), 2, True)
                for q in (0, 1): cell(m + a * .5 / math.cos(math.pi / 6) * np.array([math.cos(math.pi / 6 + q * TAU / 6), math.sin(math.pi / 6 + q * TAU / 6)]), 3, s / 2 / math.sqrt(3), math.pi / 6 + math.pi + q * math.pi / 3, math.radians(68), 1, False)
    q = 1 - min(1, S.a.quiet * 1.5) * calm_mask(X, Y); edge = np.clip(.5 + (w - D) * S.ppu, 0, 1) * q; rise = np.sqrt(np.clip(1 - (D / w) ** 2, 0, 1)) * edge; base = rgb(c[0]) + (rgb(c[1]) - rgb(c[0])) * (tone * q * .8 * (.75 + .25 * np.clip(soft(3, 5), -1, 1)))[..., None]; color = base * (1 - edge[..., None]) + rgb(c[2]) * edge[..., None]
    m = material(Coat_Weight=.5, Coat_Roughness=.08); layer(m, color, 'Base Color'); layer(m, edge, 'Metallic'); layer(m, .34 - .08 * edge, 'Roughness'); sheet(height(m, rise, .8, w * 1.6)); salon(1.25)

@recipe('#e6c27a,#17191d,#8d0b25', 'open watch movement deep in the dark. colours: gold, base plate, jewels')
def clockwork():
    c = S.colors; g = np.random.default_rng(S.seed + 5); gold, dark, steel, ruby = metal(c[0], .24), material(Base_Color=c[1], Metallic=1.0, Roughness=.3), metal('#c9c6c0', .2), material(Base_Color=c[2], Roughness=.05, Coat_Weight=1.0, Coat_Roughness=.02); sheet(dark); t = .7
    for i in range(-20, 21): # Polished stripes, as on the bridges of a fine watch
        e = [(-.17, 0), (-.15, .03), (.15, .03), (.17, 0)]; mesh([(i * .35 * math.cos(t) + u * math.cos(t) - v * math.sin(t), i * .35 * math.sin(t) + u * math.sin(t) + v * math.cos(t), z) for v in (-9, 9) for u, z in e], [(k, k + 1, k + 5, k + 4) for k in range(3)], dark)
    def wheel(x, y, r, z):
        teeth, turn, thick = round(r * 46), g.uniform(0, TAU), .07; n = teeth * 6; p = (0, 0, 1, 1, .92, .1); d = min(.12, r * .13); a = [TAU * i / n + turn for i in range(n)]; inner = r - d - max(.07, r * .1); v = [((r - d + d * p[i % 6]) * math.cos(a[i]), (r - d + d * p[i % 6]) * math.sin(a[i]), 0) for i in range(n)] + [(inner * math.cos(b), inner * math.sin(b), 0) for b in a]
        o = mesh(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], gold if r > .35 else steel, (x, y, z)); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = thick; q.offset = 1; q = o.modifiers.new('b', 'BEVEL'); q.width = .009; q.segments = 2; q.limit_method = 'ANGLE'; s = 5 if r > .6 else 4; hub = max(.08, r * .16)
        if r > .35: wire([[(x, y, z + thick * .5), (x + math.cos(turn + TAU * i / s) * inner * 1.02, y + math.sin(turn + TAU * i / s) * inner * 1.02, z + thick * .5)] for i in range(s)], gold, max(.025, r * .035))
        turned([(hub, 0), (hub, thick + .03), (hub - .015, thick + .045)], gold, (x, y, z), 64); turned([(hub * .62, 0), (hub * .62, .04), (hub * .45, .06), (hub * .16, .045), (.001, .02)], ruby, (x, y, z + thick + .04), 48)
    placed = []; tries = 0; area = 10 * S.H
    while len(placed) < area * .42 * S.scale and tries < 6000:
        tries += 1; r = g.choice((.24, .55, .75, 1.0, 1.3), p=(.16, .24, .25, .2, .15)) / S.scale ** .5; x, y = g.uniform(-5, 5), g.uniform(-S.H / 2, S.H / 2); near = [(math.hypot(x - u, y - v), q, z) for u, v, q, z in placed]
        if any(e < (r + q) * .7 for e, q, _ in near): continue
        z = .05 + .13 * len({round(w, 2) for e, q, w in near if e < r + q + .02}); placed.append((x, y, r, z)); wheel(x, y, r, z)
    room('#ffe6c0', .12); light((-5, 6, 19), 11, 11, 1500, '#ffe8c4'); light((-11, 8, 8), 5, 11, 1100, '#fff0d6'); light((11, 1, 8), 3, 11, 620, '#ffd79a'); S.exposure = -.7

@recipe('#ecd3a0', 'metal plaque for buttons and labels, transparent around. colour: metal; a second colour gives a dark inlay with a fine line', True, '640x176')
def plate():
    c = S.colors; w, h = 9.8, S.H - .2; r = min(.3, h * .1); rim = min(.36, h * .11); g = metal(c[0], .18)
    def slab(b, d, z0, z1, m, corner, edge):
        o = mesh([(x * b / 2, y * d / 2, z) for z in (z0, z1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], m); at = o.data.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
        for e in o.data.edges: at.data[e.index].value = float(abs(o.data.vertices[e.vertices[0]].co.z - o.data.vertices[e.vertices[1]].co.z) > 1e-4)
        q = o.modifiers.new('c', 'BEVEL'); q.width = corner; q.segments = 10; q.limit_method = 'WEIGHT'; q = o.modifiers.new('e', 'BEVEL'); q.width = edge; q.segments = 6; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(60); o.data.shade_smooth()
    slab(w, h, 0, .42, g, r, .13); slab(w - 2 * rim, h - 2 * rim, .28, .5, material(Base_Color=c[1], Metallic=.2, Roughness=.24, Coat_Weight=1.0, Coat_Roughness=.05) if len(c) > 1 else metal(c[0], .34, True), r * .6, .08); i = rim * 1.65; x, y = w / 2 - i, h / 2 - i; wire([[(-x, -y, .5), (x, -y, .5), (x, y, .5), (-x, y, .5)]], g, .028, True)
    room('#ffe3bd', .46); light((-7, 8, 9), 7, 7, 900); light((9, -3, 7), 3, 8, 200, '#fff0e0'); light((0, 13, 9), 14, 4, 420, '#ffe2b0'); S.exposure = .4

@recipe('#f0d6a0', 'cut metal frame with an open middle, for windows and cards. colour: metal. --line = width', True, '1200x800')
def frame():
    g = metal(S.colors[0], .13); B, H = 9.9, S.H - .1; k = min(B, H) * .085 * S.a.line; cut = k * 1.7; prof = [(0, 0), (0, .24), (.024, .29), (.4, .58), (.48, .58), (.5, .45), (.59, .45), (.62, .42), (.98, .1), (1, 0)]; n = 8
    def ring(d): b, h, q = B - 2 * d, H - 2 * d, cut - d * (2 - math.sqrt(2)); return [(-b / 2 + q, -h / 2), (b / 2 - q, -h / 2), (b / 2, -h / 2 + q), (b / 2, h / 2 - q), (b / 2 - q, h / 2), (-b / 2 + q, h / 2), (-b / 2, h / 2 - q), (-b / 2, -h / 2 + q)]
    o = mesh([(x, y, z * k * 1.2) for d, z in prof for x, y in ring(d * k)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)], g); q = o.modifiers.new('k', 'BEVEL'); q.width = k * .015; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = math.radians(20)
    room('#ffe2b4', .3); light((-7, 3, 5), 5, 10, 900, '#fff4dd'); light((-1, 8, 6), 14, 4, 900, '#fff0d2'); light((8, 0, 6), 3, 9, 240, '#ffd9a0'); light((1, -8, 5), 12, 3, 190, '#f0b070'); light((0, 0, 14), 4, 4, 110); S.exposure = .1

def outline(path, size):
    """Reads an SVG and centres it. Returns its curves with the height it needs when it is `size` units wide."""
    before = set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=path); new = [o for o in bpy.data.objects if o not in before and o.type == 'CURVE']; bpy.context.view_layer.update()
    if not new: raise SystemExit('FAIL no paths in ' + path)
    p = np.array([o.matrix_world @ Vector(b) for o in new for b in o.bound_box]); lo, hi = p.min(0), p.max(0); return new, lo, hi, size / (hi[0] - lo[0])
@recipe('#f7dda2', 'chiselled relief from --text, a filled --svg logo or --mask (look.mjs letters, for Arabic), transparent around. colour: metal. Give only a width, e.g. --size 1200', True, '1200')
def chisel():
    a = S.a; white = material(Emission_Color='#ffffff', Emission_Strength=1.0)
    if a.mask: # Letters drawn by the browser, which can join Arabic; Blender cannot
        q = load(S.path(a.mask)); q = q[..., 0] * q[..., 3]; ys, xs = np.nonzero(q > .02); q = q[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; tall = 9.7 * q.shape[0] / q.shape[1]; layer(white, q, 'Alpha'); mesh([(-4.85, -tall / 2, 0), (4.85, -tall / 2, 0), (4.85, tall / 2, 0), (-4.85, tall / 2, 0)], [(0, 1, 2, 3)], white)
    elif a.svg:
        parts, lo, hi, k = outline(S.path(a.svg), 9.7)
        for o in parts: o.data.materials.clear(); o.data.materials.append(white); o.scale = [v * k for v in o.scale]; o.location = ((o.location.x - (lo[0] + hi[0]) / 2) * k, (o.location.y - (lo[1] + hi[1]) / 2) * k, 0)
        tall = (hi[1] - lo[1]) * k
    elif re.search('[\u0590-\u08ff\ufb1d-\ufefc]', a.text or ''): raise SystemExit('FAIL Blender cannot join these letters. First: node look.mjs letters "' + a.text + '" --out letters.png, then chisel --mask letters.png')
    else:
        t = bpy.data.curves.new('t', 'FONT'); t.body = a.text or 'ALAZIZ'; t.font = bpy.data.fonts.load(S.path(a.font) if a.font else os.path.join(FONTS, 'cinzel-600.woff2')); t.size = 2; t.space_character = 1.06; t.resolution_u = 32; t.materials.append(white); o = add('t', t); bpy.context.view_layer.update(); b = np.array([Vector(q) for q in o.bound_box]); lo, hi = b.min(0), b.max(0); k = 9.7 / (hi[0] - lo[0]); o.scale = (k, k, 1); o.location = (-(lo[0] + hi[0]) / 2 * k, -(lo[1] + hi[1]) / 2 * k, 0); tall = (hi[1] - lo[1]) * k
    S.H = tall + .3; S.h = round(S.w * S.H / 10); f = 2 if S.w <= 1600 else 1; mask = shoot(S.w * f, S.h * f, 24, True, flat=True)[..., 3]; R = round(S.w * f * .06); solid = mask > .5; n = mask.shape[1]; x = np.arange(n)
    left = np.maximum.accumulate(np.where(~solid, x, -9999), 1); right = np.minimum.accumulate(np.where(~solid, x, 99999)[:, ::-1], 1)[:, ::-1]; d0 = np.minimum(np.minimum(x - left, right - x), R).astype(np.float32) ** 2; d = d0.copy()
    for i in range(1, R): d[i:] = np.minimum(d[i:], d0[:-i] + i * i); d[:-i] = np.minimum(d[:-i], d0[i:] + i * i)
    d = np.sqrt(d) * solid # Distance to the nearest edge is the height: every stroke gets one sharp ridge, as from a chisel
    for _ in range(3): d = (d + np.roll(d, 1, 0) + np.roll(d, -1, 0) + np.roll(d, 1, 1) + np.roll(d, -1, 1)) / 5
    dy, dx = np.gradient(d); v = np.stack([-dx * .52, -dy * .52, np.ones_like(d)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); clear(); m = material(Base_Color=S.colors[0], Metallic=1.0, Roughness=.23); nm = node(m, 'ShaderNodeNormalMap'); nm.space = 'WORLD'; link(m, layer(m, v * .5 + .5), nm.inputs['Color']); link(m, nm.outputs['Normal'], shader(m).inputs['Normal']); layer(m, mask, 'Alpha'); h = S.H / 2; mesh([(-5, -h, 0), (5, -h, 0), (5, h, 0), (-5, h, 0)], [(0, 1, 2, 3)], m)
    room('#ffe2b4', .32); light((-9, 2, 6.2), 5, 9, 1500, '#fff4dd'); light((0, 9, 6.5), 16, 4, 1150, '#fff0d2'); light((9, -1, 7), 2.5, 9, 150, '#ffd9a0'); light((0, -9, 6), 14, 3, 130, '#f0b070'); S.exposure = .32

@recipe('#071f19,#e8c988', 'a drawn motif (--svg) laid into stone: strokes become metal wire, filled shapes become enamel in their own colour. colours: ground, metal. --line = thickness')
def inlay():
    c = S.colors; X, Y = grid(); m = material(Roughness=.3, Coat_Weight=.5, Coat_Roughness=.06); b = rgb(c[0]); hexa = lambda v: '#%02x%02x%02x' % tuple(int(255 * min(1, max(0, q)) ** (1 / 2.2)) for q in v); layer(m, layers([hexa(b * .7), hexa(b * 1.5), hexa(b * 3.4 + .004)], 5.), 'Base Color'); sheet(m); text = open(S.path(S.a.svg), encoding='utf-8').read(); box = re.search(r'viewBox="([-\d.e ,]+)"', text); parts, lo, hi, k = outline(S.path(S.a.svg), 10 * S.a.fit)
    if box: # Keep the drawing where the artist put it on the canvas
        w, h = [float(v) for v in re.split(r'[ ,]+', box[1].strip())][2:]; u = .00028222 if (hi[0] - lo[0]) < w * .001 else 1; k = min(10 / (w * u), S.H / (h * u)) * S.a.fit; mid = (w * u / 2, h * u / 2)
    else: mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
    g = metal(c[1], .2); done = {}; z = .012
    for o in parts:
        d = o.data; shown = d.materials[0].diffuse_color[:3] if d.materials and d.materials[0] else None; o.scale = [v * k for v in o.scale]; o.location = ((o.location.x - mid[0]) * k, (o.location.y - mid[1]) * k, z); z += .0006
        if shown and any(s.use_cyclic_u for s in d.splines):
            fill = o.copy(); fill.data = d.copy(); bpy.context.scene.collection.objects.link(fill); fill.data.materials.clear(); key = tuple(round(v, 3) for v in shown); done.setdefault(key, None)
            if not done[key]: q = material(Roughness=.28, Coat_Weight=1.0, Coat_Roughness=.05); shader(q).inputs['Base Color'].default_value = (*shown, 1); done[key] = q
            fill.data.materials.append(done[key])
        d.materials.clear(); d.materials.append(g); d.dimensions = '3D'; d.fill_mode = 'FULL'; d.bevel_depth = .014 * S.a.line / max(o.scale[0], 1e-9); d.bevel_resolution = 2
    salon(1.1)

@recipe('#0b0d10,#ffb35c,#e8c988', 'an evening table at eye level: polished stone, a small dish of light on it, lamps out of focus behind. colours: stone, lamps, metal. A stage for own things through --recipes')
def evening():
    c = S.colors; q = -1 if S.a.calm and S.a.calm[0] > .5 else 1; table(c[0]); dish((1.35 * q, 0, 0), .8, c[2], c[1]); sparks(round(70 * S.scale), (-9, 9, 13, 24, .6, 4.2), c[1]); view((-.5 * q, -9, 1.45), (-.1 * q, 0, .8), 58, 2.6, (1.35 * q, -.6, .25)) # The dish stands opposite the words
def table(color):
    m = material(Roughness=.16, Specular_IOR_Level=.5); S.tw, old = min(S.tw, 1400), S.tw; S.th = round(S.tw * S.H / 10); S.ppu = S.tw / 10; b = rgb(color); layer(m, b * (1 + .8 * np.clip(rough(1.3, 61, .4, .5), -1, 1.5))[..., None], 'Base Color'); layer(m, np.clip(.16 + .05 * rough(1.2, 5), .06, .4), 'Roughness'); o = sheet(m, 0, 3.4); o.location.y = 4; room('#c9d4ff', .05); light((-6, 3, 7), 3, 5, 520, '#fff1dc'); light((7, 5, 4), 2, 6, 240, '#ffd9a0', (1, 0, 0)).visible_glossy = False # A lamp must not be seen as a square in the polished top
def dish(at, r, color, glow):
    turned([(r * .38, 0), (r * .42, .03)] + [(r * (.42 + .58 * math.sin(math.radians(a))), .03 + r * .42 * (1 - math.cos(math.radians(a)))) for a in range(5, 91, 5)] + [(r * (.4 + .57 * math.sin(math.radians(a))), .06 + r * .42 * (1 - math.cos(math.radians(a)))) for a in range(90, -1, -5)], metal(color, .22), at)
    turned([(r * .8, 0), (r * .78, .012)], material(Base_Color='#000000', Emission_Color=glow, Emission_Strength=7.0), (at[0], at[1], r * .27)); l = bpy.data.lights.new('p', 'POINT'); l.energy = 60; l.color = lin(glow)[:3]; l.shadow_soft_size = r * .5; add('p', l, at=(at[0], at[1], r * .9)).visible_glossy = False

@recipe('#e3e6e8,#fbfbfa,#1f4a78', 'a drawn motif (--svg) lying as smooth round rods on matt plaster, with true shadows: the picture for light, calm pages. colours: ground, rods, the one that matters (elements with an id starting "accent"). --line = thickness')
def relief():
    c = S.colors; X, Y = grid(); m = material(Base_Color=c[0], Roughness=.85, Specular_IOR_Level=.2); sheet(height(m, .5 + .05 * rough(.9, 3) + .06 * soft(4, 5), .25, .05)); path = S.path(S.a.svg); text = open(path, encoding='utf-8').read(); parts, lo, hi, k = outline(path, 10 * S.a.fit); box = re.search(r'viewBox="([-\d.e ,]+)"', text); mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
    if box: w, h = [float(v) for v in re.split(r'[ ,]+', box[1].strip())][2:]; u = .00028222 if (hi[0] - lo[0]) < w * .001 else 1; k = min(10 / (w * u), S.H / (h * u)) * S.a.fit; mid = (w * u / 2, h * u / 2)
    r = .05 * S.a.line; plain, chosen = material(Base_Color=c[1], Roughness=.42, Coat_Weight=.25, Coat_Roughness=.2), material(Base_Color=c[2], Roughness=.36, Coat_Weight=.4, Coat_Roughness=.12)
    for n, o in enumerate(parts):
        d = o.data; accent = o.name.lower().startswith('accent'); o.scale = [v * k for v in o.scale]; o.location = ((o.location.x - mid[0]) * k, (o.location.y - mid[1]) * k, r * (2.3 if accent else .95) + n * r * .02); d.materials.clear(); d.materials.append(chosen if accent else plain); d.dimensions = '3D'; d.bevel_depth = r * (1.12 if accent else 1) / max(o.scale[0], 1e-9); d.bevel_resolution = 6; d.use_fill_caps = True
    room('#f2f5ff', .62); light((-9, 7, 7), 3.2, 3.2, 1500, '#fff8ee'); light((6, -4, 12), 9, 9, 260, '#eef3ff'); S.exposure = -.1

@recipe('#06724a,#ecd3a0', 'one cut gem from above, transparent around. colours: stone, setting ("none" = loose). --cut emerald, round, oval or pear', True, '512x512')
def gem():
    c = S.colors; t = [TAU * i / 16 for i in range(16)]; r = 3.9; cuts = dict(emerald=[(-.72, 1), (.72, 1), (1, .72), (1, -.72), (.72, -1), (-.72, -1), (-1, -.72), (-1, .72)], round=[(math.sin(a), math.cos(a)) for a in t], oval=[(math.sin(a) * .76, math.cos(a)) for a in t], pear=[(math.sin(a) * .78 * (1 if math.cos(a) < 0 else (1 - math.cos(a) ** 2 * .45)), math.cos(a) * (1 if math.cos(a) > 0 else .82)) for a in t]); p = [(x * r, y * r) for x, y in cuts[S.a.cut]]; n = len(p); bm = bmesh.new(); ring = lambda q, k, z: [bm.verts.new((x * k, y * k, z)) for x, y in q]; mid = [((p[i][0] + p[(i + 1) % n][0]) / 2, (p[i][1] + p[(i + 1) % n][1]) / 2) for i in range(n)]
    top, star, girdle, back = ring(p, .58, 1.5), ring(mid, .84, 1.), ring(p, 1, .16), ring(p, 1, -.16); deep = ring(mid, .55, -1.7); tip = bm.verts.new((0, 0, -3)); bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        for f in ((girdle[i], girdle[j], star[i]), (star[i], top[j], top[i]), (girdle[j], star[j], top[j]), (girdle[j], top[j], star[i]), (girdle[i], back[i], back[j], girdle[j]), (back[i], deep[i], back[j]), (back[j], deep[i], deep[j]), (deep[i], tip, deep[j])): bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); o = add('g', me, material(Base_Color=c[0], Roughness=.0, IOR=1.65, Transmission_Weight=1.0, Transmission_Dispersion_Scale=.35, Specular_IOR_Level=.6)); o.rotation_euler = (math.radians(6), math.radians(-5), 0)
    if len(c) > 1 and c[1] != 'none': g = metal(c[1], .17); q = [(x * 1.045, y * 1.045, .1) for x, y in p]; wire([q], g, .2, True); wire([[(x * 1.02, y * 1.02, -.1), (x * .96, y * .96, .62), (x * .86, y * .86, .92)] for x, y in p[::max(1, n // 4)]], g, .17)
    room('#fff3e0', .5); light((-8, 9, 11), 7, 7, 1700); light((9, -2, 9), 3, 9, 700, '#eaf0ff'); light((0, 12, 6), 13, 4, 900, '#ffe9c4'); light((0, 0, -9), 9, 9, 500, '#ffffff')

# ---------- Jobs ----------
SAMPLES = dict(threads=160, evening=128, gem=256, clockwork=48, velvet=32, lattice=56) # Measured with `verify`: fine detail needs more light, plain surfaces are done at 24
class S: pass
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def options():
    p = argparse.ArgumentParser(prog='job', add_help=False); p.add_argument('recipe'); f = lambda s: [float(v) for v in s.split(',')]
    for flag, o in {'--out': dict(default='out.webp'), '--size': {}, '--colors': {}, '--seed': dict(type=int, default=0), '--scale': dict(type=float, default=1.), '--calm': dict(type=f), '--quiet': dict(type=float, default=.6), '--vignette': dict(type=float, default=.25), '--exposure': dict(type=float, default=0.), '--line': dict(type=float, default=1.), '--points': dict(type=int, default=12), '--cut': dict(default='emerald'), '--fit': dict(type=float, default=1.), '--text': {}, '--font': {}, '--svg': {}, '--mask': {}, '--recipes': {}, '--samples': dict(type=int), '--quality': dict(type=int, default=84), '--draft': dict(action='store_true')}.items(): p.add_argument(flag, **o)
    return p
def build(a, w, h):
    f, colors, _, see, _ = RECIPES[a.recipe]; clear(); S.a, S.w, S.h, S.H, S.seed, S.scale, S.exposure, S.view = a, w, h, 10 * h / w, a.seed, a.scale, 0., None
    given = a.colors.split(',') if a.colors else []; S.colors = given + colors[len(given):] if a.recipe not in ('plate', 'gem') else given or colors; S.tw = 2 * (max(700, min(2400, round(w * 1.1))) // 2); S.th = 2 * round(S.tw * h / w / 2); S.ppu = S.tw / 10; S.path = lambda p: p if os.path.isabs(p) else os.path.join(os.environ.get('ALAZIZ_CWD', os.getcwd()), p); np.random.seed(a.seed); f(); return see
def own(a):
    """Recipes from the user's own file; they see everything that is defined here."""
    if a.recipes: path = os.path.join(os.environ.get('ALAZIZ_CWD', os.getcwd()), a.recipes); exec(compile(open(path, encoding='utf-8').read(), path, 'exec'), globals())
def finish(p, a, see):
    h, w = p.shape[:2]; X, Y = np.meshgrid((np.arange(w) + .5) / w * 10 - 5, ((np.arange(h) + .5) / h - .5) * S.H)
    if not see:
        p[..., 3] = 1; light = float(rgb(S.colors[0]).mean()) > .3; dark = 1 - a.vignette * (.3 if light else 1) * step(.55, 1.25, np.hypot(X / 5, Y / (S.H / 2)) / 1.1); p[..., :3] *= dark[..., None]; k = (a.quiet * .75 * calm_mask(X, Y))[..., None]; p[..., :3] = p[..., :3] * (1 - k) + (np.median(p[..., :3], (0, 1)) * k if light else 0) # Words need a darker place on dark pictures and an even one on light pictures
    return p
def run(line):
    a = options().parse_args(shlex.split(line)); t = time.time(); own(a)
    if a.recipe not in RECIPES: raise SystemExit(f'FAIL unknown recipe {a.recipe}; try: render.sh help')
    size = (a.size or RECIPES[a.recipe][4]).lower().split('x'); w = int(size[0]); h = int(size[1]) if len(size) > 1 else w // 4
    a.samples = a.samples or SAMPLES.get(a.recipe, 24)
    if a.draft: w, h, a.samples = w // 2, h // 2, min(a.samples, 24)
    see = build(a, w, h); built = time.time() - t; p = finish(shoot(S.w, S.h, a.samples, see, S.exposure + a.exposure), a, see); out = S.path(a.out); save(p, out, 70 if a.draft else a.quality); print(f'DONE {a.out} {S.w}x{S.h} {os.path.getsize(out) // 1024}kB {time.time() - t:.1f}s (scene {built:.1f}s) {bpy.context.scene.cycles.device}')
def verify(line):
    """Compares the normal settings with a slow reference (512 samples on every pixel, a part of the picture in full size) and says how close they are."""
    a = options().parse_args(shlex.split(line)); own(a); a.samples = a.samples or SAMPLES.get(a.recipe, 24); size = (a.size or RECIPES[a.recipe][4]).lower().split('x'); w = int(size[0]); h = int(size[1]) if len(size) > 1 else w // 4; see = build(a, w, h); u, v = min(.5, 160 / w), min(.5, 110 / h); part = (.3 - min(u, .3), .3 + u, .35 - min(v, .35), .35 + v); t = time.time(); quick = shoot(S.w, S.h, a.samples, see, S.exposure, part=part); t1 = time.time() - t; t = time.time(); slow = shoot(S.w, S.h, 512, see, S.exposure, threshold=0, part=part); t2 = time.time() - t
    d = (quick[..., :3] * quick[..., 3:] - slow[..., :3] * slow[..., 3:]); e = float(np.sqrt((d ** 2).mean())); print(f'VERIFY {a.recipe} {S.w}x{S.h} (part), {a.samples} samples: {t1:.1f}s against {t2:.1f}s, {-20 * math.log10(max(e, 1e-6)):.1f} dB, mean error {e * 255:.2f} of 255 ({"same to the eye" if e * 255 < 3 else "raise --samples"})')
jobs = [j.replace('\\', '/') if os.name == 'nt' else j for j in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv else []
if not jobs or jobs[0] == 'help':
    print('HELP recipes (default colours):'); [print(f'| {n:10} {note}  [{",".join(c)}] {size}') for n, (_, c, note, _, size) in RECIPES.items()]; print('HELP options:\n| --out f.webp --size WxH --colors a,b,c --seed n --scale n --calm x,y,w,h (where text stands, fractions) --quiet 0-1 --vignette 0-1 --exposure n --line n --samples n --draft (half size, for proposals) --recipes own.py\n| verify "<job>" compares quality with a slow reference. DEVICE=cpu|gpu, THREADS=n')
else:
    check = jobs[0] == 'verify'; bad = 0
    for j in jobs[1:] if check else jobs:
        try: (verify if check else run)(j)
        except SystemExit as e: print(e if str(e).startswith('FAIL') else f'FAIL bad options in: {j}'); bad = 1
        except Exception: print('FAIL ' + j); print('| ' + traceback.format_exc().strip().replace('\n', '\n| ')); bad = 1
    sys.stdout.flush(); os._exit(bad)
