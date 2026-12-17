"""Large explorable Act 1 maps: the Warren shanty town and Forge Street. Dense, lived-in, many people."""
import random, sys
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
from art import C, BASE, OUTFITS, BRAM, HOOD_DOWN, cobble, HAY, BARREL, CRATE, shadow, char
from houses import Canvas, tile_roof, wall, window, arch_window, door, vine, chimney, sign, flat_roof, house_small, house_big
from cast import build, CAST, pip
from env import patched_tent, campfire, cook_pot, junk_pile, wagon, bedroll, town_wall, forge, market_stall, circle

T = 16


def recolor(im, mapping):
    out = im.copy(); px = out.load()
    m = {C[a][:3]: C[b] for a, b in mapping.items()}
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3] and p[:3] in m: px[x, y] = m[p[:3]]
    return out


# ---------------- people ----------------
HEADS = {
    'short': HOOD_DOWN,
    'scarf': ["................", "......kkkk......", "....kkFFFFkk....", "...kFFfFFFFFk...", "...kFFFFFFFFk...",
              "...kFfSSSSfFk...", "...kFsSSSSsFk...", "...kFSeSSeSFk...", "...kFsSppSsFk...", "..kkFFsSSsFFkk.."],
    'bald': ["................", "................", ".....kkkkkk.....", "....kSSSSSSk....", "...kSSSWSSSSk...",
             "...ksSSSSSSsk...", "...ksSSSSSSsk...", "...ksSeSSeSsk...", "...ksSdDDdSsk...", "..kcCLdDDdLCck.."],
    'cap': ["................", "................", "....kkkkkkkk....", "...kBBBBBBBBk...", "..kbBBBBBBBBbk..",
            "...krSSSSSSrk...", "...ksSSSSSSsk...", "...ksSeSSeSsk...", "...ksSdDDdSsk...", "..kcCLdDDdLCck.."],
}
CLOTH = [('brown', 'clay', 'tan'), ('navy', 'blue', 'cyan'), ('wine', 'red', 'peach'), ('forest', 'leaf', 'green'),
         ('dusk', 'slate', 'grey'), ('purple', 'rose', 'peach'), ('plum', 'brown', 'clay'), ('deep', 'forest', 'leaf')]
UNDER = [('slate', 'grey', 'silver'), ('brown', 'tan', 'sand'), ('plum', 'clay', 'tan'), ('dusk', 'grey', 'silver')]
SKIN = [('skin2', 'skin'), ('brown', 'skin2'), ('clay', 'tan'), ('plum', 'brown')]
HAIR = [('ink', 'plum'), ('plum', 'brown'), ('brown', 'clay'), ('grey', 'silver'), ('night', 'dusk')]


def person(seed, child=False, poor=True):
    R = random.Random(seed)
    head = R.choice(['short', 'short', 'scarf', 'bald', 'cap', 'hood']) if poor else R.choice(['short', 'scarf', 'cap'])
    c, u, sk, hr = R.choice(CLOTH), R.choice(UNDER), R.choice(SKIN), R.choice(HAIR)
    beard = R.random() < .45 and head != 'scarf'
    rows = list(BRAM)
    if head != 'hood': rows[:10] = HEADS[head]
    pal = dict(BASE)
    pal.update({'c': c[0], 'C': c[1], 'L': c[2], 'g': u[0], 'G': u[1], 'W': u[2], 's': sk[0], 'S': sk[1], 'r': hr[0], 'R': hr[1],
                'd': hr[0] if beard else sk[0], 'D': hr[1] if beard else sk[1], 'F': c[1], 'f': c[0], 'B': c[1], 'b': c[0], 'p': 'peach',
                'y': R.choice(['sand', 'tan', 'brown', 'gold']), 'Y': 'clay', 'W2': 'white'})
    pal['F'] = R.choice(['wine', 'navy', 'leaf', 'gold', 'rose']) if head == 'scarf' else pal['F']
    pal['f'] = 'plum' if head == 'scarf' else pal['f']
    pal['W'] = u[2]
    im = Image.new('RGBA', (16, 24))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.': continue
            key = ch
            if y >= 20 and ch in 'fF': col = {'f': 'dusk', 'F': 'slate'}[ch]
            else: col = pal.get(key, pal.get(ch))
            im.putpixel((x, y), C[col])
    if poor and R.random() < .4:                      # a patch on the cloak
        px_, py_ = R.choice([(4, 13), (11, 15), (3, 17)]); im.putpixel((px_, py_), C[R.choice(['sand', 'tan', 'slate'])]); im.putpixel((px_ + 1, py_), C['plum'])
    if child:
        keep = [i for i in range(24) if i not in (12, 13, 16, 18, 19)]
        out = Image.new('RGBA', (16, 24))
        for ny, oy in enumerate(keep):
            for x in range(16): out.putpixel((x, ny + 5), im.getpixel((x, oy)))
        im = out
    return im


# ---------------- small props ----------------
def spr(rows, pal):
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.': im.putpixel((x, y), C[pal[ch]])
    return im


CHICKEN = spr(["...rr...", "..kWWk..", ".kWWeWyy", "kWWWWWk.", "kWWWWWk.", ".kWWWk..", "..y.y..."],
              {'r': 'red', 'k': 'plum', 'W': 'white', 'e': 'ink', 'y': 'gold'})
CAT = spr(["k.....k.", "kOk..kOk", "kOOOOOOk", "kOeOOeOk", ".kOOOOk.", ".kOOOOOk", ".kOkkOOk", ".kk..kk."],
          {'k': 'plum', 'O': 'orange', 'e': 'ink'})
GOAT = spr(["k.k.........", "kWk.........", ".kWWk.......", ".kWeWkkkkkk.", "..kWWWWWWWWk", "...kWWWWWWWk", "...kWkkkkWk.", "...kk....kk."],
           {'k': 'plum', 'W': 'silver', 'e': 'ink'})
RAINBARREL = spr([".kkkkkkk.", "kbAAAAAbk", "kbTTTTTbk", "kgGGGGGgk", "kbTTTTTbk", "kbTTTTTbk", "kgGGGGGgk", "kbTTTTTbk", ".kkkkkkk."],
                 {'k': 'plum', 'b': 'brown', 'A': 'blue', 'T': 'clay', 'g': 'slate', 'G': 'grey'})


