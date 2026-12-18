"""The Warren, built from Mr.Salmi's sketch: a walled night town on a hill above a river.

The town is laid out as if the people who live in it built it, one quarter per mentor:

- the gate and its towers in the north wall, where Brack keeps watch (he holds the escape gate);
- Mags's market round the fire in the middle, where every road meets and she can see the gate;
- Hob's scrap yard in the north-west, under the big pipes and his smoking workshop chimney;
- Wren's ink house, the stone hall with the dome and the green lamps, in the west;
- Sim's landing in the south-west, where the town sewer spills into the river;
- Nell's back alley, the one unlit lane, wound between the houses south of the market;
- the docks along the river in the south-east, with boats, a crane and the east pier.

The readability rules from docs/map-layout.md still hold: every road is warm, lamp-lit cobble
and never hidden under a roof; side lanes are darker cobble; terraces step the town down to the
river and roads cross them on stairs; houses face the roads and only washing hangs over a lane.

build() returns the lit ground, the covers (washing lines), the light map and the walk mask.
"""
import random, sys, math
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from art import C, BARREL, CRATE
from houses import Canvas
from env import circle, campfire, cook_pot, junk_pile, wagon
import world
from world import tree_sprite, fence, bench, well, laundry_line, RAINBARREL, fish_rack, rug, puddle, \
    CHICKEN, CAT, SACK, POT, WOOD, BASKET, PLANT

W, H = 72 * 16, 48 * 16

# ---------------- layout (pixels) ----------------
GATE_X = 600
PALISADE_Y = 34                    # top of the north stake wall; its feet are at PALISADE_Y + 30
GATE = (GATE_X - 26, GATE_X + 26)
PLAZA = (640, 352, 116, 72)        # Mags's market: centre x, y, radius x, y
FIRE = (640, 352)
YARD = (205, 190, 150, 92)         # Hob's scrap yard: centre x, y, radius x, y
FORECOURT = (168, 482, 66, 34)     # in front of Wren's ink house
LANDING = (262, 650, 58, 24)       # Sim's landing by the sewer mouth
TOWER_YARD = (1052, 140, 46, 26)   # under Brack's watchtower in the north-east corner


def river_y(x):                    # the river's north bank along the south edge
    return 692 + 5 * math.sin(x / 63.0) + 3 * math.sin(x / 23.0)


def river_x(y):                    # the river's west bank along the east edge, below the cliff
    return 1108 + 6 * math.sin(y / 47.0)


RIVER_EAST_TOP = 236

# Roads: polyline, width, kind. 'main' roads are light cobble with lamps, 'side' lanes darker
# cobble, 'alley' is Nell's unlit lane, 'board' is plank walkway over the water.
LANES = [
    ([(GATE_X, -12), (GATE_X, 70), (606, 140), (620, 212), (634, 290)], 40, 'main'),                      # gate to the market
    ([(690, 300), (760, 264), (850, 226), (950, 196), (1030, 170), (1060, 150)], 34, 'main'),            # market to the watchtower
    ([(GATE_X, 100), (520, 104), (430, 118), (340, 138), (262, 152)], 30, 'side'),                      # wall lane to Hob's yard
    ([(606, 140), (700, 128), (800, 116), (900, 108), (990, 110), (1052, 136)], 26, 'side'),            # north-east wall lane
    ([(262, 262), (340, 292), (440, 318), (536, 342)], 34, 'main'),                                      # Hob's yard to the market
    ([(538, 394), (450, 420), (350, 442), (252, 460), (196, 472)], 34, 'main'),                          # market to Wren's ink house
    ([(92, 268), (54, 336), (50, 410), (84, 470), (120, 486)], 26, 'side'),                              # west lane, yard to Wren
    ([(140, 510), (134, 560), (160, 610), (214, 644)], 28, 'side'),                                      # Wren down to Sim's landing
    ([(640, 422), (636, 480), (648, 540), (668, 600), (690, 640)], 36, 'main'),                          # market down to the river
    ([(744, 384), (830, 414), (930, 452), (1010, 488), (1084, 516)], 34, 'main'),                        # market to the east pier
    ([(850, 226), (880, 300), (890, 380), (872, 432)], 28, 'side'),                                      # east loop
    ([(312, 662), (400, 668), (490, 664), (580, 652), (690, 640), (800, 632), (920, 634), (1040, 622), (1094, 610)], 30, 'side'),  # riverside
    ([(404, 432), (424, 482), (470, 522), (530, 552), (596, 562), (644, 556)], 22, 'alley'),             # Nell's back alley
]
PIERS = [  # plank piers out over the water: x0, y0, x1, y1
    (752, 640, 780, 728), (892, 644, 920, 732), (1012, 632, 1040, 716), (1076, 500, 1152, 528),
]
# Terraces: the town steps down from the north wall to the river. Each line is the top edge of a
# stone retaining wall; roads cross them on stairs.
TERRACES = [
    [(330, 236), (450, 230), (560, 238), (700, 232), (840, 240), (960, 232), (1104, 238)],
    [(24, 524), (160, 530), (300, 520), (440, 528), (600, 520), (760, 528), (900, 520), (1104, 526)],
]
FACE = 12                          # height of a retaining wall's face in pixels

# Roof colours by quarter, so each part of town looks its own.
ROOFS = {
    'north': ('dusk', 'slate', 'grey'),      # under the wall: slate
    'west': ('forest', 'deep', 'leaf'),      # Wren's side: mossy green shingle
    'east': ('purple', 'dusk', 'rose'),      # the north-east row
    'south': ('brown', 'rust', 'terra'),     # down by the river: rusty tin
    'alley': ('ink', 'night', 'dusk'),       # Nell's alley: the darkest roofs in town
}
AWNINGS = [('wine', 'red'), ('deep', 'leaf'), ('navy', 'blue'), ('tan', 'sand'), ('purple', 'rose')]


def roof_for(x, y):
    if y < 236: return ROOFS['north'] if x < 700 else ROOFS['east']
    if y > 524: return ROOFS['south']
    if 400 < x < 640 and y > 420: return ROOFS['alley']
    return ROOFS['west'] if x < 560 else ROOFS['east']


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



# ---------------- sprites kept from the first redraw ----------------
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




