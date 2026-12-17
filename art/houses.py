"""Irregular houses built from parts: tiled blocks, flat-roof terraces, chimneys, stairs, vines and clutter."""
from PIL import Image
import random
from art import C


class Canvas:
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h)); self.px = self.im.load(); self.w, self.h = w, h

    def p(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            if isinstance(c, str): c = C[c]
            if len(c) == 4 and c[3] < 255:
                b = self.px[x, y]; a = c[3] / 255
                c = tuple(int(b[i] * (1 - a) + c[i] * a) for i in range(3)) + (max(b[3], c[3]),)
            self.px[x, y] = c

    def r(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w): self.p(xx, yy, c)


def tile_roof(cv, x, y, w, h, R):
    cv.r(x - 1, y, w + 2, h, 'plum')
    for row in range(0, h - 2, 4):
        off = 2 if (row // 4) % 2 else 0
        for tx in range(x - off, x + w, 4):
            for yy in range(y + row + 1, y + row + 4):
                for xx in range(tx + 1, tx + 4):
                    if x <= xx < x + w:
                        s = 'terra' if yy == y + row + 1 else 'rust'
                        if xx == tx + 1: s = 'orange' if yy < y + row + 3 else 'terra'
                        if yy == y + row + 3 and xx == tx + 3: s = 'brown'
                        cv.p(xx, yy, s)
    cv.r(x, y, w, 1, 'brown'); cv.r(x, y + 1, w, 1, 'tan')
    for yy in range(y + 2, y + h - 2): cv.p(x + w - 1, yy, 'brown'); cv.p(x, yy, 'terra')
    for _ in range(w // 6):
        a, b = R.randrange(x + 2, x + w - 3), R.randrange(y + 3, y + h - 4)
        cv.p(a, b, 'clay'); cv.p(a + 1, b, 'brown')
    cv.r(x - 1, y + h - 2, w + 2, 2, 'plum'); cv.r(x, y + h - 2, w, 1, 'brown')


def flat_roof(cv, x, y, w, h, R, clutter=True):
    cv.r(x - 1, y, w + 2, h, 'plum')
    cv.r(x, y + 1, w, h - 2, 'tan')
    for _ in range(w // 2): cv.p(R.randrange(x + 2, x + w - 2), R.randrange(y + 4, y + h - 2), R.choice(['skin2', 'sand']))
    cv.r(x, y, w, 3, 'sand'); cv.r(x, y, w, 1, 'white'); cv.r(x, y + 3, w, 1, 'skin2')      # parapet back
    cv.r(x, y, 2, h - 1, 'sand'); cv.r(x + w - 2, y, 2, h - 1, 'skin2')                      # parapet sides
    cv.r(x, y + h - 2, w, 2, 'sand'); cv.r(x, y + h - 2, w, 1, 'white')                       # front lip
    if clutter:
        # potted plants along the parapet
        for i in range(x + 4, x + w - 4, 7):
            cv.r(i, y + 3, 3, 3, 'rust'); cv.r(i, y + 3, 3, 1, 'terra')
            for (a, b, c) in [(0, -1, 'green'), (1, -2, 'green'), (2, -1, 'leaf'), (1, 0, 'leaf'), (-1, 0, 'forest'), (3, 0, 'green')]:
                cv.p(i + a, y + 3 + b, c)
        # laundry line with two hanging cloths
        ly = y + 7
        for xx in range(x + 3, x + w - 3): cv.p(xx, ly + (1 if x + 6 < xx < x + w - 6 else 0), 'brown')
        for (cx, c1, c2) in [(x + 6, 'blue', 'navy'), (x + w - 12, 'peach', 'rose')]:
            cv.r(cx, ly + 2, 5, 5, c1); cv.r(cx, ly + 6, 5, 1, c2); cv.r(cx + 4, ly + 2, 1, 5, c2)


def wall(cv, x, y, w, h, R):
    cv.r(x, y, w, h, 'plum')
    cv.r(x + 1, y, w - 2, h - 1, 'sand')
    cv.r(x + 1, y, w - 2, 2, 'tan'); cv.r(x + 1, y + 2, w - 2, 1, 'skin')
    cv.r(x + 1, y, 1, h - 1, 'white'); cv.r(x + w - 3, y, 2, h - 1, 'tan')
    for _ in range(w // 3): cv.p(R.randrange(x + 3, x + w - 4), R.randrange(y + 4, y + h - 5), R.choice(['skin', 'tan', 'white']))
    a, b = R.randrange(x + 3, x + w - 9), R.randrange(y + 5, y + h - 9)
    cv.r(a, b, 4, 2, 'clay'); cv.p(a, b, 'brown'); cv.p(a + 3, b + 1, 'brown')
    cv.r(x + 1, y + h - 4, w - 2, 3, 'grey'); cv.r(x + 1, y + h - 4, w - 2, 1, 'silver'); cv.r(x + 1, y + h - 2, w - 2, 1, 'slate')
    for xx in range(x + 3, x + w - 2, 5): cv.p(xx, y + h - 3, 'slate')


def window(cv, x, y, R, lit=False, flowers=True):
    cv.r(x - 2, y - 1, 12, 10, 'plum')
    cv.r(x - 1, y, 2, 8, 'navy'); cv.r(x + 7, y, 2, 8, 'navy')
    for yy in (2, 5): cv.p(x - 1, y + yy, 'blue'); cv.p(x + 8, y + yy, 'blue')
    cv.r(x + 1, y, 6, 8, 'night')
    if lit: cv.r(x + 1, y + 2, 6, 6, 'brown'); cv.r(x + 2, y + 3, 4, 5, 'gold'); cv.r(x + 2, y + 3, 2, 2, 'yellow')
    cv.r(x + 3, y, 2, 8, 'brown'); cv.r(x + 1, y + 3, 6, 1, 'brown')
    cv.r(x - 2, y + 8, 12, 2, 'grey'); cv.r(x - 2, y + 8, 12, 1, 'silver')
    if flowers:
        for i in range(5):
            cv.p(x - 1 + i * 2, y + 7, 'leaf'); cv.p(x + i * 2, y + 6, 'green')
            cv.p(x - 1 + i * 2, y + 6, R.choice(['red', 'pink', 'yellow', 'peach']))


def arch_window(cv, x, y):
    cv.r(x, y + 2, 7, 8, 'plum'); cv.r(x + 1, y + 1, 5, 1, 'plum'); cv.r(x + 2, y, 3, 1, 'plum')
    cv.r(x + 1, y + 3, 5, 7, 'night'); cv.r(x + 2, y + 2, 3, 1, 'night'); cv.p(x + 2, y + 4, 'dusk')
    cv.r(x, y + 10, 7, 1, 'silver')


def door(cv, x, ybot, arch=True, color=('brown', 'clay', 'tan')):
    dy = ybot - 18
    d, m, l = color
    cv.r(x - 1, dy, 12, 19, 'plum'); cv.r(x, dy + 2, 10, 17, d)
    if arch:
        for i in range(3): cv.r(x + 2 - i, dy + i, 6 + 2 * i, 1, 'plum' if i == 0 else d)
    for xx in range(x + 1, x + 9, 3): cv.r(xx, dy + 3, 2, 15, m); cv.r(xx, dy + 3, 1, 15, l)
    for yy in (dy + 6, dy + 13): cv.r(x + 1, yy, 8, 1, 'plum')
    for xx in (x + 2, x + 7): cv.p(xx, dy + 6, 'silver'); cv.p(xx, dy + 13, 'silver')
    cv.p(x + 7, dy + 10, 'gold')
    cv.r(x - 2, ybot, 14, 2, 'silver'); cv.r(x - 2, ybot + 1, 14, 1, 'grey')


def vine(cv, x, ytop, ybot, R):
    xx = x
    for yy in range(ybot, ytop, -1):
        xx += R.choice([-1, 0, 0, 1]); cv.p(xx, yy, 'forest')
        if R.random() < .55: cv.p(xx + R.choice([-1, 1]), yy, R.choice(['leaf', 'green']))
        if R.random() < .12: cv.p(xx + R.choice([-1, 1]), yy, R.choice(['pink', 'peach']))


def chimney(cv, x, y):
    cv.r(x, y, 6, 9, 'plum'); cv.r(x + 1, y + 1, 4, 8, 'sand'); cv.r(x + 1, y + 1, 1, 8, 'white'); cv.r(x + 4, y + 1, 1, 8, 'tan')
    cv.r(x - 1, y, 8, 2, 'plum'); cv.r(x, y, 6, 1, 'grey')
    for i, (a, b) in enumerate([(2, -2), (3, -4), (2, -6), (4, -7)]): cv.p(x + a, y + b, (192, 203, 220, 170 - i * 35))


def stairs(cv, x, ybot, steps=5):
    for i in range(steps):
        cv.r(x + i * 2, ybot - i * 4 - 4, 10 - i * 2 + 4, 4, 'plum')
        cv.r(x + i * 2 + 1, ybot - i * 4 - 4, 10 - i * 2 + 2, 2, 'sand'); cv.r(x + i * 2 + 1, ybot - i * 4 - 2, 10 - i * 2 + 2, 1, 'tan')


def sign(cv, x, y, icon):
    cv.r(x, y, 10, 1, 'plum'); cv.p(x + 1, y + 1, 'plum'); cv.p(x + 8, y + 1, 'plum')
    cv.r(x, y + 2, 10, 7, 'plum'); cv.r(x + 1, y + 3, 8, 5, 'clay'); cv.r(x + 1, y + 3, 8, 1, 'tan')
    for (a, b, c) in icon: cv.p(x + a, y + b, c)


def house_small(seed=4):
    """Two-storey tiled block with a lower flat-roof terrace wing and outside stairs."""
    R = random.Random(seed)
    cv = Canvas(80, 84)
    # main block, tall
    tile_roof(cv, 2, 6, 44, 30, R); wall(cv, 2, 36, 44, 42, R)
    chimney(cv, 34, 0)
    window(cv, 8, 41, R, lit=True); arch_window(cv, 32, 40)
    door(cv, 8, 74)
    sign(cv, 30, 54, [(3, 5, 'silver'), (4, 4, 'silver'), (5, 3, 'silver'), (6, 4, 'grey'), (4, 6, 'brown')])  # a key: the locksmith
    vine(cv, 3, 40, 76, R)
    # terrace wing, lower and to the right
    flat_roof(cv, 47, 42, 30, 18, R); wall(cv, 47, 60, 30, 18, R)
    arch_window(cv, 62, 63)
    stairs(cv, 48, 76, 4)
    # pots at the door
    for (xx, c) in [(21, 'green'), (25, 'leaf')]:
        cv.r(xx, 70, 3, 4, 'rust'); cv.r(xx, 70, 3, 1, 'terra'); cv.p(xx + 1, 69, c); cv.p(xx, 68, c); cv.p(xx + 2, 68, 'forest')
    return cv.im


def house_big(seed=9):
    """Wide merchant house: tall centre with a balcony, a lower tiled wing on the left, awning over the shop door."""
    R = random.Random(seed)
    cv = Canvas(112, 98)
    # left wing, lower
    tile_roof(cv, 2, 32, 34, 24, R); wall(cv, 2, 56, 34, 36, R)
    window(cv, 10, 62, R, lit=False)
    # central tall block
    tile_roof(cv, 36, 4, 72, 34, R); wall(cv, 36, 38, 72, 54, R)
    chimney(cv, 92, 0)
    # balcony on the upper floor
    window(cv, 50, 42, R, lit=True, flowers=False); window(cv, 88, 42, R, lit=True, flowers=False)
    cv.r(44, 52, 56, 2, 'plum'); cv.r(45, 52, 54, 1, 'brown')
    for xx in range(45, 99, 3): cv.r(xx, 48, 1, 4, 'brown')
    cv.r(44, 47, 56, 1, 'brown')
    cv.r(66, 40, 12, 12, 'plum'); cv.r(67, 41, 10, 11, 'night'); cv.r(70, 41, 4, 11, 'dusk')   # balcony door
    for i in range(0, 54, 6):                                                               # rug hanging over the rail
        pass
    cv.r(58, 48, 7, 10, 'wine'); cv.r(59, 49, 5, 8, 'red'); cv.r(60, 50, 3, 1, 'gold'); cv.r(60, 54, 3, 1, 'gold')
    # shop door with striped awning
    door(cv, 66, 88, arch=True, color=('plum', 'brown', 'clay'))
    ax, ay = 58, 60
    for i in range(28):
        col = 'red' if (i // 4) % 2 == 0 else 'sand'
        cv.r(ax + i, ay, 1, 6, col); cv.p(ax + i, ay + 6 + (i % 4 == 2), 'wine' if col == 'red' else 'tan')
    cv.r(ax, ay - 1, 28, 1, 'plum')
    sign(cv, 90, 62, [(3, 3, 'gold'), (4, 3, 'gold'), (5, 4, 'yellow'), (3, 5, 'gold'), (6, 5, 'gold'), (4, 6, 'gold')])  # coins: the merchant
    # wall lamp
    cv.p(45, 64, 'plum'); cv.r(44, 65, 3, 4, 'plum'); cv.p(45, 66, 'yellow'); cv.p(45, 67, 'gold')
    # goods out front: sacks and a crate of oranges
    for (xx, c1, c2) in [(40, 'tan', 'clay'), (48, 'sand', 'tan')]:
        cv.r(xx, 82, 7, 8, 'brown'); cv.r(xx + 1, 83, 5, 6, c1); cv.r(xx + 5, 83, 1, 6, c2); cv.r(xx + 2, 81, 3, 2, 'brown')
    cv.r(92, 82, 12, 8, 'plum'); cv.r(93, 85, 10, 4, 'clay'); cv.r(93, 85, 10, 1, 'tan')
    for xx in range(93, 103, 2): cv.p(xx, 83, 'orange'); cv.p(xx + 1, 84, 'gold'); cv.p(xx, 84, 'orange')
    vine(cv, 106, 40, 90, R); vine(cv, 3, 58, 90, R)
    return cv.im
