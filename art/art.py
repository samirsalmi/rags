"""Rags demo art: Endesga 32 palette, hand-placed pixels plus shaded procedural buildings."""
from PIL import Image
import random

HEX = dict(
    rust='be4a2f', terra='d77643', sand='ead4aa', tan='e4a672', clay='b86f50', brown='733e39', plum='3e2731',
    wine='a22633', red='e43b44', orange='f77622', gold='feae34', yellow='fee761', green='63c74d', leaf='3e8948',
    forest='265c42', deep='193c3e', navy='124e89', blue='0099db', cyan='2ce8f5', white='ffffff', silver='c0cbdc',
    grey='8b9bb4', slate='5a6988', dusk='3a4466', night='262b44', ink='181425', pink='ff0044', purple='68386c',
    rose='b55088', peach='f6757a', skin='e8b796', skin2='c28569')
C = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for k, v in HEX.items()}

# ---------- characters (16 x 24) ----------
BRAM = [
    "......kkkk......",
    ".....kcCCck.....",
    "....kcCLLCck....",
    "...kcCLLLLCck...",
    "...kcCCCCCCck...",
    "...kccddddcck...",
    "...kcdsSSsdck...",
    "...kcseSSesck...",
    "...kcsSSSSsck...",
    "..kkccdDDdcckk..",
    ".kcCkcdDDdckCck.",
    ".kcLCkcddckCCck.",
    ".kcLCCkGWGkCCck.",
    ".kcLCcGGWGGcCck.",
    ".kcCCcyYyYycCck.",
    ".kScCcGGGGGcCSk.",
    ".kscCcgGGGgcCsk.",
    "..kcCcgGGGgcCk..",
    "..kcCcgggggcCck.",
    "..kccCkgggkCcck.",
    "...kckffkffkck..",
    "....kfFfkfFfk...",
    "....kfFfkfFfk...",
    "....kkkk.kkkk...",
]
HOOD_DOWN = [
    "................",
    "................",
    ".....kkkkkk.....",
    "....kRRrRRRk....",
    "...kRRrRRRRrk...",
    "...krRSSSSRrk...",
    "...krsSSSSsrk...",
    "...ksSeSSeSsk...",
    "...ksSdDDdSsk...",
    "..kcCLdDDdLCck..",
]
HELMET = [
    "................",
    ".....kkkkkk.....",
    "....kjhhHHjk....",
    "...kjhHHHHjjk...",
    "..kkjjjjjjjjkk..",
]
BASE = {'k': 'plum', 'c': 'brown', 'C': 'clay', 'L': 'tan', 'd': 'plum', 'D': 'brown', 's': 'skin2', 'S': 'skin',
        'e': 'ink', 'g': 'slate', 'G': 'grey', 'W': 'silver', 'y': 'sand', 'Y': 'skin2', 'f': 'dusk', 'F': 'slate', 'h': 'white', 'H': 'silver', 'j': 'grey', 'r': 'ink', 'R': 'plum'}
OUTFITS = {
    'rags': {},
    'guard': {'c': 'night', 'C': 'slate', 'L': 'silver', 'g': 'wine', 'G': 'red', 'W': 'peach', 'y': 'gold', 'Y': 'orange',
              'd': 'plum', 'D': 'brown', 'k': 'ink'},
    'worker': {'c': 'navy', 'C': 'blue', 'L': 'cyan', 'g': 'brown', 'G': 'clay', 'W': 'tan', 'y': 'sand', 'Y': 'tan',
               'd': 'brown', 'D': 'clay', 'k': 'night'},
    'noble': {'c': 'purple', 'C': 'rose', 'L': 'peach', 'g': 'navy', 'G': 'blue', 'W': 'cyan', 'y': 'gold', 'Y': 'yellow',
              'd': 'plum', 'D': 'brown'},
}


def char(outfit='rags', skin=None, hood=True):
    pal = dict(BASE); pal.update(OUTFITS[outfit])
    if skin: pal.update(skin)
    im = Image.new('RGBA', (16, 24))
    rows = list(BRAM)
    if outfit == 'guard': rows[:5] = HELMET
    elif not hood: rows[:10] = HOOD_DOWN
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.': im.putpixel((x, y), C[pal[ch]])
    if outfit == 'guard':  # spear held at the right side
        for y in range(2, 22): im.putpixel((15, y), C['brown'] if y > 4 else C['silver'])
        im.putpixel((15, 1), C['white'])
    return im