# ---------------- new sprites (in the sketch's style) ----------------
def house(seed, w, h, roof, awning=None, storeys=1, chimney=False, lantern=False, stone=False):
    """A timber town house seen from the front: shingle roof with moss, plank walls, warm windows."""
    R = random.Random(seed)
    cv = Canvas(w, h + 3)
    rh = R.randrange(16, 21) + (2 if storeys > 1 else 0)
    d, m, l = roof
    # roof: rows of shingles, darker at the top, a ridge line, moss in patches
    for y in range(rh):
        row = y // 3
        c = m if y % 3 else d
        cv.r(1, y + 1, w - 2, 1, c)
        if y % 3 == 1:
            off = (row % 2) * 2
            for x in range(2 + off, w - 2, 4):
                cv.p(x, y + 1, d)
                if R.random() < .18: cv.p(x + 1, y + 1, l)
    cv.r(0, 0, w, 2, 'plum'); cv.r(0, 0, 1, rh + 2, 'plum'); cv.r(w - 1, 0, 1, rh + 2, 'plum')
    for _ in range(R.randrange(1, 4)):                                   # moss
        mx, my = R.randrange(3, w - 8), R.randrange(3, rh - 2)
        for k in range(R.randrange(4, 10)):
            cv.p(mx + R.randrange(0, 7), my + R.randrange(0, 3), R.choice(['forest', 'leaf', 'deep']))
    if R.random() < .35:                                                 # a patch of other tin
        px = R.randrange(4, w - 12); cv.r(px, 4, 9, 5, R.choice(['rust', 'slate', 'brown'])); cv.r(px, 4, 9, 1, 'plum')
    cv.r(0, rh + 1, w, 2, 'plum'); cv.r(1, rh + 3, w - 2, 1, 'ink')       # eave and its shadow
    if chimney:
        cx_ = R.randrange(6, w - 12)
        cv.r(cx_, 0, 7, 8, 'plum'); cv.r(cx_ + 1, 0, 5, 7, 'clay'); cv.r(cx_ + 1, 0, 5, 1, 'tan')
    # walls
    wt, wb = rh + 4, h - 1
    cv.r(0, wt, w, wb - wt, 'plum')
    for x in range(1, w - 1, 3):
        c = 'brown' if (x // 3 + seed) % 3 else 'clay'
        cv.r(x, wt, 2, wb - wt, c)
        if R.random() < .2: cv.p(x, R.randrange(wt, wb), 'plum')
    cv.r(0, wt, 2, wb - wt, 'plum'); cv.r(w - 2, wt, 2, wb - wt, 'plum')    # corner posts
    floors = [wt]
    if storeys > 1:
        mid = wt + (wb - wt) // 2
        cv.r(0, mid, w, 2, 'plum'); cv.r(0, mid + 2, w, 1, 'brown'); floors.append(mid + 3)
    if stone:                                                            # stone footing
        for x in range(0, w, 5):
            cv.r(x, wb - 5, 4, 2, 'slate'); cv.r(x + 2, wb - 3, 4, 2, 'grey')
        cv.r(0, wb - 6, w, 1, 'plum')
    # door on the ground floor
    dx = R.randrange(5, max(6, w - 15))
    cv.r(dx, wb - 17, 11, 17, 'plum'); cv.r(dx + 1, wb - 16, 9, 16, 'brown')
    for x in range(dx + 2, dx + 10, 3): cv.r(x, wb - 15, 1, 15, 'plum')
    cv.p(dx + 8, wb - 8, 'gold')
    # windows: lit or dark, one row per floor, keeping clear of the door
    for fi, ft in enumerate(floors):
        wy = ft + 4
        for wx in range(4, w - 9, R.choice([12, 14, 16])):
            if fi == 0 and dx - 9 < wx < dx + 12: continue
            if wy + 8 > wb - 2: continue
            cv.r(wx, wy, 7, 8, 'plum')
            lit = R.random() < .62
            cv.r(wx + 1, wy + 1, 5, 6, 'gold' if lit else 'night')
            if lit: cv.r(wx + 2, wy + 2, 3, 3, 'yellow'); cv.r(wx + 3, wy + 1, 1, 6, 'orange')
            else: cv.p(wx + 2, wy + 2, 'dusk')
            cv.r(wx, wy + 8, 7, 1, 'brown')
    if awning:                                                           # cloth awning over the door, two poles
        a0, a1 = awning
        ax0, ax1 = max(1, dx - 6), min(w - 1, dx + 17)
        ay = wb - 24
        for x in range(ax0, ax1):
            stripe = a1 if ((x - ax0) // 3) % 2 else a0
            cv.r(x, ay, 1, 5, stripe)
            if (x - ax0) % 3 != 1: cv.p(x, ay + 5, stripe)
        cv.r(ax0, ay - 1, ax1 - ax0, 1, 'plum')
        cv.r(ax0, ay + 6, 1, wb - ay - 6, 'plum'); cv.r(ax1 - 1, ay + 6, 1, wb - ay - 6, 'plum')
    if lantern:
        lx = dx + 13 if dx + 16 < w else dx - 5
        cv.r(lx, wb - 20, 3, 1, 'plum'); cv.r(lx, wb - 19, 3, 4, 'orange'); cv.p(lx + 1, wb - 18, 'yellow')
    cv.r(1, h, w - 2, 3, (24, 20, 37, 80))
    return cv.im


def smoke(seed):
    R = random.Random(seed); cv = Canvas(26, 34)
    for i in range(9):
        r_ = 2 + i // 2; x = 13 + int(3 * math.sin(i * .9)) + i // 3; y = 32 - i * 4
        circle(cv, x, y, r_, (192, 203, 220, 120 - i * 11))
    return cv.im


def market_tent(seed, cols):
    """A market stall with a striped canopy, as round the fire in the sketch."""
    R = random.Random(seed); a0, a1 = cols
    w, h = 46, 42; cv = Canvas(w, h)
    for y in range(14):                                                  # canopy, wider at the bottom
        inset = (13 - y) // 3
        for x in range(1 + inset, w - 1 - inset):
            cv.p(x, y + 2, a1 if ((x - inset) // 5) % 2 else a0)
        cv.p(inset, y + 2, 'plum'); cv.p(w - 1 - inset, y + 2, 'plum')
    cv.r(4, 1, w - 8, 1, 'plum')
    for x in range(1, w - 1):                                            # scalloped valance
        if x % 5 not in (0, 4): cv.p(x, 16, a0 if (x // 5) % 2 else a1)
    for x in (2, w - 4): cv.r(x, 16, 2, h - 18, 'plum'); cv.r(x, 16, 1, h - 18, 'brown')
    cv.r(3, 28, w - 6, 8, 'plum'); cv.r(4, 29, w - 8, 6, 'brown'); cv.r(4, 29, w - 8, 1, 'clay')   # counter
    for x in range(6, w - 8, 5):                                         # goods
        c = R.choice(['gold', 'red', 'leaf', 'sand', 'peach', 'silver', 'orange', 'cyan'])
        cv.r(x, 25, 3, 3, c); cv.p(x, 25, 'white' if c in ('silver', 'cyan') else c)
    cv.r(5, 36, 2, 5, 'plum'); cv.r(w - 7, 36, 2, 5, 'plum')
    cv.r(2, h - 2, w - 4, 2, (24, 20, 37, 70))
    return cv.im


def pipe_h(length, d=12):
    cv = Canvas(length, d + 3)
    shades = ['ink', 'dusk', 'slate', 'grey', 'silver', 'grey', 'slate', 'slate', 'dusk', 'dusk', 'night', 'ink']
    for i in range(d):
        cv.r(0, i, length, 1, shades[int(i * len(shades) / d)])
    for x in range(8, length - 4, 32):                                   # flanges and rivets
        cv.r(x, 0, 4, d, 'night'); cv.r(x + 1, 0, 1, d, 'grey'); cv.p(x + 2, 2, 'silver'); cv.p(x + 2, d - 3, 'silver')
    for _ in range(length // 10):
        x = random.Random(length + _).randrange(0, length); cv.p(x, d // 2 + 1, 'rust')
    cv.r(0, d, length, 3, (24, 20, 37, 80))
    return cv.im


def pipe_v(length, d=12):
    return pipe_h(length, d).rotate(90, expand=True)


def pipe_outlet(r=17, flow=True, h_extra=26):
    """A great round pipe mouth with water pouring out."""
    cv = Canvas(2 * r + 6, 2 * r + 4 + h_extra)
    cx_, cy_ = r + 3, r + 2
    circle(cv, cx_, cy_, r + 2, 'ink'); circle(cv, cx_, cy_, r, 'slate'); circle(cv, cx_, cy_, r - 1, 'grey')
    circle(cv, cx_, cy_, r - 4, 'night'); circle(cv, cx_, cy_ + 1, r - 6, 'ink')
    for a in range(0, 360, 30):
        cv.p(cx_ + int((r - 2) * math.cos(math.radians(a))), cy_ + int((r - 2) * math.sin(math.radians(a))), 'silver')
    if flow:
        for x in range(cx_ - r + 6, cx_ + r - 5):
            top = cy_ + int(((r - 6) ** 2 - (x - cx_) ** 2) ** .5 * .6) if abs(x - cx_) < r - 6 else cy_
            for y in range(top, 2 * r + 2 + h_extra):
                cv.p(x, y, 'cyan' if (x * 7 + y) % 9 == 0 else ('white' if (x + y * 3) % 17 == 0 else ('blue' if x % 3 else 'navy')))
    return cv.im


def chimney_stack():
    cv = Canvas(16, 60)
    cv.r(2, 4, 12, 56, 'plum')
    for y in range(5, 60, 3):
        o = (y // 3) % 2 * 2
        for x in range(3 + o, 13, 4): cv.r(x, y, 3, 2, 'slate' if (x + y) % 3 else 'grey')
    cv.r(0, 0, 16, 5, 'plum'); cv.r(1, 1, 14, 3, 'dusk'); cv.r(4, 1, 8, 2, 'ink')
    cv.r(6, 2, 4, 1, 'orange')
    return cv.im


def ink_house():
    """Wren's stone hall with its iron dome and green-lit windows."""
    w, h = 104, 100; cv = Canvas(w, h)
    # dome on the left
    dcx, dcy, dr = 34, 40, 30
    for y in range(dcy - dr, dcy + 1):
        hw = int((dr * dr - (y - dcy) ** 2) ** .5)
        cv.r(dcx - hw - 1, y, 2 * hw + 2, 1, 'ink')
        for x in range(dcx - hw, dcx + hw):
            t = (x - dcx) / max(1, hw)
            c = 'silver' if t < -.55 else 'grey' if t < -.15 else 'slate' if t < .45 else 'dusk'
            cv.p(x, y, c)
    for k in (-18, -6, 6, 18):                                           # ribs
        for y in range(dcy - dr + 4, dcy):
            hw = int((dr * dr - (y - dcy) ** 2) ** .5)
            cv.p(dcx + int(k * hw / dr), y, 'night')
    cv.r(dcx - 22, dcy - 12, 9, 6, 'ink'); cv.r(dcx - 21, dcy - 11, 7, 4, 'deep')   # a slot in the dome
    cv.r(dcx - 2, dcy - dr - 6, 4, 6, 'ink'); cv.p(dcx - 1, dcy - dr - 7, 'silver')
    # main hall roof (slate) on the right
    for y in range(26, 44):
        cv.r(58, y, w - 58, 1, 'slate' if y % 3 else 'dusk')
    cv.r(58, 25, w - 58, 1, 'ink'); cv.r(w - 1, 25, 1, 20, 'ink')
    # stone walls
    cv.r(2, 44, w - 2, h - 47, 'ink')
    for row, y in enumerate(range(45, h - 3, 4)):
        o = (row % 2) * 4
        for x in range(3 + o - 8, w - 1, 8):
            x0, x1 = max(3, x), min(w - 1, x + 7)
            if x1 > x0: cv.r(x0, y, x1 - x0, 3, 'grey' if (x // 8 + row) % 4 else 'slate'); cv.r(x0, y, x1 - x0, 1, 'silver')
    cv.r(2, 44, w - 2, 2, 'ink')
    # green-lit windows (the ink lamps)
    for wx in (12, 40, 68, 88):
        cv.r(wx, 54, 9, 12, 'ink'); cv.r(wx + 1, 55, 7, 10, 'leaf'); cv.r(wx + 2, 56, 5, 7, 'green'); cv.r(wx + 4, 55, 1, 10, 'ink')
        cv.r(wx, 66, 9, 2, 'dusk')
    for wx in (20, 52, 80):
        cv.r(wx, 76, 7, 9, 'ink'); cv.r(wx + 1, 77, 5, 7, 'green'); cv.r(wx + 2, 78, 3, 3, 'cyan')
    # arched door with a banner beside it
    dx = 60
    cv.r(dx - 1, 78, 14, h - 81, 'ink'); cv.r(dx, 80, 12, h - 83, 'brown')
    cv.r(dx + 2, 77, 8, 2, 'ink'); cv.p(dx + 9, 88, 'gold')
    for x in range(dx + 2, dx + 11, 3): cv.r(x, 81, 1, h - 84, 'plum')
    cv.r(4, 50, 2, 1, 'ink')
    cv.r(30, 70, 14, 22, 'ink'); cv.r(31, 70, 12, 20, 'silver'); cv.r(31, 70, 12, 2, 'grey')       # banner with a quill sign
    for i in range(8): cv.p(33 + i, 86 - i, 'ink')
    cv.p(32, 87, 'ink'); cv.r(31, 90, 4, 2, 'silver'); cv.r(39, 90, 4, 2, 'silver')
    cv.r(2, h - 3, w - 2, 3, (24, 20, 37, 90))
    return cv.im


def gate_tower():
    w, h = 30, 66; cv = Canvas(w, h)
    for i in range(16):                                                  # pointed slate roof
        hw = 3 + i * 12 // 16
        cv.r(15 - hw, i, 2 * hw, 1, 'slate' if i % 3 else 'dusk'); cv.p(15 - hw, i, 'ink'); cv.p(14 + hw, i, 'ink')
    cv.r(14, 0, 2, 2, 'ink')
    cv.r(1, 16, 28, 2, 'ink')
    cv.r(2, 18, 26, h - 21, 'ink')
    for row, y in enumerate(range(19, h - 3, 4)):
        for x in range(3 + (row % 2) * 3, 27, 6): cv.r(x, y, 5, 3, 'brown' if (x + row) % 4 else 'clay')
    cv.r(10, 24, 10, 10, 'ink'); cv.r(11, 25, 8, 8, 'orange'); cv.r(12, 26, 6, 5, 'gold'); cv.r(14, 25, 2, 8, 'ink')
    cv.r(1, h - 3, 28, 3, (24, 20, 37, 90))
    return cv.im


def boat(seed):
    R = random.Random(seed); cv = Canvas(40, 16)
    for x in range(40):
        t = abs(x - 20) / 20
        top = 3 + int(t * t * 4); bot = 13 - int(t ** 3 * 6)
        cv.r(x, top, 1, bot - top, 'plum')
        if 1 < x < 39: cv.r(x, top + 1, 1, max(0, bot - top - 2), 'brown')
        if 2 < x < 38: cv.p(x, top + 1, 'clay')
    for x in range(8, 32, 6): cv.r(x, 6, 2, 4, 'clay')
    cv.r(12, 5, 16, 2, 'plum')
    if R.random() < .6: cv.r(4, 9, 32, 1, 'tan')
    cv.r(2, 14, 36, 2, (18, 20, 37, 90))
    return cv.im


def crane():
    cv = Canvas(48, 62)
    cv.r(6, 14, 4, 46, 'plum'); cv.r(7, 14, 2, 45, 'brown')
    cv.r(18, 26, 4, 34, 'plum'); cv.r(19, 26, 2, 33, 'brown')
    for i in range(12): cv.p(9 + i, 50 - i * 2, 'plum'); cv.p(9 + i, 30 + i * 2, 'plum')
    cv.r(2, 12, 46, 4, 'plum'); cv.r(3, 13, 44, 2, 'clay')
    cv.r(42, 16, 1, 22, 'tan')
    cv.r(37, 38, 11, 9, 'plum'); cv.r(38, 39, 9, 7, 'brown'); cv.r(38, 39, 9, 1, 'clay')
    cv.r(0, 58, 28, 4, 'plum'); cv.r(1, 59, 26, 2, 'brown')
    return cv.im


def stake_wall_v(height):
    """A stake wall running north-south, seen from above: a thin line of posts."""
    cv = Canvas(10, height)
    for y in range(0, height, 4):
        cv.r(1, y, 8, 4, 'plum'); cv.r(2, y, 6, 3, 'brown'); cv.r(3, y, 2, 3, 'clay'); cv.p(4, y, 'tan')
    return cv.im


def cage(seed):
    cv = Canvas(16, 14)
    cv.r(0, 0, 16, 2, 'plum'); cv.r(0, 12, 16, 2, 'plum')
    for x in range(0, 16, 3): cv.r(x, 0, 1, 14, 'slate')
    cv.r(5, 8, 5, 3, 'slate'); cv.p(10, 8, 'grey'); cv.p(4, 9, 'plum')
    return cv.im


def hiding_cloth():
    """A dark cloth hung on a frame in Nell's alley: a place to slip behind."""
    cv = Canvas(26, 30)
    cv.r(1, 0, 24, 2, 'plum'); cv.r(1, 2, 2, 27, 'plum'); cv.r(23, 2, 2, 27, 'plum')
    for x in range(4, 22):
        cv.r(x, 3, 1, 20 + (x * 7) % 5, 'night' if x % 4 else 'dusk')
    cv.r(0, 28, 26, 2, (24, 20, 37, 80))
    return cv.im


def net_rack():
    cv = Canvas(34, 24)
    cv.r(1, 2, 2, 22, 'plum'); cv.r(31, 2, 2, 22, 'plum'); cv.r(0, 2, 34, 2, 'brown')
    for y in range(5, 20, 3):
        for x in range(3, 31, 3): cv.p(x + (y // 3) % 2, y, 'tan')
    for x in range(3, 31, 3): cv.r(x, 4, 1, 15, (228, 166, 114, 160))
    return cv.im


# ---------------- scene ----------------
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




# ---------------- ground ----------------
def col(c): return np.array(C[c][:3], np.uint8)


def ellipse(spec, grow=0):
    cx, cy, rx, ry = spec
    yy, xx = np.mgrid[0:H, 0:W]
    return ((xx - cx) / (rx + grow)) ** 2 + ((yy - cy) / (ry + grow)) ** 2 <= 1


def wobble(pts, amp=5, seed=0):
    """Densify a polyline and bend it gently, so roads curve like trodden paths, not ruler lines."""
    out = []
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / 12))
        nx, ny = -(y1 - y0) / max(L, 1), (x1 - x0) / max(L, 1)
        for k in range(n):
            t = k / n
            a = amp * math.sin(math.pi * t) * math.sin(seed + i * 1.7) + 1.5 * math.sin((x0 + y0) / 9 + k)
            if i == 0 and k == 0: a = 0
            out.append((x0 + (x1 - x0) * t + nx * a, y0 + (y1 - y0) * t + ny * a))
    out.append(pts[-1])
    return out


WIDTH = {'main': .84, 'side': .86, 'alley': .85, 'board': 1}


def lane_shapes():
    return [(wobble(pts, 7 if kind != 'main' else 5, i), int(w * WIDTH[kind]), kind) for i, (pts, w, kind) in enumerate(LANES)]


def masks():
    yy, xx = np.mgrid[0:H, 0:W]
    m = {k: np.zeros((H, W), bool) for k in ('main', 'side', 'alley', 'board', 'yard')}
    for pts, w, kind in lane_shapes():
        m[kind] |= poly_mask(pts, w)
    m['main'] |= ellipse(PLAZA) | ellipse(FORECOURT)
    m['side'] |= ellipse(LANDING) | ellipse(TOWER_YARD)
    m['yard'] |= ellipse(YARD)
    for (x0, y0, x1, y1) in PIERS:
        m['board'][y0:y1, x0:x1] = True
    # each pixel has one kind, in this order of priority
    m['side'] &= ~m['main']; m['alley'] &= ~(m['main'] | m['side']); m['yard'] &= ~(m['main'] | m['side'] | m['alley'])
    river = (yy > np.vectorize(river_y)(xx)) | ((xx > np.vectorize(river_x)(yy)) & (yy > RIVER_EAST_TOP))
    for k in ('main', 'side', 'alley', 'yard'): m[k] &= ~river
    m['river'] = river
    m['open'] = m['main'] | m['side'] | m['alley'] | m['board'] | m['yard']
    return m


def cobble(img, mask, stones, mortar, seed, cw=6, ch=4):
    """Fill mask with irregular cobbles: rows of stones of uneven width, each one colour, lit on top."""
    rng = np.random.default_rng(seed)
    pal = np.array([col(s) for s in stones])
    ys, xs = np.nonzero(mask)
    if not len(ys): return
    out = np.zeros((H, W, 3), np.uint8); seam = np.zeros((H, W), bool); top = np.zeros((H, W), bool)
    y = 0
    while y < H:
        rh = int(rng.integers(ch - 1, ch + 2))
        x = -int(rng.integers(0, cw))
        while x < W:
            sw = int(rng.integers(cw - 2, cw + 3))
            c = pal[rng.integers(0, len(pal))]
            xa, xb = max(0, x), min(W, x + sw)
            if xa < xb:
                out[y:y + rh, xa:xb] = c
                seam[y:y + rh, xa] = True
                top[y + 1:y + 2, xa + 1:xb - 1] = True
                seam[y, xa:xb] = True
                if rh > 2 and y + rh - 1 < H: seam[y + rh - 1, xa] = True; seam[y, xb - 1] = True      # round the corners
            x += sw
        y += rh
    lit = np.clip(out.astype(int) + 24, 0, 255).astype(np.uint8)
    out = np.where(top[..., None], lit, out)
    out[seam] = col(mortar)
    img[mask] = out[mask]


def ground_image(m):
    yy, xx = np.mgrid[0:H, 0:W]
    noise = np.random.default_rng(5).random((H, W))
    img = np.zeros((H, W, 3), np.uint8)
    # dark earth between the houses, with patches of rough grass
    img[:] = col('plum'); img[noise > .7] = col('brown'); img[noise < .04] = col('ink')
    grassy = ndimage.gaussian_filter(np.random.default_rng(9).random((H, W)), 9) > .5
    g = grassy & (noise > .3)
    img[g] = col('deep'); img[g & (noise > .85)] = col('forest')
    # forest floor outside the wall
    outside = (yy < PALISADE_Y + 12) | (xx < 12)
    img[outside] = col('deep'); img[outside & (noise > .8)] = col('forest'); img[outside & (noise < .1)] = col('ink')
    # Hob's yard: dark gravel strewn with scrap
    yard = m['yard']
    img[yard] = col('brown'); img[yard & (noise > .6)] = col('plum'); img[yard & (noise > .93)] = col('slate')
    img[yard & (noise < .03)] = col('rust'); img[yard & (noise > .985)] = col('silver')
    # roads: main roads light cobble, side lanes darker, Nell's alley darkest
    cobble(img, m['main'], ['tan', 'clay', 'skin2', 'tan', 'terra'], 'brown', 1)
    cobble(img, m['side'], ['clay', 'brown', 'skin2', 'clay'], 'plum', 2)
    cobble(img, m['alley'], ['slate', 'dusk', 'grey', 'slate'], 'ink', 3, cw=5, ch=4)
    # crisp edge: one dark rim outside every road and a ring of darker stones inside it
    road = m['main'] | m['side'] | m['alley']
    inner = ndimage.binary_erosion(road, iterations=1)
    img[road & ~inner] = col('brown')
    rim = ndimage.binary_dilation(road, iterations=1) & ~road & ~m['yard'] & ~m['board']
    img[rim] = col('ink')
    # the river: deep water, ripples, a stony bank
    river = m['river']
    wv = np.zeros((H, W, 3), np.uint8); wv[:] = col('night')
    wv[(noise > .55)] = col('deep'); wv[((yy + (xx // 9)) % 7 == 0) & (noise > .4)] = col('navy')
    wv[(noise > .992)] = col('blue')
    img[river] = wv[river]
    bank = ndimage.binary_dilation(river, iterations=4) & ~river
    img[bank] = col('slate'); img[bank & (noise > .6)] = col('grey'); img[bank & (noise < .15)] = col('ink')
    # cliff above the river in the north-east
    cliff = (xx > 1104) & (yy <= RIVER_EAST_TOP) & (yy > PALISADE_Y + 30)
    img[cliff] = col('dusk'); img[cliff & (noise > .7)] = col('slate'); img[cliff & (noise < .2)] = col('night')
    # plank piers over the water
    for (x0, y0, x1, y1) in PIERS:
        horiz = (x1 - x0) > (y1 - y0)
        for y in range(y0, y1):
            for x in range(x0, x1):
                k = (y - y0) if not horiz else (x - x0)
                j = (x - x0) if not horiz else (y - y0)
                c = 'plum' if k % 6 == 0 or j in (0, (x1 - x0 if not horiz else y1 - y0) - 1) else ('clay' if (k // 6) % 2 else 'brown')
                if k % 6 == 3 and j % 9 == 2: c = 'tan'
                img[y, x] = col(c)
    # the square round the fire: a ring of lighter flagstones
    d = ((xx - FIRE[0]) / 50) ** 2 + ((yy - FIRE[1]) / 30) ** 2
    ring = (d < 1) & (d > .82) & m['main']
    img[ring & (noise > .35)] = col('grey')
    # terraces: stone retaining walls, crossed by stairs where a road meets them
    face = np.zeros((H, W), bool)
    for pts in TERRACES:
        xs = np.arange(pts[0][0], pts[-1][0])
        ys = np.interp(xs, [p[0] for p in pts], [p[1] for p in pts]).astype(int)
        for x, y0 in zip(xs, ys):
            for dy in range(FACE + 2):
                y = y0 + dy
                if not (0 <= y < H): continue
                on_road = road[y, x] or m['board'][y, x]
                if on_road:                                              # stairs
                    if dy >= FACE: continue
                    img[y, x] = col('sand' if dy % 3 == 0 else ('tan' if dy % 3 == 1 else 'clay'))
                    if not road[y, max(0, x - 2)] or not road[y, min(W - 1, x + 2)]: img[y, x] = col('plum')
                else:
                    face[y, x] = True
                    if dy == 0: img[y, x] = col('grey')
                    elif dy == 1: img[y, x] = col('ink')
                    elif dy >= FACE: img[y, x] = col('ink') if dy == FACE else img[y, x]
                    else:
                        bx = (x + (dy // 4) * 5) % 10
                        img[y, x] = col('ink') if bx == 0 or dy % 4 == 1 else col('slate' if (x // 10 + dy // 4) % 3 else 'dusk')
                        if noise[y, x] > .93: img[y, x] = col('forest')
    return Image.fromarray(img).convert('RGBA'), face


# ---------------- build ----------------
def lane_points(pts, step):
    """Points every `step` pixels along a polyline, with the direction there."""
    out = []; carry = step / 2
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); t = carry
        while t < L:
            out.append((x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L, (x1 - x0) / L, (y1 - y0) / L)); t += step
        carry = t - L
    return out


def build():
    R = random.Random(41)
    m = masks()
    base, face = ground_image(m)
    S = Scene()
    yy, xx = np.mgrid[0:H, 0:W]
    open_ = m['open']
    occ = ndimage.binary_dilation(open_, iterations=2) | m['river'] | ndimage.binary_dilation(face, iterations=1)
    occ |= (yy < PALISADE_Y + 30) | (xx < 14) | ((xx > 1100) & (yy < RIVER_EAST_TOP))
    lamps = []; glows = []

    def free(x, y, w, h, pad=1):
        x0, y0, x1, y1 = x - pad, y - pad, x + w + pad, y + h + pad
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H: return False
        return not occ[y0:y1, x0:x1].any()

    def take(x, y, w, h):
        occ[max(0, y):min(H, y + h), max(0, x):min(W, x + w)] = True

    def place_near(sp, x, y, kind='block', r=60):
        for d in range(0, r, 3):
            for (dx, dy) in [(0, 0), (d, 0), (-d, 0), (0, d), (0, -d), (d, d), (-d, -d), (d, -d), (-d, d)]:
                if free(x + dx, y + dy, sp.width, sp.height, pad=1):
                    put(sp, x + dx, y + dy, kind=kind); return True
        return False

    def put(sp, x, y, kind='block', z=None, claim=True):
        S.put(sp, x, y, kind=kind, z=z)
        if claim: take(int(x), int(y), sp.width, sp.height)

    # --- the wall, the gate and the forest outside ---
    put(palisade(W, GATE), 0, PALISADE_Y)
    put(gate_tower(), GATE[0] - 30, PALISADE_Y + 30 - 66); put(gate_tower(), GATE[1], PALISADE_Y + 30 - 66)
    lamps += [(GATE[0] - 15, PALISADE_Y + 6), (GATE[1] + 15, PALISADE_Y + 6)]
    put(stake_wall_v(520 - PALISADE_Y - 24), 4, PALISADE_Y + 24, kind='block')
    put(stake_wall_v(RIVER_EAST_TOP - PALISADE_Y - 20), 1098, PALISADE_Y + 24, kind='block')
    for x in range(-12, W, 22):
        if GATE[0] - 44 < x < GATE[1] + 18: continue
        S.put(tree_sprite(x), x + R.randrange(-4, 5), R.randrange(-22, -2), kind='foot')
    for y in range(PALISADE_Y + 30, 560, 26):
        S.put(tree_sprite(y * 3), -16 + R.randrange(-3, 4), y + R.randrange(-4, 5), kind='foot')
    for y in range(PALISADE_Y + 20, RIVER_EAST_TOP - 20, 24):
        S.put(tree_sprite(y * 5), 1118 + R.randrange(-4, 6), y, kind='foot')
    for x in range(-10, W, 26):                                          # the far bank
        S.put(tree_sprite(x * 11), x + R.randrange(-4, 5), H - 30 + R.randrange(0, 8), kind='foot')

    # --- Brack's post: inside the gate, brazier and bench under the towers ---
    put(campfire(1), 534, 66); put(bench(), 488, 72, kind='foot')
    put(BARREL, 470, 70, kind='foot'); put(CRATE, 650, 70, kind='foot')
    # the watchtower on the north-east corner, over the cliff
    put(watchtower(), 1034, 136 - 76 - 10, kind='foot')
    lamps.append((1050, 110))

    # --- Hob's scrap yard: workshop against the wall, chimney, pipes, heaps ---
    put(house(77, 86, 64, ROOFS['north'], awning=('rust', 'terra'), storeys=1, chimney=False, lantern=True, stone=True), 152, 112 - 64)
    put(chimney_stack(), 244, 112 - 60, kind='block'); S.put(smoke(3), 240, 112 - 60 - 32, kind='walk', z=999)
    put(pipe_h(130), 18, 70, kind='block'); put(pipe_v(150), 18, 82, kind='block')
    S.put(pipe_outlet(15, flow=True, h_extra=12), 28, 150, kind='block'); take(28, 150, 36, 46)
    put(scrap_heap(), 54, 182 - 50, kind='foot', claim=False); take(60, 160, 70, 30)
    put(scrap_heap(), 300, 120, kind='foot', claim=False); take(306, 150, 70, 30)
    for (x, y, sd) in [(84, 236, 1), (322, 214, 2), (140, 262, 3), (180, 246, 4), (110, 116, 5), (70, 210, 6), (330, 250, 7), (150, 210, 8)]:
        put(junk_pile(sd + 40), x, y, kind='foot', claim=False)
    put(pipe_h(96), 108, 168, kind='block')                              # a broken length of pipe lying in the yard
    for (x, y) in [(96, 122), (290, 228), (118, 260)]: put(R.choice([BARREL, CRATE, WOOD]), x, y, kind='foot', claim=False)
    put(world.cart(), 304, 186, kind='foot')
    put(CRATE, 216, 112, kind='foot'); put(BARREL, 232, 112, kind='foot')
    lamps.append((150, 120)); lamps.append((300, 252)); glows.append((196, 122, 50, [1.0, .65, .35], .35))

    # --- Mags's market round the fire ---
    fx, fy = FIRE
    put(campfire(0), fx - 12, fy - 18); put(cook_pot(), fx - 11, fy - 34, kind='foot')
    put(wagon(), 540, 270, kind='foot')
    for (x, y, i) in [(708, 318, 0), (566, 392, 1), (676, 410, 3), (704, 270, 2), (720, 364, 4), (552, 360, 0)]:
        if free(x, y - 42, 46, 42, pad=0) or True: put(market_tent(60 + i, AWNINGS[i % 5]), x, y - 42)
    for (dx, dy) in [(-58, 6), (32, 18), (-30, 30)]: put(bench(), fx + dx, fy + dy, kind='foot')
    put(well(), 604, 300 - 28, kind='foot')
    put(BARREL, 610, 318, kind='foot'); put(SACK, 598, 320, kind='walk')
    for a in range(0, 360, 60):
        lamps.append((fx + int(124 * math.cos(math.radians(a + 30))), fy + int(80 * math.sin(math.radians(a + 30)))))

    # --- Wren's ink house, its forecourt, her table ---
    put(ink_house(), 108, 450 - 100)
    glows.append((150, 412, 70, [.35, 1.0, .5], .35))
    put(scribe_table(), 120, 456)
    put(sign_board(4), 220, 426, kind='foot')
    glows.append((184, 462, 50, [1.0, .7, .4], .35))
    lamps += [(110, 480), (232, 500)]

    # --- Sim's landing: the sewer mouth spilling into the river, rats and cages ---
    put(pipe_outlet(20, flow=True, h_extra=32), 100, 616, kind="block")
    for (x, y) in [(150, 668), (218, 662), (286, 664), (246, 670)]: S.put(rat(), x, y, kind='walk')
    put(cage(1), 300, 620, kind='foot'); put(cage(2), 316, 626, kind='foot'); put(BARREL, 196, 624, kind='foot')
    lamps.append((282, 628)); glows.append((250, 640, 46, [1.0, .7, .4], .3))

    # --- Nell's alley: no lamps, a hiding cloth, crates to slip behind ---
    put(hiding_cloth(), 480, 488, kind='foot'); put(CRATE, 548, 532, kind='foot'); put(CRATE, 560, 536, kind='foot')
    put(BARREL, 444, 440, kind='foot'); put(RAINBARREL, 604, 536, kind='foot')
    S.put(lantern(), 512, 520, kind='walk')

    # --- the docks: boats by the piers, a crane, net racks, fish racks ---
    for (x, y, sd) in [(712, 690, 1), (790, 704, 2), (852, 696, 3), (930, 712, 4), (1050, 680, 5), (1110, 560, 6)]:
        S.put(boat(sd), x, y, kind='walk')
    place_near(crane(), 1000, 556, kind='foot')
    for (x, y) in [(760, 592), (940, 590)]: put(net_rack(), x, y, kind='foot')
    put(fish_rack(), 850, 588, kind='foot')
    for (x, y) in [(722, 612), (734, 616), (980, 600)]: put(BARREL, x, y, kind='foot')

    # --- lamps along the main roads ---
    plaza_near = ellipse(PLAZA, 10)
    for pts, w, kind in lane_shapes():
        if kind not in ('main', 'side'): continue
        step = 66 if kind == 'main' else 130
        for i, (x, y, dx, dy) in enumerate(lane_points(pts, step)):
            s = 1 if i % 2 else -1
            nx, ny = -dy * s, dx * s
            lx, ly = int(x + nx * (w / 2 + 7)), int(y + ny * (w / 2 + 7))
            if plaza_near[min(H - 1, max(0, ly)), min(W - 1, max(0, lx))]: continue
            lamps.append((lx, ly))
    lamp_pts = []
    for (x, y) in lamps:
        if 0 < x < W and 0 < y < H and free(x - 5, y - 4, 10, 6, pad=0) or (x, y) in lamps[:6]:
            S.put(lamp_post(), x - 6, y - 33, kind='foot'); take(x - 6, y - 8, 12, 10); lamp_pts.append((x, y - 20))

    # --- houses: fronts on the roads, then filling the blocks behind ---
    dist = ndimage.distance_transform_edt(~open_)
    seed = 1000
    grid = [(x, y) for y in range(PALISADE_Y + 30, 690, 4) for x in range(14, W - 40, 4)]
    for front_max, sizes in [(8, [(80, 72), (72, 68), (64, 64), (56, 60), (48, 56)]),
                             (8, [(44, 54), (40, 50), (34, 46)]),
                             (999, [(64, 64), (56, 60), (48, 54), (40, 50), (34, 46), (28, 40)])]:
        R.shuffle(grid)
        for (x, y) in grid:
            for (w, h) in R.sample(sizes, len(sizes)):
                fx_, fy_ = x + w // 2, y + h + 4
                if fy_ >= H or x + w > W - 10 or dist[fy_, fx_] > front_max: continue
                if not free(x, y, w, h + 3, pad=1 if front_max < 99 else 0): continue
                roof = roof_for(fx_, fy_)
                front = front_max < 99
                sp = house(seed, w, h, roof, awning=R.choice(AWNINGS) if R.random() < (.6 if front else .25) else None,
                           storeys=2 if h >= 60 and R.random() < .65 else 1, chimney=R.random() < .3,
                           lantern=front and R.random() < .45, stone=R.random() < .3)
                seed += 1
                put(sp, x, y)
                if front and R.random() < .4:
                    px = x + R.choice([2, w - 10])
                    if free(px, y + h - 8, 9, 10, pad=0): put(R.choice([BARREL, RAINBARREL, CRATE, SACK, POT]), px, y + h - 8, kind='foot')
                break

    # --- low fences along the road where no house fronts it, as in the sketch's compounds ---
    edge = (dist > 3) & (dist < 6)
    for (x, y) in R.sample(grid, len(grid)):
        n = R.choice([3, 4, 5]); fw = n * 8 + 2
        if not edge[min(H - 1, y + 12), min(W - 1, x + fw // 2)]: continue
        if free(x, y, fw, 14, pad=1): put(fence(n), x, y)
    # --- small things in the leftover gaps ---
    cands = [(x, y) for y in range(PALISADE_Y + 34, 690, 3) for x in range(16, W - 40, 3)]
    R.shuffle(cands); trees = 0; bits = 0
    for (x, y) in cands:
        if trees < 16:
            t = tree_sprite(x * 3 + y)
            if free(x + 4, y + 10, 20, 24, pad=1):
                S.put(t, x, y, kind='foot'); take(x + 4, y + 10, 20, 24); trees += 1; continue
        if bits < 90:
            sp = R.choice([BARREL, CRATE, SACK, POT, WOOD, BASKET, PLANT, RAINBARREL])
            if free(x, y, sp.width, sp.height, pad=2):
                put(sp, x, y, kind='foot'); bits += 1
    for (x, y) in [(fx - 40, fy + 44), (360, 448), (880, 460), (720, 238)]: S.put(CHICKEN, x, y, kind='walk')
    for (x, y) in [(430, 116), (520, 560), (980, 630)]: S.put(CAT, x, y, kind='walk')

    img, solid = S.render(base)

    # --- covers: washing strung across a few side lanes ---
    covers = Image.new('RGBA', (W, H))
    lines = [(380, 104, 64), (720, 106, 70), (880, 94, 60), (400, 646, 70), (560, 636, 60)]
    for (x, y, w) in lines:
        covers.alpha_composite(laundry_line(w, x + y), (x, y))
        for px in (x, x + w - 2):
            pole = Canvas(3, 34); pole.r(0, 0, 3, 34, 'plum'); pole.r(1, 0, 1, 33, 'brown')
            img.alpha_composite(pole.im, (px - 1, y))

    # --- light: night, warm round the fire, the lamps and lit windows; Nell's alley stays dark ---
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    light = np.ones((H, W, 3)) * np.array([.56, .54, .74])

    def pool(x, y, r, c, s):
        d = np.sqrt((xx - x) ** 2 + ((yy - y) * 1.3) ** 2)
        return (np.clip(1 - d / r, 0, 1) ** 1.5)[..., None] * np.array(c) * s
    light += pool(fx, fy - 6, 170, [1.0, .62, .3], .75)
    for (x, y) in lamp_pts: light += pool(x, y + 16, 62, [1.0, .68, .34], .55)
    for (x, y, r, c, s) in glows: light += pool(x, y, r, c, s)
    light += pool(546, PALISADE_Y + 44, 50, [1., .6, .3], .4)            # Brack's brazier
    arr = np.array(img)
    warm = ((arr[..., 0] > 240) & (arr[..., 1] > 150) & (arr[..., 2] < 120)).astype(float)   # gold and yellow pixels
    wg = ndimage.gaussian_filter(warm, 7) * 9
    light += np.clip(wg, 0, .45)[..., None] * np.array([1.0, .7, .35])
    alley = ndimage.gaussian_filter(m['alley'].astype(float), 18)
    dark = np.clip(alley * 2.0, 0, .32) * ~(m['main'] | m['side'])
    light *= (1 - dark)[..., None]
    light += pool(516, 540, 34, [.9, .75, .5], .22)                     # Nell's one dim lantern
    light = np.clip(light, 0, 1.35)
    lit = arr.astype(float); lit[..., :3] *= light
    ground = Image.fromarray(np.clip(lit, 0, 255).astype('uint8'))
    g = np.zeros((H, W))
    for (x, y) in lamp_pts + [(fx, fy - 8)]:
        d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2); g += np.clip(1 - d / 10, 0, 1) ** 2 * .5
    ga = np.array(ground).astype(float); ga[..., :3] += g[..., None] * np.array([255, 170, 80])
    ground = Image.fromarray(np.clip(ga, 0, 255).astype('uint8'))
    cov = np.array(covers).astype(float); cov[..., :3] *= light
    covers = Image.fromarray(np.clip(cov, 0, 255).astype('uint8'))
    lightmap = Image.fromarray(np.clip(light / 1.35 * 255, 0, 255).astype('uint8'), 'RGB')

    walk = open_ & ~solid
    walk[:, :2] = False; walk[:, -2:] = False
    walk_im = Image.fromarray((walk * 255).astype('uint8')).filter(ImageFilter.MinFilter(7))
    wk = np.array(walk_im) > 127                                         # keep only ground joined to the market
    lab, _ = ndimage.label(wk)
    wk = lab == lab[FIRE[1] + 32, FIRE[0] - 24]
    walk_im = Image.fromarray((wk * 255).astype('uint8'))
    return ground, covers, lightmap, walk_im


if __name__ == '__main__':
    g, c, l, w = build()
    g2 = g.copy(); g2.alpha_composite(c); g2.save(HERE + '/map_warren_full.png')
    w.save(HERE + '/map_warren_walk.png')
    print('ok')
