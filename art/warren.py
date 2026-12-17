"""The Warren, laid out to be read at a glance on a phone.

The layout follows a few rules borrowed from how other top-down games build
their towns (see docs/map-layout.md):

- one centre: Mags's fire in the square, where the main road from the gate ends;
- a clear road hierarchy: the main road and the market lane are light and wide,
  side lanes are narrower and a shade darker, and every lane joins another, so
  there are loops and no dead ends;
- a district for each mentor, each with one landmark you can see from the lane:
  Brack's gate and watchtower (north), Wren's market stalls (west), Nell's
  washing yard (north-east), Hob's scrap heap (east), Sim's ditch and drain
  (south);
- shacks stand in rows facing the lanes, with quiet back yards behind them, and
  each quarter has its own roof colour;
- the ground you can walk on is always the light ground, and it is never hidden
  under roofs; only washing lines hang over two lanes, and they fade around Bram;
- lamps light the main routes only, so at a glance the lit path is the way.

build() returns the lit ground, the covers (washing lines), the light map and
the walk mask, all the size of the map.
"""
import random, sys, math
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageFilter
from art import C, BARREL, CRATE
from houses import Canvas
from env import circle, campfire, cook_pot, junk_pile, wagon, patched_tent, bedroll
import world
from world import tree_sprite, fence, bench, well, laundry_line, RAINBARREL, stall_rickety, fish_rack, rug, puddle, \
    CHICKEN, CAT, GOAT, SACK, POT, WOOD, BASKET, PLANT, lean_to

W, H = 56 * 16, 40 * 16

# ---------------- layout (pixels) ----------------
# Lanes: polyline, width, kind ('main' is the light, wide road; 'side' the rest).
MAIN_X = 448
LANES = [
    ([(MAIN_X, -10), (MAIN_X, 60), (MAIN_X - 4, 160), (MAIN_X + 2, 250), (MAIN_X, 330), (MAIN_X + 4, 420), (MAIN_X - 2, 500), (MAIN_X, 556)], 44, 'main'),  # gate to the ditch
    ([(40, 334), (130, 326), (220, 332), (348, 328), (548, 330), (640, 336), (730, 326), (884, 332)], 40, 'main'),     # market lane, west to Hob's yard
    ([(56, 112), (180, 106), (300, 114), (MAIN_X, 110), (600, 104), (720, 112), (840, 108)], 28, 'side'),            # wall lane, inside the palisade
    ([(56, 226), (150, 216), (268, 224), (MAIN_X, 216), (540, 224), (634, 214), (740, 224), (840, 218)], 32, 'side'),  # north lane (Nell's washing east)
    ([(56, 436), (160, 444), (266, 436), (MAIN_X, 444), (550, 436), (630, 444), (740, 434), (840, 442)], 32, 'side'),  # south lane
    ([(56, 552), (170, 546), (300, 554), (MAIN_X, 548), (560, 556), (700, 548), (840, 554)], 28, 'side'),            # ditch lane (Sim)
    ([(56, 112), (60, 220), (50, 330), (58, 440), (56, 552)], 28, 'side'),                                            # west edge lane
    ([(840, 108), (846, 218), (838, 300)], 28, 'side'),                                                               # east edge lane, north half
    ([(840, 360), (846, 442), (840, 554)], 28, 'side'),                                                               # east edge lane, south half
    ([(268, 224), (258, 280), (266, 330), (276, 436)], 22, 'side'),                                                   # west cut-through
    ([(634, 214), (626, 270), (636, 330), (630, 444)], 22, 'side'),                                                   # east cut-through
]
SQUARE = (MAIN_X, 330, 100, 60)          # Mags's square: centre x, y, radius x, y
HOB_YARD = (770, 268, 896, 396)           # x0, y0, x1, y1 of the scrap yard, open ground
PALISADE_Y = 58                          # top of the stake wall; the gate is the main road's gap
GATE = (MAIN_X - 24, MAIN_X + 24)
DITCH_Y = 596                            # centre of the drainage ditch along the south edge
DRAIN_X = 610                            # where the town drain empties into the ditch

# Roof colours by quarter (Lynch's districts): one colour each so you know where you are.
ROOFS = {
    'nw': ('wine', 'red', 'peach'),       # Wren's market quarter
    'ne': ('navy', 'blue', 'cyan'),       # Nell's washing quarter
    'sw': ('forest', 'leaf', 'green'),    # the goat yards
    'se': ('brown', 'clay', 'tan'),       # Sim's end, by the ditch
}


