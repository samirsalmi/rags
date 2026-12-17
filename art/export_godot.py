"""Export the town, the road and the Warren for Godot: ground image, walk mask, covers and light map, no baked-in people."""
import sys, json, random, math
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageFilter
import world, art, cast as castmod
from houses import Canvas

OUT = os.path.join(HERE, '..', 'godot', 'assets', 'maps')
SPR = os.path.join(HERE, '..', 'godot', 'assets', 'sprites')
BLANK = Image.new('RGBA', (1, 1))
# a sprite's .info['kind'] is 'walk' (no collision) or 'foot' (only its base blocks)


def tag(fn, kind):
    def w(*a, **k):
        im = fn(*a, **k); im.info['kind'] = kind; return im
    return w


def render_layers(self):
    im = self.im
    solid = np.zeros((im.height, im.width), bool)
    for _, s, x, y in sorted(self.items, key=lambda t: t[0]):
        im.alpha_composite(s, (int(x), int(y)))
        k = s.info.get('kind')
        if k == 'walk' or s.width <= 1: continue
        a = np.array(s)[..., 3] > 40
        if k == 'foot':
            rows = np.nonzero(a.any(1))[0]
            if len(rows): a[:max(0, rows[-1] - 5)] = False
        x0, y0 = int(x), int(y)
        xa, ya = max(0, x0), max(0, y0)
        xb, yb = min(im.width, x0 + s.width), min(im.height, y0 + s.height)
        if xa < xb and ya < yb: solid[ya:yb, xa:xb] |= a[ya - y0:yb - y0, xa - x0:xb - x0]
    self.solid = solid
    return im


def no_people(mod):
    for n in ('person', 'char', 'build', 'pip'):
        if hasattr(mod, n): setattr(mod, n, lambda *a, **k: BLANK)
    if hasattr(mod, 'shadow'): setattr(mod, 'shadow', lambda *a, **k: BLANK)
    if hasattr(mod, 'groups'): setattr(mod, 'groups', lambda *a, **k: None)
    for n in ('CAT', 'CHICKEN', 'GOAT'):
        if hasattr(mod, n): setattr(mod, n, BLANK)


def walk_mask(path, solid, erode=3):
    m = path & ~solid
    im = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MinFilter(erode * 2 + 1))
    return im


def setup():
    world.Map.render = render_layers
    world.tree_sprite = tag(world.tree_sprite, 'foot')
    world.puddle = tag(world.puddle, 'walk')
    world.laundry_line = tag(world.laundry_line, 'walk')
    world.rug = tag(world.rug, 'walk')


# ---------------- town ----------------
def export_town():
    import town1400 as t
    no_people(t)
    t.tree_sprite = world.tree_sprite; t.puddle = world.puddle
    t.torch_post = tag(t.torch_post, 'foot'); t.banner_pole = tag(t.banner_pole, 'foot')
    holder = {}
    orig = world.Map.render
    def grab(self):
        im = orig(self); holder['m'] = self; return im
    world.Map.render = grab
    img = t.build_town1400()
    world.Map.render = orig
    m = holder['m']
    img.save(f'{OUT}/town_ground.png')
    walk_mask(t.mask_streets(), m.solid).save(f'{OUT}/town_walk.png')
    print('town', img.size)


# ---------------- road ----------------
ROAD = [(-10, 210), (120, 200), (260, 236), (400, 250), (520, 214), (640, 190), (760, 214), (900, 262), (1040, 250), (1160, 214), (1290, 200)]
RW, RH = 1280, 400