def shack(seed):
    """A plank shack with a tarp or tin roof, odd sizes, patches, a door curtain."""
    R = random.Random(seed)
    w = R.choice([32, 40, 48, 56]); h = R.choice([36, 40, 44])
    cv = Canvas(w + 4, h + 6)
    roof_h = R.randrange(12, 18)
    roof = R.choice([('slate', 'grey', 'silver'), ('wine', 'red', 'peach'), ('navy', 'blue', 'cyan'), ('brown', 'clay', 'tan'), ('forest', 'leaf', 'green')])
    tilt = R.choice([-3, 0, 3])
    for x in range(w + 4):
        top = max(0, 2 + (tilt * x) // (w + 4) + (abs(tilt)))
        cv.r(x, top, 1, roof_h - top + 2, roof[1]); cv.p(x, top, 'plum')
        if x % 6 == 0: cv.r(x, top + 1, 1, roof_h - top, roof[0])
        if x % 6 == 2: cv.r(x, top + 1, 1, 2, roof[2])
    cv.r(0, roof_h + 2, w + 4, 2, 'plum')
    for _ in range(2):                                         # roof patch, stones holding it down
        x = R.randrange(4, w - 6); cv.r(x, 5, 6, 4, R.choice(['tan', 'slate', 'wine', 'sand'])); circle(cv, x + 3, 4, 1, 'grey')
    cv.r(2, roof_h + 4, w, h - roof_h - 4, 'plum')             # plank wall
    for x in range(3, w + 1, 4):
        c = R.choice(['brown', 'clay', 'brown', 'tan'])
        cv.r(x, roof_h + 4, 3, h - roof_h - 5, c); cv.r(x, roof_h + 4, 1, h - roof_h - 5, 'tan' if c != 'tan' else 'sand')
    cv.r(2, roof_h + 4, w, 2, 'plum')
    dx = R.randrange(6, w - 14)                                # doorway with a cloth curtain
    cv.r(dx, h - 18, 10, 18, 'plum'); cv.r(dx + 1, h - 17, 8, 17, 'ink')
    cur = R.choice(['wine', 'navy', 'rose', 'gold', 'leaf'])
    cv.r(dx + 1, h - 17, 4, 15, cur); cv.r(dx + 1, h - 17, 8, 2, cur); cv.p(dx + 3, h - 10, 'plum')
    if w > 36:                                                 # small window with a crate-board shutter
        wx = dx + 14 if dx + 22 < w else dx - 12
        cv.r(wx, roof_h + 9, 8, 7, 'plum'); cv.r(wx + 1, roof_h + 10, 6, 5, 'night')
        if R.random() < .5: cv.r(wx + 2, roof_h + 11, 4, 3, 'gold')
    cv.r(0, h + 2, w + 4, 3, (24, 20, 37, 70))
    return cv.im


def lean_to(seed):
    R = random.Random(seed); cv = Canvas(40, 30)
    col = R.choice(['wine', 'navy', 'slate', 'tan'])
    for i in range(14): cv.r(2, 4 + i, 36 - i, 1, col if i % 3 else 'plum')
    cv.r(2, 4, 2, 24, 'brown'); cv.r(36, 4, 2, 24, 'brown')
    cv.r(4, 18, 30, 10, 'ink'); cv.r(6, 22, 12, 4, R.choice(['wine', 'leaf', 'navy'])); cv.r(6, 22, 4, 4, 'sand')
    return cv.im


def stall_rickety(seed):
    R = random.Random(seed); cv = Canvas(40, 34)
    cloth = R.choice(['red', 'blue', 'leaf', 'gold', 'rose'])
    for x in range(40):
        sag = 2 + int(2 * abs(((x - 20) / 20)))
        cv.r(x, sag, 1, 8, cloth); cv.p(x, sag, 'plum'); cv.p(x, sag + 8, 'plum')
        if x % 5 == 0: cv.r(x, sag + 1, 1, 7, 'sand')
    cv.r(3, 10, 2, 22, 'brown'); cv.r(35, 10, 2, 22, 'brown')
    cv.r(2, 20, 36, 12, 'plum'); cv.r(3, 21, 34, 10, 'brown'); cv.r(3, 21, 34, 2, 'clay')
    goods = R.choice([['orange', 'gold', 'green'], ['silver', 'blue', 'cyan'], ['sand', 'tan', 'white'], ['red', 'peach', 'pink']])
    for x in range(5, 34, 3): cv.r(x, 18, 2, 3, R.choice(goods)); cv.p(x, 18, 'white')
    return cv.im


def fish_rack():
    cv = Canvas(36, 26)
    cv.r(2, 4, 2, 22, 'brown'); cv.r(32, 4, 2, 22, 'brown'); cv.r(0, 4, 36, 2, 'clay'); cv.r(0, 13, 36, 1, 'brown')
    for x in range(5, 31, 5):
        cv.r(x, 6, 3, 6, 'grey'); cv.r(x, 6, 1, 6, 'silver'); cv.p(x + 1, 12, 'slate')
        cv.r(x + 1, 14, 2, 5, 'tan'); cv.p(x + 1, 19, 'clay')
    return cv.im


def laundry_line(width, seed):
    R = random.Random(seed); cv = Canvas(width, 18)
    for x in range(width): cv.p(x, 2 + int(3 * (1 - ((x - width / 2) / (width / 2)) ** 2)), 'brown')
    x = 4
    while x < width - 8:
        cw = R.choice([5, 6, 8]); c = R.choice(['wine', 'navy', 'sand', 'rose', 'leaf', 'white', 'gold', 'blue'])
        y = 3 + int(3 * (1 - ((x + cw / 2 - width / 2) / (width / 2)) ** 2))
        cv.r(x, y, cw, R.randrange(6, 11), c); cv.r(x + cw - 1, y, 1, 8, 'plum')
        x += cw + R.randrange(2, 5)
    return cv.im


def bench():
    cv = Canvas(30, 12)
    cv.r(0, 2, 30, 4, 'plum'); cv.r(1, 3, 28, 2, 'clay'); cv.r(1, 3, 28, 1, 'tan'); cv.r(3, 6, 2, 6, 'brown'); cv.r(25, 6, 2, 6, 'brown')
    return cv.im


def well():
    cv = Canvas(24, 28)
    circle(cv, 12, 18, 9, 'plum'); circle(cv, 12, 18, 8, 'grey'); circle(cv, 12, 18, 5, 'night'); circle(cv, 10, 16, 2, 'dusk')
    cv.r(2, 0, 2, 18, 'brown'); cv.r(20, 0, 2, 18, 'brown'); cv.r(0, 0, 24, 3, 'wine'); cv.r(0, 0, 24, 1, 'red')
    cv.r(11, 3, 1, 8, 'grey'); cv.r(9, 10, 5, 4, 'brown')
    return cv.im


def cart():
    cv = Canvas(40, 26)
    cv.r(2, 6, 32, 10, 'plum'); cv.r(3, 7, 30, 8, 'brown'); cv.r(3, 7, 30, 2, 'clay')
    for x in range(6, 32, 3): cv.r(x, 4, 2, 3, 'sand' if x % 2 else 'tan')
    circle(cv, 10, 18, 6, 'plum'); circle(cv, 10, 18, 4, 'brown'); circle(cv, 10, 18, 1, 'clay')
    circle(cv, 28, 18, 6, 'plum'); circle(cv, 28, 18, 4, 'brown'); circle(cv, 28, 18, 1, 'clay')
    cv.r(34, 10, 6, 2, 'brown')
    return cv.im


def fence(n, horizontal=True):
    cv = Canvas(n * 8 + 2, 14)
    cv.r(0, 4, n * 8 + 2, 2, 'brown'); cv.r(0, 9, n * 8 + 2, 2, 'brown')
    for i in range(n + 1): cv.r(i * 8, 1, 2, 13, 'plum'); cv.r(i * 8, 1, 1, 13, 'clay')
    return cv.im


def oven():
    cv = Canvas(28, 26)
    for dy in range(-12, 1):
        hw = int((144 - dy * dy) ** .5)
        cv.r(14 - hw, 14 + dy, hw * 2, 1, 'clay' if dy > -10 else 'tan')
    cv.r(2, 14, 24, 12, 'clay'); cv.r(2, 24, 24, 2, 'brown')
    cv.r(9, 12, 10, 10, 'plum'); cv.r(10, 14, 8, 8, 'orange'); cv.r(11, 16, 6, 6, 'gold')
    for i, (x, y) in enumerate([(14, 0), (12, -2), (15, -4)]): cv.p(x, y + 2, (192, 203, 220, 160 - i * 40))
    return cv.im


def puddle(seed):
    R = random.Random(seed); cv = Canvas(20, 8)
    for _ in range(30):
        x, y = R.randrange(2, 18), R.randrange(1, 7); cv.p(x, y, 'dusk')
    cv.r(5, 3, 8, 2, 'slate'); cv.p(7, 3, 'silver')
    return cv.im


# ---------------- map building ----------------
class Map:
    def __init__(self, w, h):
        self.w, self.h = w, h; self.im = Image.new('RGBA', (w * T, h * T)); self.items = []

    def ground(self, fn):
        for ty in range(self.h):
            for tx in range(self.w): self.im.alpha_composite(fn(tx, ty), (tx * T, ty * T))

    def put(self, sprite, x, y, z=None):
        self.items.append((y + sprite.height if z is None else z, sprite, x, y))

    def render(self):
        for _, s, x, y in sorted(self.items, key=lambda t: t[0]): self.im.alpha_composite(s, (int(x), int(y)))
        return self.im


def dirt_tile(seed, light=False):
    R = random.Random(seed); cv = Canvas(T, T)
    cv.r(0, 0, T, T, 'tan' if light else 'clay')
    for _ in range(14): cv.p(R.randrange(T), R.randrange(T), R.choice(['tan', 'brown', 'skin2', 'clay', 'sand'] if light else ['tan', 'brown', 'skin2', 'clay']))
    if R.random() < .12:
        for _ in range(4): cv.p(R.randrange(T), R.randrange(T), R.choice(['leaf', 'forest', 'green']))
    if R.random() < .05: cv.r(R.randrange(12), R.randrange(13), 3, 2, 'grey')
    return cv.im


def grass_tile(seed):
    R = random.Random(seed); cv = Canvas(T, T)
    cv.r(0, 0, T, T, 'leaf')
    for _ in range(7):
        x, y = R.randrange(T), R.randrange(T - 1); cv.p(x, y, 'green'); cv.p(x, y + 1, 'forest')
    if R.random() < .1: cv.p(R.randrange(2, 14), R.randrange(2, 14), R.choice(['yellow', 'pink', 'white']))
    return cv.im


def scatter_people(m, n, area, seed, child_rate=.18, poor=True, avoid=()):
    R = random.Random(seed)
    x0, y0, x1, y1 = area
    placed = 0; tries = 0
    while placed < n and tries < n * 30:
        tries += 1
        x, y = R.randrange(x0, x1), R.randrange(y0, y1)
        if any(ax0 <= x <= ax1 and ay0 <= y <= ay1 for (ax0, ay0, ax1, ay1) in avoid): continue
        p = person(R.randrange(10 ** 6), child=R.random() < child_rate, poor=poor)
        if R.random() < .5: p = p.transpose(Image.FLIP_LEFT_RIGHT)
        m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(p, x, y)
        placed += 1


def build_warren():
    R = random.Random(7)
    m = Map(56, 38)
    road = lambda tx, ty: 26 <= tx <= 29 or (ty >= 34 and 20 <= tx <= 35)
    m.ground(lambda tx, ty: dirt_tile(tx * 97 + ty * 13, light=road(tx, ty)) if not (ty > 35 and (tx < 6 or tx > 50)) else grass_tile(tx + ty))
    m.im.alpha_composite(town_wall(56), (0, -4))
    # shacks in irregular blocks either side of the road, with alleys between
    blocks = [(1, 5, 11, 13), (13, 5, 24, 12), (31, 5, 42, 12), (44, 5, 55, 13),
              (1, 16, 9, 24), (36, 16, 46, 23), (48, 16, 55, 25),
              (1, 27, 12, 35), (14, 26, 23, 33), (36, 27, 45, 35), (47, 28, 55, 35)]
    seed = 100
    for (bx0, by0, bx1, by1) in blocks:
        y = by0 * T
        while y < by1 * T - 30:
            x = bx0 * T + R.randrange(0, 8)
            rowh = 0
            while x < bx1 * T - 34:
                s = shack(seed); seed += 1
                if x + s.width > bx1 * T: break
                m.put(s, x, y + R.randrange(0, 6)); x += s.width + R.randrange(2, 10); rowh = max(rowh, s.height)
                if R.random() < .3:
                    m.put(RAINBARREL, x - 6, y + s.height - 10)
            y += rowh + R.randrange(18, 30)
    # tents and lean-tos filling the gaps
    for (x, y, k) in [(12, 14, 't'), (43, 14, 'l'), (10, 25, 'l'), (24, 34, 't'), (46, 26, 'l'), (33, 25, 't'), (18, 14, 'l')]:
        m.put(patched_tent(x * y, R.choice([('clay', 'tan', 'brown'), ('navy', 'blue', 'night'), ('wine', 'red', 'plum')])) if k == 't' else lean_to(x + y), x * T, y * T)
    # central square: Mags's wagon, the big fire, a well, benches, stalls
    sq = (21, 15, 34, 24)
    m.put(wagon(), 33 * T, 16 * T)
    m.put(campfire(0), 26 * T, 19 * T + 6); m.put(cook_pot(), 26 * T + 1, 19 * T - 6)
    m.put(bench(), 23 * T, 19 * T + 8); m.put(bench(), 29 * T, 21 * T); m.put(bench(), 25 * T, 22 * T)
    m.put(well(), 22 * T, 15 * T)
    for i, x in enumerate([14, 17, 20]): m.put(stall_rickety(i + 5), x * T, 12 * T + 8)
    for i, x in enumerate([36, 39]): m.put(stall_rickety(i + 9), x * T, 24 * T)
    # Hob's junkyard (east), Sim's corner (west), drying racks, goat pen, laundry
    for (x, y) in [(47, 26), (50, 27), (48, 29), (52, 30)]: m.put(junk_pile(x * y), x * T, y * T)
    m.put(cart(), 45 * T, 30 * T)
    m.put(fence(6), 2 * T, 25 * T); m.put(fence(6), 2 * T, 28 * T + 8)
    for (x, y) in [(3, 26), (5, 27), (6, 26)]: m.put(GOAT, x * T, y * T + 4)
    for (x, y) in [(14, 25), (18, 25)]: m.put(fish_rack(), x * T, y * T)
    for (x, y, w) in [(11, 13, 60), (40, 13, 70), (9, 24, 50), (23, 25, 64), (44, 24, 58), (12, 34, 70)]: m.put(laundry_line(w, x + y), x * T, y * T, z=y * T + 40)
    for (x, y) in [(20, 24), (31, 14), (8, 15), (42, 26), (29, 30)]: m.put(CHICKEN, x * T + 4, y * T + 8)
    for (x, y) in [(13, 24), (35, 15), (24, 30)]: m.put(CAT, x * T, y * T + 6)
    for (x, y) in [(28, 26), (27, 10), (16, 30), (40, 34)]: m.put(puddle(x + y), x * T, y * T + 6)
    for (x, y) in [(30, 14), (21, 22), (34, 22)]: m.put(BARREL, x * T, y * T)
    for (x, y) in [(31, 14), (22, 23)]: m.put(CRATE, x * T + 6, y * T + 2)
    for (x, y) in [(5, 30), (8, 31)]: m.put(bedroll(R.choice(['wine', 'navy', 'leaf']), 'plum'), x * T, y * T)
    # small fires in alleys
    for (x, y) in [(12, 22), (44, 33), (19, 9)]: m.put(campfire(1), x * T, y * T)
    # the cast in their places
    def cast(name, x, y, flip=False):
        im = build(name, CAST[name]) if name in CAST else char('rags', hood=False)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(im, x, y)
    cast('Old Mags', 31 * T, 19 * T); cast('Bram', 28 * T, 21 * T); cast('Hob', 49 * T + 6, 28 * T + 6)
    cast('Quiet Nell', 42 * T, 15 * T, True); cast('Sim', 7 * T, 22 * T); cast('Brack', 29 * T, 9 * T); cast('Wren', 37 * T + 4, 25 * T + 10)
    m.put(pip(), 27 * T, 23 * T + 8)
    # many residents
    scatter_people(m, 22, (21 * T, 15 * T, 34 * T, 24 * T), 1, avoid=[(25 * T, 18 * T, 28 * T, 21 * T)])
    scatter_people(m, 14, (26 * T, 2 * T, 30 * T, 37 * T), 2)
    scatter_people(m, 22, (1 * T, 5 * T, 55 * T, 37 * T), 3)
    return m.render()


def row_house(seed, w):
    """Narrow town houses joined in a terrace: varied colours, balconies, shop fronts."""
    R = random.Random(seed)
    im = house_small(seed) if w == 'small' else house_big(seed)
    swaps = R.choice([{}, {'navy': 'forest', 'blue': 'leaf'}, {'navy': 'wine', 'blue': 'red'}, {'navy': 'plum', 'blue': 'brown'}])
    if R.random() < .35: swaps.update({'terra': 'tan', 'rust': 'clay', 'orange': 'sand'})
    if R.random() < .3: swaps.update({'sand': 'peach', 'white': 'skin', 'tan': 'skin2'})
    return recolor(im, swaps) if swaps else im


def build_forge_street():
    R = random.Random(11)
    m = Map(56, 38)
    street = lambda tx, ty: 13 <= ty <= 17 or 27 <= tx <= 30 or 31 <= ty <= 34
    m.ground(lambda tx, ty: cobble(tx * 13 + ty * 7) if street(tx, ty) else dirt_tile(tx * 5 + ty, light=True))
    # north terrace (y 4..12) facing the main street, the forge in the middle
    x = 0
    i = 0
    while x < 56 * T:
        if 25 * T <= x < 33 * T and i > 0 and 'forge_done' not in locals():
            f = forge(); m.put(f, 27 * T - 8, 13 * T - f.height + 4); x = 27 * T - 8 + f.width + 2; forge_done = True; i += 1; continue
        h = row_house(300 + i, R.choice(['small', 'small', 'big']))
        m.put(h, x, 13 * T - h.height + 4); x += h.width - 2; i += 1
    # south terrace (y 18..30) and east-west lane
    x = 0
    while x < 56 * T:
        if 26 * T <= x < 31 * T: x = 31 * T; continue
        h = row_house(500 + i, R.choice(['small', 'big', 'small'])); i += 1
        m.put(h, x, 30 * T - h.height + 6); x += h.width - 2
    # bakery: an oven and bread stall by the lane
    m.put(oven(), 33 * T, 31 * T); m.put(stall_rickety(40), 36 * T, 31 * T)
    # small plaza with a well at the crossing
    m.put(well(), 31 * T, 16 * T - 4)
    m.put(bench(), 24 * T, 17 * T); m.put(bench(), 34 * T, 17 * T)
    for (x, y, w) in [(8, 13, 70), (44, 13, 60), (27, 20, 62)]: m.put(laundry_line(w, x * y), x * T, y * T + 4, z=y * T + 20)
    for (x, y) in [(12, 16), (40, 15), (20, 32)]: m.put(CAT, x * T, y * T + 6)
    m.put(cart(), 45 * T, 16 * T); m.put(HAY, 47 * T + 8, 15 * T + 6)
    for (x, y) in [(3, 17), (17, 13), (50, 17), (36, 13)]: m.put(BARREL, x * T, y * T + 4)
    for (x, y) in [(18, 13), (51, 17)]: m.put(CRATE, x * T, y * T + 6)
    for (x, y) in [(22, 14), (39, 33)]: m.put(puddle(x * y), x * T, y * T)
    # neighbours and passers-by; a Ledger guard nailing up notices further down the street
    scatter_people(m, 26, (1 * T, 13 * T, 55 * T, 17 * T), 21, child_rate=.15, poor=False, avoid=[(26 * T, 13 * T, 31 * T, 15 * T)])
    scatter_people(m, 10, (27 * T, 18 * T, 30 * T, 30 * T), 22, poor=False)
    scatter_people(m, 12, (1 * T, 31 * T, 55 * T, 34 * T), 23, poor=False)
    g = char('guard', {'s': 'skin2', 'S': 'skin'}); m.put(shadow(12), 41 * T + 2, 14 * T + 22, z=14 * T + 23); m.put(g, 41 * T, 14 * T)
    m.put(shadow(12), 29 * T + 2, 15 * T + 22, z=15 * T + 23); m.put(char('rags'), 29 * T, 15 * T)
    return m.render()


if __name__ == '__main__':
    for name, fn, focus in [('warren', build_warren, (20 * T, 12 * T)), ('forge_street', build_forge_street, (20 * T, 6 * T))]:
        img = fn()
        img.save(fHERE + '/map_{name}.png')
        img.resize((img.width, img.height), Image.NEAREST).save(fHERE + '/map_{name}_full.png')
        crop = img.crop((focus[0], focus[1], focus[0] + 240, focus[1] + 150)).resize((960, 600), Image.NEAREST)
        crop.save(fHERE + '/map_{name}_close.png')
    print('ok')


# ---------------- pass 2: density, clutter, groups ----------------
import math
def noise2(x, y, seed=0):
    return (math.sin(x * .37 + seed) + math.sin(y * .41 + seed * 1.7) + math.sin((x + y) * .23 + seed * .3) + math.sin((x - y) * .19)) / 4
SACK = spr([".kk..", "kTTk.", "kTtTk", "kTTTk", ".kkk."], {'k': 'plum', 'T': 'tan', 't': 'sand'})
POT = spr([".kkk.", "kGGGk", "kgGgk", ".kgk."], {'k': 'plum', 'G': 'clay', 'g': 'rust'})
WOOD = spr(["..kkkk..", ".kbBbBk.", "kbBbBbBk", "kBbBbBbk", ".kkkkkk."], {'k': 'plum', 'b': 'brown', 'B': 'clay'})
BASKET = spr([".kkkkk.", "kYyYyYk", "kyYyYyk", ".kkkkk."], {'k': 'brown', 'Y': 'gold', 'y': 'tan'})
PLANT = spr(["..g.g..", ".gGgGg.", "..gGg..", ".kRRRk.", ".kRRRk.", "..kkk.."], {'g': 'leaf', 'G': 'green', 'k': 'plum', 'R': 'rust'})


def rug(seed):
    R = random.Random(seed); cv = Canvas(20, 10)
    a, b = R.choice([('wine', 'gold'), ('navy', 'sand'), ('rose', 'peach'), ('forest', 'gold')])
    cv.r(0, 0, 20, 10, 'plum'); cv.r(1, 1, 18, 8, a); cv.r(3, 3, 14, 4, b); cv.r(5, 4, 10, 2, a)
    return cv.im


def tree_sprite(seed):
    R = random.Random(seed); cv = Canvas(28, 34)
    cv.r(12, 20, 4, 14, 'plum'); cv.r(13, 20, 2, 13, 'brown')
    for (r_, c, ox, oy) in [(12, 'deep', 0, 1), (11, 'forest', 0, 0), (8, 'leaf', -2, -2), (4, 'green', -4, -4)]:
        circle(cv, 14 + ox, 13 + oy, r_, c)
    if R.random() < .5:
        for _ in range(5): cv.p(R.randrange(6, 22), R.randrange(6, 20), R.choice(['orange', 'gold']))
    cv.r(6, 32, 16, 2, (24, 20, 37, 70))
    return cv.im


def clutter_at(m, x, y, R, n=3):
    for _ in range(n):
        s = R.choice([SACK, POT, WOOD, BASKET, PLANT, BARREL, CRATE, RAINBARREL, POT, SACK])
        m.put(s, x + R.randrange(-10, 30), y + R.randrange(-4, 8))


def groups(m, centers, seed, poor=True):
    R = random.Random(seed)
    for (cx, cy, n) in centers:
        for i in range(n):
            a = i / n * 6.28 + R.random() * .6
            x = int(cx + 24 * (1 + R.random() * .4) * __import__('math').cos(a)) - 8
            y = int(cy + 13 * (1 + R.random() * .4) * __import__('math').sin(a)) - 22
            p = person(R.randrange(10 ** 6), child=R.random() < .15, poor=poor)
            if x > cx - 8: p = p.transpose(Image.FLIP_LEFT_RIGHT)
            m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(p, x, y)


def build_warren2():
    R = random.Random(9)
    m = Map(56, 38)
    def gtile(tx, ty):
        if ty > 35 and (tx < 8 or tx > 48): return grass_tile(tx + ty)
        return dirt_tile(tx * 97 + ty * 13, light=(26 <= tx <= 28))
    m.ground(gtile)
    m.im.alpha_composite(town_wall(56), (0, -4))
    blocks = [(0, 4, 25, 13), (30, 4, 56, 13), (0, 16, 20, 24), (36, 16, 56, 24), (0, 27, 25, 36), (30, 27, 56, 36)]
    seed = 200
    for (bx0, by0, bx1, by1) in blocks:
        y = by0 * T
        while y < by1 * T - 34:
            x = bx0 * T + R.randrange(-6, 4); rowh = 0
            while x < bx1 * T - 30:
                s = shack(seed); seed += 1
                if x + s.width > bx1 * T + 6: break
                if R.random() < .12: x += R.randrange(20, 40); continue
                yy = y + R.randrange(-8, 9)
                if R.random() < .2:
                    top = shack(seed + 999); m.put(top, x + R.randrange(-4, 6), yy - top.height + 14, z=yy + 1)
                m.put(s, x, yy); rowh = max(rowh, s.height)
                if R.random() < .7: clutter_at(m, x + 4, yy + s.height - 8, R, R.randrange(1, 4))
                if R.random() < .15: m.put(rug(seed), x + 6, yy + s.height + 2, z=yy + s.height - 4)
                x += s.width + R.randrange(-2, 4)
            y += rowh + R.randrange(14, 20)
            if y < by1 * T - 40 and R.random() < .8:
                m.put(laundry_line(R.randrange(60, 120), seed), bx0 * T + R.randrange(0, 80), y - 16, z=y)
    # the square
    m.put(wagon(), 33 * T - 8, 15 * T + 4)
    m.put(campfire(0), 25 * T + 8, 19 * T + 6); m.put(cook_pot(), 25 * T + 9, 19 * T - 6)
    for (x, y) in [(22, 19), (28, 21), (24, 22)]: m.put(bench(), x * T, y * T + 8)
    m.put(well(), 21 * T, 14 * T + 4)
    for i, x in enumerate([22, 25, 31]): m.put(stall_rickety(i + 5), x * T, 24 * T + 4)
    for (x, y) in [(31, 22), (20, 23)]: m.put(rug(x * y), x * T, y * T)
    for (x, y) in [(23, 16), (32, 21), (20, 21)]: clutter_at(m, x * T, y * T, R, 3)
    # trees at the edges, goats, chickens, cats, puddles
    for (x, y) in [(1, 34), (4, 35), (50, 34), (53, 35), (19, 24), (35, 24)]: m.put(tree_sprite(x * y), x * T, y * T - 8)
    for (x, y) in [(21, 26), (23, 27), (34, 26)]: m.put(GOAT, x * T, y * T + 6)
    for (x, y) in [(24, 25), (29, 17), (33, 25), (27, 13), (19, 14)]: m.put(CHICKEN, x * T + 4, y * T + 8)
    for (x, y) in [(30, 24), (35, 15), (21, 25)]: m.put(CAT, x * T, y * T + 6)
    for (x, y) in [(27, 26), (27, 11), (28, 31)]: m.put(puddle(x + y), x * T, y * T + 6)
    # cast
    def cast(name, x, y, flip=False):
        im = build(name, CAST[name]) if name in CAST else char('rags', hood=False)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(im, x, y)
    cast('Old Mags', 31 * T, 18 * T); cast('Bram', 28 * T - 4, 20 * T); cast('Hob', 45 * T, 25 * T)
    cast('Quiet Nell', 29 * T, 12 * T, True); cast('Sim', 18 * T, 15 * T); cast('Brack', 26 * T, 6 * T); cast('Wren', 34 * T, 22 * T + 6)
    m.put(pip(), 27 * T, 22 * T + 8)
    # people in groups: around the fire, at stalls, in alleys, kids playing; plus some walking the road
    groups(m, [(26 * T + 20, 20 * T + 6, 5), (23 * T + 20, 26 * T + 4, 3), (32 * T + 10, 26 * T + 4, 3), (21 * T + 10, 16 * T + 8, 3),
               (8 * T, 15 * T, 3), (44 * T, 15 * T, 3), (12 * T, 26 * T, 2), (48 * T, 26 * T, 3), (6 * T, 37 * T - 8, 2),
               (40 * T, 37 * T - 8, 2), (15 * T, 4 * T + 4, 2), (42 * T, 4 * T + 4, 2)], 31)
    scatter_people(m, 10, (26 * T, 3 * T, 29 * T, 36 * T), 32)
    return m.render()


def build_forge_street2():
    R = random.Random(12)
    m = Map(56, 38)
    street = lambda tx, ty: 13 <= ty <= 16 or 27 <= tx <= 30 or 31 <= ty <= 33
    def gtile(tx, ty):
        if street(tx, ty): return cobble(tx * 13 + ty * 7)
        return grass_tile(tx * 7 + ty) if noise2(tx, ty, 3) > -.15 else dirt_tile(tx + ty * 3, light=True)
    m.ground(gtile)
    i = 0

    def terrace(y_front, skip=None, forge_at=None):
        nonlocal i
        x = -6
        while x < 56 * T:
            if skip and skip[0] * T <= x < skip[1] * T: x = skip[1] * T; continue
            if forge_at and x + 80 > forge_at * T:
                f = forge(); m.put(f, forge_at * T, y_front - f.height + 4); x = forge_at * T + f.width - 2; forge_at = None; continue
            h = row_house(700 + i, R.choice(['small', 'small', 'big'])); i += 1
            m.put(h, x, y_front - h.height + 4); clutter_at(m, x + 4, y_front - 6, R, R.randrange(0, 3)); x += h.width - 4
    terrace(7 * T, skip=(27, 31))          # back row behind the forge street
    terrace(13 * T, skip=(27, 31), forge_at=20)
    terrace(24 * T, skip=(27, 31))
    terrace(31 * T, skip=(27, 31))
    terrace(38 * T + 4, skip=(27, 31))
    for (x, y) in [(28, 3), (29, 9), (28, 20), (29, 26)]: m.put(tree_sprite(x * y), x * T, y * T)
    m.put(well(), 31 * T + 4, 13 * T + 6)
    m.put(bench(), 24 * T, 16 * T); m.put(bench(), 34 * T, 16 * T)
    m.put(oven(), 33 * T, 33 * T - 10); m.put(stall_rickety(41), 36 * T, 33 * T - 14)
    for (x, y, w) in [(4, 13, 70), (44, 13, 60), (27, 18, 62), (10, 31, 80)]: m.put(laundry_line(w, x * y), x * T, y * T + 2, z=y * T + 14)
    for (x, y) in [(12, 15), (40, 14), (20, 32), (29, 22)]: m.put(CAT, x * T, y * T + 6)
    m.put(cart(), 45 * T, 15 * T); m.put(HAY, 47 * T + 8, 14 * T + 10)
    for (x, y) in [(22, 14), (39, 32), (29, 30)]: m.put(puddle(x * y), x * T, y * T)
    groups(m, [(11 * T, 15 * T + 6, 3), (24 * T, 15 * T + 12, 3), (36 * T, 15 * T + 12, 2), (50 * T, 15 * T + 8, 3),
               (34 * T, 33 * T, 3), (8 * T, 33 * T, 2), (45 * T, 33 * T, 2)], 41, poor=False)
    scatter_people(m, 12, (1 * T, 13 * T, 55 * T, 16 * T), 42, poor=False, avoid=[(20 * T, 12 * T, 27 * T, 15 * T)])
    scatter_people(m, 6, (27 * T, 17 * T, 30 * T, 30 * T), 43, poor=False)
    g = char('guard', {'s': 'skin2', 'S': 'skin'}); m.put(shadow(12), 41 * T + 2, 13 * T + 22, z=13 * T + 23); m.put(g, 41 * T, 13 * T)
    m.put(shadow(12), 23 * T + 2, 13 * T + 26, z=13 * T + 27); m.put(char('rags'), 23 * T, 13 * T + 4)
    return m.render()


def save_all():
    for name, fn, focus in [('warren', build_warren2, (20 * T, 14 * T)), ('forge_street', build_forge_street2, (14 * T, 6 * T))]:
        img = fn(); img.save(fHERE + '/map_{name}_full.png')
        img.crop((focus[0], focus[1], focus[0] + 240, focus[1] + 150)).resize((960, 600), Image.NEAREST).save(fHERE + '/map_{name}_close.png')


# ---------------- pass 3: hand-laid Warren ----------------
import numpy as np

W3, H3 = 56 * T, 40 * T
# Hand-drawn path network (pixel coords), each a polyline with a width.
PATHS = [
    # main road: in through the gate, bending west, then back east, out to the woods road
    ([(448, 40), (446, 110), (432, 170), (408, 230), (404, 290), (418, 350), (446, 410), (470, 470), (472, 540), (460, 640)], 44),
    # the market lane: curves west from the square past the stalls, ends at the goat pen
    ([(400, 300), (340, 296), (288, 310), (236, 300), (186, 316), (140, 340), (104, 360)], 26),
    # east alley to Hob's junkyard, with a kink
    ([(430, 250), (500, 236), (560, 250), (606, 230), (668, 248), (730, 286), (770, 330)], 24),
    # north-west alley hugging the wall, dead-ends behind shacks
    ([(440, 96), (380, 92), (300, 100), (220, 92), (150, 110), (96, 104)], 20),
    # north-east alley
    ([(452, 92), (540, 100), (620, 92), (700, 108), (780, 98), (850, 112)], 20),
    # crooked alley south-west
    ([(410, 380), (350, 400), (300, 430), (280, 480), (240, 520), (180, 540), (120, 590)], 22),
    # south-east alley to Sim's corner
    ([(468, 470), (540, 460), (600, 480), (650, 520), (700, 530), (760, 570)], 22),
    # short connectors and dead ends
    ([(236, 300), (230, 240), (240, 180), (220, 130)], 16),
    ([(606, 230), (612, 180), (600, 140)], 16),
    ([(300, 430), (330, 470), (340, 520)], 14),
    ([(600, 480), (590, 540), (610, 600)], 14),
    ([(150, 110), (130, 170), (110, 220), (80, 250)], 16),
    ([(700, 108), (720, 170), (760, 200)], 16),
]
STACK = .18
SQUARE = (404, 290, 70, 46)   # centre x, y, radius x, y (the square around the fire)


def path_mask():
    m = np.zeros((H3, W3), bool)
    yy, xx = np.mgrid[0:H3, 0:W3]
    for pts, w in PATHS:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) / 4) + 1
            for i in range(n + 1):
                cx, cy = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
                r = w / 2
                x_a, x_b, y_a, y_b = int(max(0, cx - r)), int(min(W3, cx + r + 1)), int(max(0, cy - r)), int(min(H3, cy + r + 1))
                sub = (xx[y_a:y_b, x_a:x_b] - cx) ** 2 + (yy[y_a:y_b, x_a:x_b] - cy) ** 2 <= r * r
                m[y_a:y_b, x_a:x_b] |= sub
    cx, cy, rx, ry = SQUARE
    m |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    return m