def quarter(x, y):
    return ('n' if y < SQUARE[1] else 's') + ('w' if x < MAIN_X else 'e')


def poly_mask(pts, w):
    m = np.zeros((H, W), bool)
    yy, xx = np.mgrid[0:H, 0:W]
    r = w / 2
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 3) + 1
        for i in range(n + 1):
            cx, cy = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            xa, xb, ya, yb = int(max(0, cx - r)), int(min(W, cx + r + 1)), int(max(0, cy - r)), int(min(H, cy + r + 1))
            if xa < xb and ya < yb:
                m[ya:yb, xa:xb] |= (xx[ya:yb, xa:xb] - cx) ** 2 + (yy[ya:yb, xa:xb] - cy) ** 2 <= r * r
    return m


def masks():
    """main: light main roads and the square; side: the narrower lanes; open: everything you can walk on."""
    yy, xx = np.mgrid[0:H, 0:W]
    main = np.zeros((H, W), bool); side = np.zeros((H, W), bool)
    for pts, w, kind in LANES:
        (main if kind == 'main' else side).__ior__(poly_mask(pts, w))
    cx, cy, rx, ry = SQUARE
    main |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    x0, y0, x1, y1 = HOB_YARD
    yard = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    yard &= ((xx - (x0 + x1) / 2) / ((x1 - x0) / 2 + 30)) ** 2 + ((yy - (y0 + y1) / 2) / ((y1 - y0) / 2 + 8)) ** 2 <= 1.15
    side |= yard
    side &= ~main
    return main, side, main | side