def export_road():
    from env import circle
    R = random.Random(12)
    m = world.Map(RW // 16, RH // 16)
    for ty in range(RH // 16):
        for tx in range(RW // 16): m.im.alpha_composite(world.grass_tile(tx * 7 + ty * 31), (tx * 16, ty * 16))
    yy, xx = np.mgrid[0:RH, 0:RW]
    def poly_mask(pts, w):
        mk = np.zeros((RH, RW), bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) / 3) + 1
            for i in range(n + 1):
                cx, cy = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; r = w / 2
                xa, xb, ya, yb = int(max(0, cx - r)), int(min(RW, cx + r + 1)), int(max(0, cy - r)), int(min(RH, cy + r + 1))
                if xa < xb and ya < yb: mk[ya:yb, xa:xb] |= (xx[ya:yb, xa:xb] - cx) ** 2 + (yy[ya:yb, xa:xb] - cy) ** 2 <= r * r
        return mk
    road = poly_mask(ROAD, 30)
    stream = poly_mask([(700, -10), (690, 90), (660, 190), (680, 300), (650, 410)], 26)
    bridge = road & stream
    px = m.im.load()
    sand = [art.C[c] for c in ('tan', 'tan', 'sand', 'skin2', 'tan', 'clay')]
    water = [art.C[c] for c in ('blue', 'blue', 'cyan', 'navy')]
    for y, x in zip(*np.nonzero(road | stream)):
        if stream[y, x] and not road[y, x]:
            px[x, y] = water[(x * 3 + y * 7 + (x * y) % 3) % 4] if (x + y // 2) % 9 else art.C['white']
        elif not stream[y, x]:
            px[x, y] = sand[(x * 7 + y * 13 + (x * y) % 5) % 6] if R.random() < .95 else art.C['brown']
    # stone bridge over the stream
    ys, xs = np.nonzero(bridge)
    bx0, bx1, by0, by1 = xs.min() - 4, xs.max() + 4, ys.min() - 2, ys.max() + 2
    br = Canvas(bx1 - bx0, by1 - by0 + 6)
    br.r(0, 0, br.im.width, br.im.height, 'plum'); br.r(1, 1, br.im.width - 2, br.im.height - 4, 'grey')
    for yy2 in range(2, br.im.height - 4, 4):
        for xx2 in range((yy2 // 4 % 2) * 4, br.im.width, 8): br.r(xx2 + 1, yy2, 6, 3, 'silver')
    br.r(0, 0, br.im.width, 3, 'slate'); br.r(0, br.im.height - 6, br.im.width, 3, 'slate')
    m.im.alpha_composite(br.im, (int(bx0), int(by0)))
    # reeds by the water
    for _ in range(80):
        y = R.randrange(0, RH); xs_ = np.nonzero(stream[y])[0]
        if len(xs_) == 0: continue
        x = R.choice([xs_.min() - R.randrange(1, 6), xs_.max() + R.randrange(1, 6)])
        if 0 <= x < RW and not road[y, x]:
            for k in range(R.randrange(3, 7)): px[x, max(0, y - k)] = art.C['forest' if k < 2 else 'leaf']
    occ = road | stream
    def free(x, y, w, h, pad=4):
        return 0 <= x and 0 <= y and x + w < RW and y + h < RH and not occ[max(0, y - pad):y + h + pad, max(0, x - pad):x + w + pad].any()
    # fields with crop rows and fences
    for (fx, fy, fw, fh, crop) in [(140, 260, 200, 100, 'gold'), (820, 300, 220, 80, 'leaf'), (360, 40, 180, 120, 'gold'), (1000, 40, 200, 110, 'leaf')]:
        cv = Canvas(fw, fh); cv.r(0, 0, fw, fh, 'brown')
        for ry in range(3, fh - 2, 5):
            cv.r(0, ry, fw, 2, 'plum')
            for rx in range(1, fw, 2): cv.p(rx, ry - 1, crop if (rx + ry) % 3 else ('yellow' if crop == 'gold' else 'green'))
        m.im.alpha_composite(cv.im, (fx, fy)); occ[fy:fy + fh, fx:fx + fw] = True
        m.put(world.fence(fw // 12 + 1), fx - 2, fy + fh - 4)
    for x, y in [(330, 150), (560, 320), (960, 160)]: m.put(art.HAY, x, y)
    # signposts at both ends, and a milestone halfway
    def sign(text_cols):
        sp = Canvas(40, 26); sp.r(18, 4, 3, 22, 'brown'); sp.r(2, 2, 34, 9, 'plum'); sp.r(3, 3, 32, 7, 'clay'); sp.r(3, 3, 32, 1, 'tan')
        for i in range(text_cols): sp.r(6 + i * 5, 6, 3, 1, 'plum')
        return sp.im
    m.put(tag(lambda: sign(5), 'foot')(), 40, 160)
    m.put(tag(lambda: sign(4), 'foot')(), 1210, 160)
    ms = Canvas(10, 14); ms.r(0, 2, 10, 12, 'plum'); ms.r(1, 3, 8, 10, 'grey'); ms.r(1, 3, 8, 2, 'silver'); circle(ms, 5, 2, 4, 'plum'); circle(ms, 5, 2, 3, 'grey')
    m.put(ms.im, 600, 232)
    # woods: dense trees on both sides, thicker towards the Warren end
    for i in range(700):
        x, y = R.randrange(-8, RW), R.randrange(-14, RH - 10)
        if not free(x, y + 14, 16, 8, 6): continue
        dens = .35 + .5 * (x / RW)
        if R.random() > dens: continue
        m.put(world.tree_sprite(x * 3 + y), x, y); occ[y + 14:y + 24, x:x + 16] = True
    for _ in range(40):
        x, y = R.randrange(0, RW), R.randrange(0, RH)
        if free(x, y, 8, 6): rk = Canvas(8, 6); rk.r(0, 1, 8, 5, 'plum'); rk.r(1, 1, 6, 4, 'grey'); rk.r(1, 1, 5, 1, 'silver'); m.put(rk.im, x, y)
    img = m.render()
    img.save(f'{OUT}/road_ground.png')
    verge = Image.fromarray((road * 255).astype('uint8')).filter(ImageFilter.MaxFilter(13))
    path = (np.array(verge) > 0) & ~(stream & ~road)
    walk_mask(path, m.solid, 2).save(f'{OUT}/road_walk.png')
    print('road', img.size)


# ---------------- warren ----------------
def export_warren():
    import warren_dark as wd
    no_people(world)
    holder = {}
    orig = world.Map.render
    def grab(self):
        im = orig(self); holder['m'] = self; return im
    world.Map.render = grab
    # rebuild the lighting pieces separately: ground lit, covers lit, light map
    src = open(HERE + '/warren_dark.py').read()
    a = src.index("    over_a = np.array(over)[..., 3:4] / 255.")
    b = src.index("    return out")
    patched = src[:a] + '''    over_np = np.array(over).astype(float)
    base = np.array(img).astype(float)
    ground = base.copy(); ground[..., :3] = base[..., :3] * light
    cov = over_np.copy(); cov[..., :3] = over_np[..., :3] * light * .55
    gim = Image.fromarray(np.clip(ground, 0, 255).astype('uint8'))
    for (x, y, r) in lamps: gim.alpha_composite(lantern(), (int(x - 4), int(y - 10)))
    g = np.zeros((H3, W3))
    for (x, y, r) in lamps + [(cx, cy - 2, 40)]:
        d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2); g += np.clip(1 - d / 12, 0, 1) ** 2 * .5
    ga = np.array(gim).astype(float); ga[..., :3] += g[..., None] * np.array([255, 170, 80])
    out = (Image.fromarray(np.clip(ga, 0, 255).astype('uint8')), Image.fromarray(np.clip(cov, 0, 255).astype('uint8')),
           Image.fromarray(np.clip(light / 1.35 * 255, 0, 255).astype('uint8'), 'RGB'), lamps)
''' + src[b:]
    ns = {'__file__': os.path.join(HERE, 'warren_dark.py')}
    exec(compile(patched.replace("if __name__ == '__main__':", "if False:"), 'wd', 'exec'), ns)
    ground, covers, lightmap, lamps = ns['build']()
    world.Map.render = orig
    m = holder['m']
    ground.save(f'{OUT}/warren_ground.png'); covers.save(f'{OUT}/warren_covers.png'); lightmap.save(f'{OUT}/warren_light.png')
    walk_mask(world.path_mask(), m.solid).save(f'{OUT}/warren_walk.png')
    print('warren', ground.size, len(lamps), 'lamps')


# ---------------- cast sprites ----------------
def export_cast():
    import importlib; importlib.reload(castmod)
    names = ['Old Mags', 'Hob', 'Quiet Nell', 'Sim', 'Brack', 'Wren', 'Lina', 'Teo', 'Reeve Halden', 'Ledger clerk']
    sheet = Image.new('RGBA', (16 * (len(names) + 1), 24))
    for i, n in enumerate(names): sheet.alpha_composite(castmod.build(n, castmod.CAST[n]), (i * 16, 0))
    sheet.alpha_composite(castmod.pip(), (len(names) * 16, 14))
    sheet.save(f'{SPR}/cast.png')
    print('cast', names + ['Pip'])


if __name__ == '__main__':
    import os; os.makedirs(OUT, exist_ok=True)
    export_cast()
    setup()
    export_town()
    export_road()
    export_warren()