def build_warren3():
    R = random.Random(21)
    mask = path_mask()
    m = Map(56, 40)
    # ground: dark dirt everywhere, worn light dirt on the paths with ragged edges
    base = Image.new('RGBA', (W3, H3))
    for ty in range(40):
        for tx in range(56): base.alpha_composite(dirt_tile(tx * 97 + ty * 13), (tx * T, ty * T))
    px = base.load()
    lightc = [C[c] for c in ('tan', 'tan', 'sand', 'skin2', 'tan')]
    edge = np.zeros_like(mask)
    edge[1:-1, 1:-1] = mask[1:-1, 1:-1] & ~(mask[:-2, 1:-1] & mask[2:, 1:-1] & mask[1:-1, :-2] & mask[1:-1, 2:])
    ys, xs = np.nonzero(mask)
    for y, x in zip(ys, xs):
        if edge[y, x] and R.random() < .5: continue
        px[x, y] = lightc[(x * 7 + y * 13 + (x * y) % 5) % 5] if R.random() < .93 else C['clay']
    m.im = base
    # open country along the north edge: grass, scrub and trees; the road runs off towards the town far away
    north = Image.new('RGBA', (W3, 56))
    for ty in range(4):
        for tx in range(56): north.alpha_composite(grass_tile(tx * 3 + ty * 11), (tx * T, ty * T))
    base.paste(north, (0, 0), Image.fromarray(((~mask[:56, :]) * 255).astype('uint8')))
    for x in list(range(0, 400, 34)) + list(range(500, W3, 34)):
        m.put(tree_sprite(x), x + R.randrange(-6, 6), R.randrange(-14, 10))
    sp = Canvas(60, 18); sp.r(28, 2, 3, 16, 'brown'); sp.r(10, 0, 40, 9, 'plum'); sp.r(11, 1, 38, 7, 'clay'); sp.r(11, 1, 38, 1, 'tan')
    for i in range(6): sp.r(15 + i * 5, 3, 3, 1, 'plum')
    sp.r(44, 2, 4, 5, 'plum'); sp.r(45, 3, 3, 3, 'sand')
    m.put(sp.im, 470, 60)                                   # signpost: "to town", pointing north
    # place shacks along the paths, never on them, packed but irregular
    occ = np.zeros((H3, W3), bool); occ[:60, :] = True
    occ[mask] = True
    cx_, cy_ = SQUARE[0], SQUARE[1]
    occ[cy_ - 70: cy_ + 40, cx_ + 30: cx_ + 110] = True          # room for the wagon
    occ[cy_ - 60: cy_ - 10, cx_ - 90: cx_ - 40] = True           # room for the well
    occ[340:400, 50:150] = True; occ[280:370, 680:800] = True    # goat pen, junkyard
    dist_ok = lambda x, y, w, h: mask[max(0, y + h - 8): min(H3, y + h + 26), max(0, x): min(W3, x + w)].any()
    cands = [(x, y) for y in range(56, H3 - 40, 6) for x in range(-8, W3 - 30, 6)]
    R.shuffle(cands)
    placed = []
    seed = 400
    for (x, y) in cands:
        if len(placed) > 260: break
        s = shack(seed)
        w, h = s.width, s.height
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W3, x + w), min(H3, y + h)
        if x1 - x0 < w - 10 or y1 - y0 < h: continue
        if occ[y0:y1, x0:x1].any(): continue
        if not dist_ok(x, y, w, h) and R.random() < .35: continue    # mostly line the alleys, then fill the backs
        seed += 1
        occ[y0 + 6:y1 + 2, x0 + 2:x1 - 2] = True
        m.put(s, x, y); placed.append((x, y, w, h))
        front_y = y + h
        if R.random() < .75: clutter_at(m, x + 4, front_y - 8, R, R.randrange(1, 4))
        if R.random() < .12: m.put(rug(seed), x + 6, front_y + 1, z=front_y - 4)
        if R.random() < STACK and y > 120:
            top = shack(seed + 999); top.info['kind'] = 'walk'   # an upper storey: people pass underneath
            m.put(top, x + R.randrange(-2, 4), y - top.height + 14, z=y + 1)
    # fill the gaps with tents, lean-tos, junk, bedrolls and small vegetable patches
    def veg_patch(sd):
        rr = random.Random(sd); cv = Canvas(34, 22)
        cv.r(0, 0, 34, 22, 'brown')
        for yy in range(2, 21, 4):
            cv.r(1, yy, 32, 2, 'plum')
            for xx in range(2, 32, 3): cv.p(xx, yy - 1, rr.choice(['leaf', 'green', 'forest'])); cv.p(xx, yy - 2, 'green')
        return cv.im
    smalls = [lambda sd: patched_tent(sd, random.Random(sd).choice([('clay', 'tan', 'brown'), ('navy', 'blue', 'night'), ('wine', 'red', 'plum'), ('forest', 'leaf', 'deep')])),
              lean_to, junk_pile, veg_patch, lambda sd: bedroll(random.Random(sd).choice(['wine', 'navy', 'leaf', 'gold']), 'plum')]
    n_small = 0
    for (pool, cap) in [(smalls[:4], 90), (smalls[2:5], 18)]:
      R.shuffle(cands); got = 0
      for (x, y) in cands:
        if got >= cap: break
        sp = R.choice(pool)(seed); seed += 1
        w, h = sp.width, sp.height
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W3, x + w), min(H3, y + h)
        if x1 - x0 < w or y1 - y0 < h or occ[max(0,y0-4):y1+4, max(0,x0-4):x1+4].any(): continue
        occ[y0 + 2:y1, x0 + 2:x1 - 2] = True; m.put(sp, x, y); got += 1
        if R.random() < .3: clutter_at(m, x, y + h - 6, R, 1)
    # laundry strung across alleys between facing shacks
    for i in range(14):
        a, b = R.sample(placed, 2)
        if abs((a[1] + a[3]) - (b[1] + b[3])) < 60 and 30 < abs(a[0] - b[0]) < 120:
            x = min(a[0], b[0]) + 10; y = min(a[1], b[1]) + 18
            m.put(laundry_line(abs(a[0] - b[0]), i), x, y, z=max(a[1] + a[3], b[1] + b[3]))
    # the square: wagon, fire, benches, well, stalls on the market lane
    cx, cy = SQUARE[0], SQUARE[1]
    m.put(wagon(), cx + 40, cy - 40)
    m.put(campfire(0), cx - 12, cy - 4); m.put(cook_pot(), cx - 11, cy - 16)
    for (dx, dy) in [(-52, 2), (18, 18), (-30, 26)]: m.put(bench(), cx + dx, cy + dy)
    m.put(well(), cx - 74, cy - 46)
    for i, (sx, sy) in enumerate([(300, 268), (250, 276), (196, 286), (150, 306)]): m.put(stall_rickety(i + 70), sx, sy)
    # pens, junkyard, drying racks, animals
    m.put(fence(5), 60, 350); m.put(fence(5), 60, 386)
    for (x, y) in [(66, 360), (86, 366), (100, 358)]: m.put(GOAT, x, y)
    for (x, y) in [(720, 300), (748, 318), (736, 340), (770, 352)]: m.put(junk_pile(x + y), x, y)
    m.put(cart(), 690, 330)
    for (x, y) in [(330, 470), (586, 540)]: m.put(fish_rack(), x, y)
    for (x, y) in [(372, 330), (500, 262), (260, 330), (452, 450), (176, 360), (640, 520)]: m.put(CHICKEN, x, y)
    for (x, y) in [(350, 280), (610, 248), (300, 450), (470, 120)]: m.put(CAT, x, y)
    for (x, y) in [(440, 360), (420, 160), (560, 470)]: m.put(puddle(x), x, y)
    for (x, y) in [(10, 600), (60, 610), (820, 600), (860, 590), (520, 610)]: m.put(tree_sprite(x), x, y)
    # cast
    def cast(name, x, y, flip=False):
        im = build(name, CAST[name]) if name in CAST else char('rags', hood=False)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(im, x, y)
    cast('Old Mags', cx + 24, cy - 18); cast('Bram', cx + 10, cy + 2); cast('Hob', 752, 296)
    cast('Quiet Nell', 616, 200, True); cast('Sim', 680, 500); cast('Brack', 436, 56); cast('Wren', 236, 296)
    m.put(pip(), cx + 2, cy + 24)
    groups(m, [(cx - 6, cy + 6, 6), (262, 312, 3), (180, 330, 3), (560, 248, 3), (330, 436, 2), (620, 500, 3),
               (150, 116, 2), (660, 102, 2), (470, 520, 2), (230, 520, 2)], 77)
    for (x, y) in [(440, 120), (430, 200), (410, 380), (452, 430), (468, 560), (520, 240), (300, 100), (700, 280), (200, 300), (110, 236)]:
        p = person(x * y, child=R.random() < .2); m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(p, x, y)
    return m.render()


def save_warren3():
    img = build_warren3(); img.save(HERE + '/map_warren_full.png')
    img.crop((300, 220, 540, 370)).resize((960, 600), Image.NEAREST).save(HERE + '/map_warren_close.png')
    img.crop((560, 160, 800, 310)).resize((960, 600), Image.NEAREST).save(HERE + '/map_warren_close2.png')