# ---------------- sprites ----------------
def shack(seed, roof, w=None, h=None):
    """A plank shack facing the lane: a tin or tarp roof in the quarter's colour, a curtained door."""
    R = random.Random(seed)
    w = w or R.choice([32, 40, 48, 56]); h = h or R.choice([36, 40, 44])
    cv = Canvas(w + 4, h + 4)
    roof_h = R.randrange(13, 17)
    tilt = R.choice([-2, 0, 0, 2])
    for x in range(w + 4):
        top = max(0, 2 + (tilt * x) // (w + 4) + abs(tilt))
        cv.r(x, top, 1, roof_h - top + 2, roof[1]); cv.p(x, top, 'plum')
        if x % 6 == 0: cv.r(x, top + 1, 1, roof_h - top, roof[0])
        if x % 6 == 2: cv.p(x, top + 1, roof[2])
    cv.r(0, roof_h + 2, w + 4, 2, 'plum')
    if R.random() < .5:                                                   # one patch on the roof
        x = R.randrange(4, w - 6); cv.r(x, 5, 6, 4, R.choice(['tan', 'slate', 'sand'])); cv.r(x, 5, 6, 1, 'plum')
    cv.r(2, roof_h + 4, w, h - roof_h - 4, 'plum')                       # plank wall, calm: two plank tones
    for x in range(3, w + 1, 4):
        c = 'clay' if (x // 4 + seed) % 3 else 'brown'
        cv.r(x, roof_h + 4, 3, h - roof_h - 5, c); cv.r(x, roof_h + 4, 1, h - roof_h - 5, 'tan' if c == 'clay' else 'clay')
    cv.r(2, roof_h + 4, w, 2, 'plum')
    dx = R.randrange(6, w - 14)                                           # doorway with a cloth curtain
    cv.r(dx, h - 18, 10, 18, 'plum'); cv.r(dx + 1, h - 17, 8, 17, 'ink')
    cur = R.choice(['wine', 'navy', 'rose', 'gold', 'leaf'])
    cv.r(dx + 1, h - 17, 4, 15, cur); cv.r(dx + 1, h - 17, 8, 2, cur)
    if w > 36:                                                            # small window
        wx = dx + 14 if dx + 22 < w else dx - 12
        cv.r(wx, roof_h + 9, 8, 7, 'plum'); cv.r(wx + 1, roof_h + 10, 6, 5, 'night')
        if R.random() < .6: cv.r(wx + 2, roof_h + 11, 4, 3, 'gold')
    cv.r(0, h + 1, w + 4, 3, (24, 20, 37, 60))
    return cv.im


def palisade(width, gate):
    """A wall of sharpened stakes along the north edge, with a gap for the road."""
    cv = Canvas(width, 30)
    R = random.Random(3)
    for x in range(0, width, 5):
        if gate[0] - 3 <= x <= gate[1] - 2: continue
        hgt = R.randrange(24, 29); top = 30 - hgt
        cv.r(x, top + 2, 5, hgt - 2, 'plum'); cv.r(x + 1, top + 2, 3, hgt - 3, 'brown'); cv.r(x + 1, top + 2, 1, hgt - 3, 'clay')
        cv.p(x + 2, top, 'plum'); cv.r(x + 1, top + 1, 3, 1, 'plum'); cv.p(x + 2, top + 1, 'tan')
    for y in (10, 22):                                                    # cross rails
        for x in range(0, width):
            if gate[0] - 3 <= x <= gate[1] + 2: continue
            if x % 5: cv.p(x, y, 'plum')
    return cv.im


def watchtower():
    """Brack's lookout by the gate: four posts, a platform, a little roof. Seen from the whole north lane."""
    cv = Canvas(40, 76)
    for x in (4, 33):
        cv.r(x, 20, 4, 56, 'plum'); cv.r(x + 1, 20, 2, 55, 'brown'); cv.r(x + 1, 20, 1, 55, 'clay')
    for y in (40, 58):                                                    # braces
        for i in range(29): cv.p(6 + i, y + i // 3, 'plum'); cv.p(6 + i, y + 9 - i // 3, 'plum')
    cv.r(0, 24, 40, 6, 'plum'); cv.r(1, 25, 38, 4, 'clay'); cv.r(1, 25, 38, 1, 'tan')      # platform
    for x in range(2, 38, 4): cv.r(x, 16, 2, 8, 'brown')                                    # railing
    cv.r(0, 15, 40, 2, 'plum')
    for i in range(12):                                                   # pointed roof
        hw = 4 + i * 16 // 12
        cv.r(20 - hw, 2 + i, 2 * hw, 1, 'wine' if i % 3 else 'plum'); cv.p(20 - hw, 2 + i, 'plum'); cv.p(19 + hw, 2 + i, 'plum')
    cv.r(19, 0, 2, 3, 'plum')
    cv.r(26, 4, 9, 6, 'plum'); cv.r(27, 5, 7, 4, 'gold'); cv.p(29, 6, 'wine')               # a little rag flag
    cv.r(2, 74, 36, 2, (24, 20, 37, 70))
    return cv.im


def lamp_post():
    cv = Canvas(12, 34)
    cv.r(5, 8, 2, 25, 'plum'); cv.r(6, 8, 1, 24, 'brown'); cv.r(2, 31, 8, 3, 'plum')
    cv.r(2, 6, 9, 2, 'plum')
    cv.r(1, 8, 5, 8, 'ink'); cv.r(2, 9, 3, 6, 'orange'); cv.r(2, 10, 3, 2, 'yellow'); cv.p(3, 10, 'white')
    return cv.im


def scrap_heap():
    """Hob's mountain of scrap: the one tall pile in the Warren, with a wheel on top."""
    R = random.Random(14)
    cv = Canvas(80, 64)
    for i in range(46):
        hw = int((i / 46) ** .7 * 38)
        cv.r(40 - hw, 12 + i, 2 * hw, 1, 'plum')
    for _ in range(170):
        y = R.randrange(14, 56); span = int(((y - 12) / 46) ** .7 * 36)
        x = R.randrange(40 - span, 40 + span + 1)
        k = R.random()
        if k < .3: cv.r(x - 4, y, 8, 2, 'brown'); cv.r(x - 4, y, 8, 1, 'clay')
        elif k < .5: cv.r(x - 2, y, 5, 3, 'slate'); cv.r(x - 2, y, 5, 1, 'grey')
        elif k < .62: cv.r(x - 2, y, 5, 2, R.choice(['wine', 'navy', 'leaf', 'purple'])); cv.p(x - 2, y + 1, 'plum')
        elif k < .75: cv.r(x - 1, y, 3, 2, 'silver')
        else: cv.p(x, y, 'tan')
    circle(cv, 40, 12, 10, 'plum'); circle(cv, 40, 12, 8, 'brown'); circle(cv, 40, 12, 6, 'plum'); circle(cv, 40, 12, 2, 'clay')
    for a in range(0, 360, 45):
        cv.p(40 + int(7 * math.cos(math.radians(a))), 12 + int(7 * math.sin(math.radians(a))), 'clay')
    cv.r(6, 58, 68, 4, (24, 20, 37, 70))
    return cv.im


def drain_mouth():
    """The stone mouth of the town drain, spilling into the ditch: Sim's way under the town."""
    cv = Canvas(40, 34)
    cv.r(0, 4, 40, 26, 'plum')
    for row in range(6):
        o = (row % 2) * 4
        for x in range(-4 + o, 40, 8):
            x0, x1 = max(1, x), min(39, x + 7)
            if x1 > x0: cv.r(x0, 5 + row * 4, x1 - x0, 3, 'grey'); cv.r(x0, 5 + row * 4, x1 - x0, 1, 'silver')
    for i in range(10):
        hw = int((100 - (i - 10) ** 2) ** .5 * 1.1)
        cv.r(20 - hw, 14 + i, 2 * hw, 1, 'ink')
    cv.r(9, 24, 22, 6, 'ink')
    for x in range(11, 30, 3): cv.r(x, 14, 1, 16, 'slate')                                 # rusty bars, one bent
    cv.r(23, 14, 1, 8, 'ink'); cv.p(24, 22, 'slate')
    cv.r(10, 28, 20, 2, 'blue'); cv.p(14, 28, 'cyan'); cv.p(22, 29, 'cyan')
    return cv.im


def rat():
    cv = Canvas(8, 4)
    cv.r(1, 1, 5, 2, 'slate'); cv.p(6, 1, 'grey'); cv.p(0, 2, 'plum'); cv.p(6, 2, 'ink')
    return cv.im


def scribe_table():
    """Wren's table among the stalls: paper, an ink pot, a quill."""
    cv = Canvas(30, 22)
    cv.r(0, 6, 30, 10, 'plum'); cv.r(1, 7, 28, 7, 'brown'); cv.r(1, 7, 28, 2, 'clay')
    cv.r(4, 4, 9, 5, 'plum'); cv.r(5, 5, 7, 3, 'sand'); cv.r(6, 6, 5, 1, 'ink')
    cv.r(16, 3, 7, 6, 'plum'); cv.r(17, 4, 5, 4, 'white'); cv.r(18, 5, 3, 1, 'slate')
    cv.r(24, 5, 3, 3, 'ink'); cv.r(25, 1, 1, 4, 'white')
    cv.r(2, 16, 2, 6, 'brown'); cv.r(26, 16, 2, 6, 'brown')
    return cv.im


def sign_board(cols):
    sp = Canvas(36, 24); sp.r(16, 8, 3, 16, 'brown'); sp.r(2, 0, 32, 10, 'plum'); sp.r(3, 1, 30, 8, 'clay'); sp.r(3, 1, 30, 1, 'tan')
    for i in range(cols): sp.r(6 + i * 5, 4, 3, 1, 'plum')
    return sp.im


def veg_patch(sd, w=34, h=18):
    rr = random.Random(sd); cv = Canvas(w, h)
    cv.r(0, 0, w, h, 'plum'); cv.r(1, 1, w - 2, h - 2, 'brown')
    for yy in range(3, h - 1, 4):
        for xx in range(2, w - 2, 3): cv.p(xx, yy, rr.choice(['leaf', 'green', 'forest'])); cv.p(xx, yy - 1, 'leaf')
    return cv.im


def lantern():
    cv = Canvas(9, 16)
    cv.r(0, 0, 9, 2, 'brown'); cv.r(4, 2, 1, 4, 'ink')
    cv.r(2, 6, 5, 8, 'ink'); cv.r(3, 7, 3, 6, 'orange'); cv.r(3, 8, 3, 3, 'yellow'); cv.p(4, 9, 'white'); cv.r(2, 14, 5, 1, 'ink')
    return cv.im


# ---------------- build ----------------
class Scene:
    """Sprites sorted by their feet; each one is 'block' (all of it is solid), 'foot' (only its base) or 'walk' (none)."""
    def __init__(self):
        self.items = []; self.cover = []

    def put(self, sp, x, y, kind='block', z=None):
        self.items.append((y + sp.height if z is None else z, sp, int(x), int(y), kind))

    def render(self, base):
        im = base.copy(); solid = np.zeros((H, W), bool)
        for _, s, x, y, kind in sorted(self.items, key=lambda t: t[0]):
            im.alpha_composite(s, (x, y)) if 0 <= x and 0 <= y and x + s.width <= W and y + s.height <= H else _paste(im, s, x, y)
            if kind == 'walk': continue
            a = np.array(s)[..., 3] > 100
            if kind == 'foot':
                rows = np.nonzero(a.any(1))[0]
                if len(rows): a[:max(0, rows[-1] - 5)] = False
            xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + s.width), min(H, y + s.height)
            if xa < xb and ya < yb: solid[ya:yb, xa:xb] |= a[ya - y:yb - y, xa - x:xb - x]
        return im, solid


def _paste(im, s, x, y):
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + s.width), min(H, y + s.height)
    if xa < xb and ya < yb: im.alpha_composite(s.crop((xa - x, ya - y, xb - x, yb - y)), (xa, ya))


def ground_image(main, side, R):
    """Dark, calm dirt off the lanes; light, calm dirt on them; a crisp worn edge between."""
    yy, xx = np.mgrid[0:H, 0:W]
    noise = np.random.default_rng(5).random((H, W))
    col = lambda c: np.array(C[c][:3], np.uint8)
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = col('brown')
    img[noise < .06] = col('plum'); img[(noise > .94)] = col('clay')
    # grass beyond the palisade and along the outer edge
    grass = (yy < PALISADE_Y + 22) | (xx < 22) | (xx > W - 22) | (yy > DITCH_Y + 14)
    g = np.zeros((H, W, 3), np.uint8); g[:] = col('leaf'); g[noise < .08] = col('forest'); g[noise > .95] = col('green')
    img[grass] = g[grass]
    # the ditch: a strip of water with muddy banks, crossed by a plank bridge on the main road
    ditch = np.abs(yy - DITCH_Y - 3 * np.sin(xx / 40.0)) < 7
    bank = (np.abs(yy - DITCH_Y - 3 * np.sin(xx / 40.0)) < 11) & ~ditch
    img[bank] = col('plum')
    w_ = np.zeros((H, W, 3), np.uint8); w_[:] = col('navy'); w_[noise > .9] = col('blue'); w_[(noise > .985)] = col('cyan')
    img[ditch] = w_[ditch]
    # lanes: side lanes one shade darker than the main road and square
    lane = main | side
    s_ = np.zeros((H, W, 3), np.uint8); s_[:] = col('skin2'); s_[noise < .07] = col('clay'); s_[noise > .96] = col('tan')
    m_ = np.zeros((H, W, 3), np.uint8); m_[:] = col('tan'); m_[noise < .06] = col('skin2'); m_[noise > .95] = col('sand')
    img[side] = s_[side]; img[main] = m_[main]
    # wheel ruts down the main road
    for rx in (MAIN_X - 9, MAIN_X + 8):
        rut = (np.abs(xx - rx) < 1) & main & (yy < SQUARE[1] - 64) & (noise < .8)
        img[rut] = col('skin2')
    # worn edge: two pixels of darker dirt with pebbles, so the lane's outline is crisp
    er = np.array(Image.fromarray((lane * 255).astype('uint8')).filter(ImageFilter.MinFilter(5))) > 0
    edge = lane & ~er
    img[edge] = col('clay')
    outer = np.array(Image.fromarray((lane * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) > 0
    rim = outer & ~lane & ~grass
    img[rim] = col('plum')
    pebble = edge & (noise > .9)
    img[pebble] = col('grey')
    # the square: a ring of packed sand round the fire
    cx, cy, rx, ry = SQUARE
    d = ((xx - cx) / 46) ** 2 + ((yy - cy) / 28) ** 2
    img[(d < 1) & main & (noise > .5)] = col('sand')
    return Image.fromarray(img).convert('RGBA')


def build():
    R = random.Random(41)
    main, side, lane = masks()
    base = ground_image(main, side, R)
    S = Scene()
    occ = lane.copy()                        # nothing is placed on a lane
    occ |= np.array(Image.fromarray((lane * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) > 0
    cx, cy, rx, ry = SQUARE

    def free(x, y, w, h, pad=1):
        x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad)
        return x0 >= 0 and x1 <= W and not occ[y0:y1, x0:x1].any()

    def take(x, y, w, h):
        occ[max(0, y):min(H, y + h), max(0, x):min(W, x + w)] = True

    # --- edges: palisade with the gate, trees outside it and round the rim ---
    S.put(palisade(W, GATE), 0, PALISADE_Y, kind='block'); take(0, PALISADE_Y, W, 30)
    S.put(watchtower(), GATE[1] + 10, PALISADE_Y - 44, kind='foot'); take(GATE[1] + 10, PALISADE_Y - 44, 40, 76)
    for x in list(range(-10, GATE[0] - 30, 30)) + list(range(GATE[1] + 60, W, 30)):
        S.put(tree_sprite(x), x + R.randrange(-5, 6), R.randrange(-16, 4), kind='foot')
    for y in range(PALISADE_Y + 34, DITCH_Y, 34):
        for x in (-12, W - 16):
            S.put(tree_sprite(x + y), x + R.randrange(-3, 4), y + R.randrange(-4, 5), kind='foot')
    for x in range(-10, W, 30):
        S.put(tree_sprite(x * 7), x + R.randrange(-5, 6), DITCH_Y + 16 + R.randrange(0, 10), kind='foot')
    S.put(sign_board(5), MAIN_X - 58, PALISADE_Y - 26, kind='foot')
    take(0, 0, W, PALISADE_Y + 30); take(0, 0, 24, H); take(W - 24, 0, 24, H); take(0, DITCH_Y - 12, W, H)

    # --- landmarks ---
    # Mags's square: the fire, her wagon, benches round it, the well
    S.put(campfire(0), cx - 12, cy - 18, kind='block'); S.put(cook_pot(), cx - 11, cy - 32, kind='foot')
    S.put(wagon(), cx + 34, cy - 58, kind='foot')
    for (dx, dy) in [(-62, -8), (-48, 24), (20, 26)]: S.put(bench(), cx + dx, cy + dy, kind='foot')
    S.put(well(), cx - 80, cy - 52, kind='foot')
    for (dx, dy) in [(60, 6), (66, 14)]: S.put(BARREL, cx + dx, cy + dy, kind='foot')
    S.put(CRATE, cx + 54, cy + 20, kind='foot')
    S.put(rug(4), cx - 30, cy + 34, kind='walk', z=0)
    # Hob's yard: the scrap heap, junk round it, a cart, a fence on the far side
    hx0, hy0, hx1, hy1 = HOB_YARD
    S.put(scrap_heap(), hx0 + 36, hy0 - 10, kind='foot')
    for (x, y) in [(hx0 + 10, hy0 + 64), (hx0 + 70, hy0 + 92), (hx0 + 20, hy0 + 104)]: S.put(junk_pile(x + y), x, y, kind='foot')
    S.put(world.cart(), hx0 + 74, hy0 + 30, kind='foot')
    # Wren's market: bright stalls on the market lane's north side, west of the square, and her table
    stall_xs = [96, 148, 296, 344]
    for i, x in enumerate(stall_xs):
        s = stall_rickety(70 + i); S.put(s, x, 330 - 20 - s.height + 2, kind='block'); take(x, 330 - 20 - s.height, s.width, s.height)
    S.put(scribe_table(), 200, 330 - 20 - 22, kind='block'); take(200, 330 - 42, 30, 22)
    S.put(patched_tent(9, ('wine', 'red', 'plum')), 192, 330 - 20 - 36 - 22, kind='block'); take(192, 330 - 78, 48, 36)
    # Sim's ditch: the drain mouth and its rats
    S.put(drain_mouth(), DRAIN_X - 20, DITCH_Y - 30, kind='block')
    for (x, y) in [(DRAIN_X + 24, DITCH_Y - 18), (DRAIN_X - 34, DITCH_Y - 16), (DRAIN_X + 40, DITCH_Y - 14)]: S.put(rat(), x, y, kind='walk')
    # Brack's post at the gate: a bench and a brazier against the palisade
    S.put(bench(), MAIN_X - 72, PALISADE_Y + 24, kind='foot')
    S.put(campfire(1), MAIN_X + 34, PALISADE_Y + 30, kind='block')

    # --- shack rows: each faces the lane below it, in its quarter's colour ---
    seed = 900
    rows = []
    occ_lane = np.array(Image.fromarray((lane * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) > 0
    for pts, w, kind in LANES:
        if abs(pts[0][1] - pts[-1][1]) > 40: continue        # north-south lanes have no row of their own
        y_lane = lambda x: np.interp(x, [p[0] for p in pts], [p[1] for p in pts])
        rows.append((pts, w, y_lane))
    for pts, w, y_lane in rows:
        x = pts[0][0] - 10
        while x < pts[-1][0]:
            sw = R.choice([40, 48, 56]); sh = R.choice([38, 42, 46])
            y0_ = int(y_lane(x + sw / 2) - w / 2 - 24)                    # the shack's feet sit on the lane's edge
            tops = [y0_ + int(np.argmax(occ_lane[y0_:y0_ + 48, c])) for c in range(max(0, x), min(W, x + sw + 4)) if occ_lane[y0_:y0_ + 48, c].any()]
            if not tops:
                x += 6; continue
            front = min(tops) - 1
            y = front - (sh + 4) + 2
            if not free(x, y, sw + 4, sh + 1, pad=0) or not free(x, y - 2, sw + 4, 4):
                x += 6; continue
            s = shack(seed, ROOFS[quarter(x + sw / 2, front)], sw, sh); seed += 1
            S.put(s, x, y, kind='block'); take(x - 1, y, sw + 6, sh + 4)
            if R.random() < .45:                                          # an upper storey built on top, if there is room
                tw = max(32, sw - R.choice([0, 8, 16])); th = R.choice([30, 34]); tx = x + R.randrange(0, sw - tw + 1)
                ty = y - th + 12
                if free(tx, ty, tw + 4, th - 14, pad=1):
                    S.put(shack(seed + 5000, ROOFS[quarter(x + sw / 2, front)], tw, th), tx, ty, kind='block', z=y + 1); take(tx, ty, tw + 4, th - 8)
            rows_done = R.random()
            if rows_done < .4: S.put(R.choice([BARREL, RAINBARREL, CRATE, SACK, POT]), x + R.choice([2, sw - 10]), front - 10, kind='foot')
            x += sw + 4 + (R.randrange(10, 16) if R.random() < .18 else R.randrange(0, 3))

    # --- back yards: quiet, a few gardens, tents, washing, a goat pen ---
    # goat pen in the south-west yard
    S.put(fence(6), 80, 470, kind='block'); take(76, 462, 60, 60)
    for (x, y) in [(86, 482), (110, 488)]: S.put(GOAT, x, y, kind='walk')
    smalls = [lambda sd: veg_patch(sd, 40, 22), lambda sd: lean_to(sd), lambda sd: lean_to(sd + 1),
              lambda sd: patched_tent(sd, random.Random(sd).choice([('clay', 'tan', 'brown'), ('navy', 'blue', 'night'), ('forest', 'leaf', 'deep')])),
              lambda sd: junk_pile(sd)]
    # low fences along the back of some lanes, so each block's edge reads
    for pts, w, y_lane in rows:
        for x in range(pts[0][0] + 20, pts[-1][0] - 60, 74):
            if R.random() < .45: continue
            n = R.choice([3, 4, 5]); fy = int(y_lane(x + n * 4) + w / 2) + 3
            if free(x, fy, n * 8 + 2, 14, pad=1): S.put(fence(n), x, fy, kind='block'); take(x, fy, n * 8 + 2, 14)
    cands = [(x, y) for y in range(PALISADE_Y + 30, DITCH_Y - 20, 4) for x in range(24, W - 60, 4)]
    R.shuffle(cands); got = 0
    for (x, y) in cands:
        if got >= 14: break
        t = tree_sprite(x * 3 + y)
        if not free(x + 6, y + 18, 16, 16, pad=2): continue
        S.put(t, x, y, kind='foot'); take(x + 6, y + 18, 16, 16); got += 1
    R.shuffle(cands); got = 0
    for (x, y) in cands:
        if got >= 30: break
        sp = R.choice(smalls)(seed); seed += 1
        if not free(x, y, sp.width, sp.height, pad=3): continue
        S.put(sp, x, y, kind='block' if sp.height > 14 else 'walk'); take(x, y, sp.width, sp.height); got += 1
    for (x, y) in [(300, 256), (560, 470), (150, 410)]: S.put(fish_rack(), x, y, kind='foot') if free(x, y, 36, 26) else None
    # a few living things on the lanes (no collision)
    for (x, y) in [(cx - 40, cy + 40), (300, 340), (700, 446), (520, 226)]: S.put(CHICKEN, x, y, kind='walk')
    for (x, y) in [(330, 120), (640, 560)]: S.put(CAT, x, y, kind='walk')
    for (x, y) in [(MAIN_X + 10, 190), (240, 446)]: S.put(puddle(x), x, y, kind='walk', z=0)

    # --- lamps on the main road and the market lane only ---
    lamps = []
    for y in range(150, 540, 70):
        if abs(y - cy) < ry + 6: continue
        side_ = -1 if (y // 70) % 2 else 1
        x = MAIN_X + side_ * 30 - 6
        lamps.append((x, y))
    for x in range(110, 820, 90):
        if abs(x - cx) < rx + 10: continue
        lamps.append((x, 330 + 24))
    lamps += [(cx - 92, cy - 4), (cx + 88, cy - 2)]
    lamp_pts = []
    for (x, y) in lamps:
        S.put(lamp_post(), x, y - 34, kind='foot'); lamp_pts.append((x + 3, y - 20))

    img, solid = S.render(base)

    # --- covers: washing strung across Nell's lane and the south lane, fading round Bram in the game ---
    covers = Image.new('RGBA', (W, H))
    for (x, y, w) in [(500, 196, 70), (580, 192, 80), (680, 196, 74), (760, 194, 60), (300, 418, 70), (560, 416, 64)]:
        covers.alpha_composite(laundry_line(w, x + y), (x, y))
    for (x, y) in [(500, 196), (570, 196), (580, 192), (660, 192), (680, 196), (754, 196), (760, 194), (820, 194)]:
        pole = Canvas(3, 36); pole.r(0, 0, 3, 36, 'plum'); pole.r(1, 0, 1, 35, 'brown')
        img.alpha_composite(pole.im, (x - 1, y)) if y + 36 < H else None

    # --- light: a warm evening, brighter round the fire and the lamps ---
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    light = np.ones((H, W, 3)) * np.array([.80, .74, .80])
    day = np.clip(1 - (yy - 40) / 80, 0, 1)[..., None]
    light = light * (1 - day) + np.array([1., .97, .92]) * day

    def pool(x, y, r, c, s):
        d = np.sqrt((xx - x) ** 2 + ((yy - y) * 1.25) ** 2)
        return (np.clip(1 - d / r, 0, 1) ** 1.6)[..., None] * np.array(c) * s
    light += pool(cx, cy - 10, 120, [1.0, .62, .3], .55)
    for (x, y) in lamp_pts: light += pool(x, y + 14, 44, [1.0, .7, .36], .35)
    light += pool(MAIN_X + 46, PALISADE_Y + 40, 40, [1., .62, .3], .3)
    light = np.clip(light, 0, 1.35)
    lit = np.array(img).astype(float); lit[..., :3] *= light
    ground = Image.fromarray(np.clip(lit, 0, 255).astype('uint8'))
    g = np.zeros((H, W))
    for (x, y) in lamp_pts + [(cx, cy - 10)]:
        d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2); g += np.clip(1 - d / 9, 0, 1) ** 2 * .45
    ga = np.array(ground).astype(float); ga[..., :3] += g[..., None] * np.array([255, 170, 80])
    ground = Image.fromarray(np.clip(ga, 0, 255).astype('uint8'))
    cov = np.array(covers).astype(float); cov[..., :3] *= light
    covers = Image.fromarray(np.clip(cov, 0, 255).astype('uint8'))
    lightmap = Image.fromarray(np.clip(light / 1.35 * 255, 0, 255).astype('uint8'), 'RGB')

    walk = lane & ~solid
    walk[:, :2] = False; walk[:, -2:] = False
    walk_im = Image.fromarray((walk * 255).astype('uint8')).filter(ImageFilter.MinFilter(7))
    return ground, covers, lightmap, walk_im


if __name__ == '__main__':
    g, c, l, w = build()
    g2 = g.copy(); g2.alpha_composite(c); g2.save(HERE + '/map_warren_full.png')
    w.save(HERE + '/map_warren_walk.png')
    print('ok')