# ---------- buildings ----------
def house(w_tiles, seed, big=False):
    R = random.Random(seed)
    W, H = w_tiles * 16, (5 if big else 4) * 16
    im = Image.new('RGBA', (W, H + 4))
    px = im.load()

    def p(x, y, c):
        if 0 <= x < W and 0 <= y < H + 4: px[x, y] = C[c] if isinstance(c, str) else c

    def r(x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w): p(xx, yy, c)

    roof_h = int(H * 0.5)
    # roof: rows of terracotta tiles
    r(0, 0, W, roof_h, 'plum')
    for row in range(0, roof_h - 2, 4):
        off = 2 if (row // 4) % 2 else 0
        for tx in range(-off, W, 4):
            for yy in range(row + 1, row + 4):
                for xx in range(tx + 1, tx + 4):
                    if 1 <= xx < W - 1:
                        shade = 'terra' if yy == row + 1 else 'rust'
                        if xx == tx + 1: shade = 'orange' if yy < row + 3 else 'terra'
                        if yy == row + 3 and xx == tx + 3: shade = 'brown'
                        p(xx, yy, shade)
    # ridge + light/shadow across the roof (top-left light)
    r(1, 0, W - 2, 1, 'brown'); r(1, 1, W - 2, 1, 'tan')
    for yy in range(2, roof_h - 2):
        p(W - 2, yy, 'brown'); p(1, yy, 'terra')
    # weathering on the roof
    for _ in range(W // 6):
        x, y = R.randrange(3, W - 3), R.randrange(3, roof_h - 4)
        p(x, y, 'clay'); p(x + 1, y, 'brown')
    # eave and cast shadow
    r(0, roof_h - 2, W, 2, 'plum'); r(1, roof_h - 2, W - 2, 1, 'brown')
    # wall: whitewashed plaster
    wy, wh = roof_h, H - roof_h
    r(0, wy, W, wh, 'plum')
    r(1, wy, W - 2, wh - 1, 'sand')
    r(1, wy, W - 2, 2, 'tan')            # shadow under the eave
    r(1, wy + 2, W - 2, 1, 'skin')
    r(1, wy, 1, wh - 1, 'white')         # lit left edge
    r(W - 3, wy, 2, wh - 1, 'tan')       # shaded right edge
    for _ in range(W // 3):             # plaster texture
        x, y = R.randrange(3, W - 4), R.randrange(wy + 4, H - 5)
        p(x, y, R.choice(['skin', 'tan', 'white']))
    for _ in range(2):                  # a crack showing brick
        x, y = R.randrange(4, W - 10), R.randrange(wy + 5, H - 8)
        r(x, y, 4, 2, 'clay'); p(x, y, 'brown'); p(x + 3, y + 1, 'brown'); p(x + 1, y + 2, 'tan')
    # stone plinth
    r(1, H - 4, W - 2, 3, 'grey'); r(1, H - 4, W - 2, 1, 'silver'); r(1, H - 2, W - 2, 1, 'slate')
    for x in range(3, W - 2, 5): p(x, H - 3, 'slate')

    def window(x, y, lit):
        r(x - 2, y - 1, 12, 10, 'plum')
        r(x - 1, y, 2, 8, 'navy'); r(x + 7, y, 2, 8, 'navy')           # shutters
        p(x - 1, y + 2, 'blue'); p(x - 1, y + 5, 'blue'); p(x + 8, y + 2, 'blue'); p(x + 8, y + 5, 'blue')
        r(x + 1, y, 6, 8, 'night')
        if lit:
            r(x + 1, y + 2, 6, 6, 'brown'); r(x + 2, y + 3, 4, 5, 'gold'); r(x + 2, y + 3, 2, 2, 'yellow')
        r(x + 3, y, 2, 8, 'brown'); r(x + 1, y + 3, 6, 1, 'brown')        # mullions
        r(x - 2, y + 8, 12, 2, 'grey'); r(x - 2, y + 8, 12, 1, 'silver')  # sill
        for i in range(5):                                                 # flower box
            p(x - 1 + i * 2, y + 7, 'leaf'); p(x + i * 2, y + 6, 'green')
            p(x - 1 + i * 2, y + 6, R.choice(['red', 'pink', 'yellow', 'peach']))

    def door(x):
        dy = H - 4 - 18
        r(x - 1, dy, 12, 19, 'plum')
        r(x, dy + 2, 10, 17, 'brown')
        for i in range(3):                                                 # arch
            r(x + 2 - i, dy + i, 6 + 2 * i, 1, 'plum' if i == 0 else 'brown')
        for xx in range(x + 1, x + 9, 3): r(xx, dy + 3, 2, 15, 'clay')
        for xx in range(x + 1, x + 9, 3): r(xx, dy + 3, 1, 15, 'tan')
        for yy in (dy + 6, dy + 13): r(x + 1, yy, 8, 1, 'plum')
        for xx in (x + 2, x + 7): p(xx, dy + 6, 'silver'); p(xx, dy + 13, 'silver')
        p(x + 7, dy + 10, 'gold')
        r(x - 2, H - 4, 14, 2, 'silver'); r(x - 2, H - 3, 14, 1, 'grey')   # step

    if big:
        door(W // 2 - 5)
        window(8, wy + 8, True); window(W - 18, wy + 8, False)
        # striped awning over the door
        ax, aw, ay = W // 2 - 10, 20, wy + 4
        for i in range(aw):
            col = 'red' if (i // 3) % 2 == 0 else 'sand'
            r(ax + i, ay, 1, 5, col)
            p(ax + i, ay + 5 + (i % 3 == 1), 'wine' if col == 'red' else 'tan')
        r(ax, ay - 1, aw, 1, 'plum')
        # hanging lantern
        lx = ax + aw + 3
        p(lx, ay, 'plum'); r(lx - 1, ay + 1, 3, 4, 'plum'); p(lx, ay + 2, 'yellow'); p(lx, ay + 3, 'gold')
        # potted plant
        px0 = W - 12
        r(px0, H - 9, 6, 5, 'rust'); r(px0, H - 9, 6, 1, 'terra'); r(px0 + 5, H - 8, 1, 4, 'brown')
        for (a, b, cc) in [(1, -12, 'green'), (2, -13, 'green'), (3, -12, 'leaf'), (0, -11, 'leaf'), (4, -11, 'green'),
                           (2, -11, 'leaf'), (5, -12, 'leaf'), (3, -14, 'green'), (1, -10, 'forest'), (4, -10, 'forest')]:
            p(px0 + a, H + b, cc)
    else:
        door(W - 15)
        window(5, wy + 7, R.random() < .5)
    # ground shadow cast to the right-bottom
    for x in range(2, W):
        for y in range(H, H + 3):
            p(x, y, (24, 20, 37, 90 - (y - H) * 25))
    return im


# ---------- ground & props ----------
def cobble(seed):
    R = random.Random(seed)
    im = Image.new('RGBA', (16, 16), C['slate'])
    px = im.load()
    stones = [(0, 0, 8, 5), (8, 0, 8, 5), (-4, 5, 8, 6), (4, 5, 8, 6), (12, 5, 8, 6), (0, 11, 8, 5), (8, 11, 8, 5)]
    for (x, y, w, h) in stones:
        base = 'grey' if R.random() < .8 else 'silver'
        for yy in range(y, y + h - 1):
            for xx in range(x, x + w - 1):
                if 0 <= xx < 16: px[xx, yy] = C[base]
        for xx in range(x + 1, x + w - 2):
            if 0 <= xx < 16: px[xx, y] = C['silver' if base == 'grey' else 'white']
        for xx in range(x, x + w - 1):
            if 0 <= xx < 16: px[xx, y + h - 2] = C['slate' if base == 'grey' else 'grey']
        if R.random() < .35:
            xx, yy = x + R.randrange(1, w - 2), y + R.randrange(1, h - 2)
            if 0 <= xx < 16: px[xx, yy] = C['slate']
    if R.random() < .3:
        x, y = R.randrange(16), R.randrange(16)
        if px[x, y][:3] == C['slate'][:3]: px[x, y] = C['leaf']
    return im


def sprite(rows, pal):
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.': im.putpixel((x, y), C[pal[ch]])
    return im


CRATE = sprite([
    "kkkkkkkkkkkkkk",
    "kTTTTTTTTTTTTk",
    "kTccccccccccbk",
    "kTcTcccccccTbk",
    "kTccTcccccTcbk",
    "kTcccTcccTccbk",
    "kTccccTcTcccbk",
    "kTcccccTccccbk",
    "kTccccTcTcccbk",
    "kTcccTcccTccbk",
    "kTccTcccccTcbk",
    "kTcTcccccccTbk",
    "kbbbbbbbbbbbbk",
    "kkkkkkkkkkkkkk"], {'k': 'plum', 'T': 'tan', 'c': 'clay', 'b': 'brown'})
BARREL = sprite([
    "...kkkkkkk...",
    "..kbTTTTTbk..",
    ".kbcccccccbk.",
    ".kgGGGGGGGgk.",
    "kbTcccccccbbk",
    "kbTcccccccbbk",
    "kgGGGGGGGGggk",
    "kbTcccccccbbk",
    "kbTcccccccbbk",
    ".kgGGGGGGGgk.",
    ".kbcccccccbk.",
    "..kbbbbbbbk..",
    "...kkkkkkk..."], {'k': 'plum', 'T': 'tan', 'c': 'clay', 'b': 'brown', 'g': 'slate', 'G': 'grey'})
HAY = sprite([
    ".....kkkkkk.....",
    "...kkYyYYyYkk...",
    "..kYyYYyYYyYyk..",
    ".kyYYyYYYyYYyYk.",
    ".kYyYYyYyYYyYyk.",
    "kyYYyYYYyYyYYyYk",
    "kYyYyYyYYyYyYYyk",
    "kyYYyYYyYYyYyYtk",
    "ktyYYtyYtyYYtytk",
    "kttyttyttyttyttk",
    ".kkkkkkkkkkkkkk."], {'k': 'brown', 'Y': 'yellow', 'y': 'gold', 't': 'orange'})


def shadow(w):
    im = Image.new('RGBA', (w, 3))
    for x in range(w):
        a = 70 if 1 < x < w - 2 else 40
        for y in range(3): im.putpixel((x, y), (24, 20, 37, a if y == 1 else a // 2))
    return im
