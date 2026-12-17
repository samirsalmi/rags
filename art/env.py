"""Act 1 environment art: the Warren camp outside the walls, Bram's forge, the Ledger House, market stalls."""
import random, sys
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
from art import C, cobble, HAY, BARREL, CRATE, shadow
from houses import Canvas, tile_roof, wall, window, arch_window, door, vine, chimney, sign, flat_roof
from cast import build, CAST, pip


def circle(cv, cx, cy, r, c):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + r * .6: cv.p(cx + dx, cy + dy, c)


# ---------------- Warren props ----------------
def patched_tent(seed, base=('clay', 'tan', 'brown')):
    R = random.Random(seed); cv = Canvas(48, 36)
    d, m, l = base
    for i in range(30):                                   # a-frame tent seen from the front
        hw = int(i * .8) + 2
        cv.r(24 - hw - 1, 3 + i, hw * 2 + 2, 1, 'plum')
        cv.r(24 - hw, 3 + i, hw, 1, m); cv.r(24, 3 + i, hw, 1, d)
        if i % 5 == 0: cv.r(24 - hw + 2, 3 + i, hw - 3, 1, l)
    for _ in range(4):                                     # patches
        x, y = R.randrange(10, 34), R.randrange(14, 28)
        c1 = R.choice(['navy', 'wine', 'leaf', 'slate', 'purple'])
        cv.r(x, y, 6, 4, c1); cv.r(x, y, 6, 1, 'plum'); cv.p(x + 1, y + 2, 'sand'); cv.p(x + 4, y + 2, 'sand')
    for i in range(14):                                    # dark opening
        hw = int(i * .45); cv.r(24 - hw, 19 + i, hw * 2 + 1, 1, 'ink' if i > 2 else 'night')
    cv.r(23, 0, 2, 5, 'brown'); cv.p(24, 0, 'tan')         # pole
    cv.r(2, 33, 44, 2, 'plum')
    for x in (4, 44): cv.r(x, 30, 1, 4, 'brown')           # pegs
    return cv.im


def campfire(frame):
    cv = Canvas(24, 22)
    for (x, y) in [(3, 17), (7, 19), (12, 20), (17, 19), (20, 17), (5, 15), (18, 15)]:  # ring of stones
        cv.r(x - 1, y - 1, 4, 3, 'plum'); cv.r(x, y - 1, 2, 2, 'grey'); cv.p(x, y - 1, 'silver')
    cv.r(6, 16, 12, 2, 'brown'); cv.r(8, 15, 8, 2, 'clay'); cv.p(7, 17, 'plum'); cv.p(16, 16, 'plum')  # logs
    flames = [[(12, 4), (11, 6), (13, 7), (10, 9), (14, 10), (9, 12), (15, 12)],
              [(11, 3), (13, 5), (10, 7), (14, 8), (9, 11), (15, 11), (12, 9)]][frame]
    for (x, y) in flames:
        for yy in range(y, 15): cv.r(x - (yy - y) // 4, yy, 1 + (yy - y) // 2, 1, 'orange' if yy - y > 3 else 'gold')
    cv.r(10, 11, 5, 4, 'yellow'); cv.r(11, 9, 3, 3, 'gold')
    for (x, y) in [(6, 2), (17, 5), (9, 0)][frame:frame + 2]: cv.p(x, y, 'orange')    # sparks
    return cv.im


def cook_pot():
    cv = Canvas(22, 26)
    cv.r(2, 0, 2, 20, 'plum'); cv.r(18, 0, 2, 20, 'plum'); cv.r(1, 1, 20, 2, 'brown')   # tripod frame
    cv.r(10, 3, 1, 6, 'grey')
    cv.r(5, 9, 12, 9, 'ink'); cv.r(6, 10, 10, 7, 'night'); cv.r(6, 10, 10, 2, 'dusk'); cv.r(7, 10, 3, 1, 'slate')
    cv.r(6, 9, 10, 1, 'leaf'); cv.p(8, 9, 'green'); cv.p(12, 9, 'tan')                 # stew
    for i, (x, y) in enumerate([(9, 6), (11, 4), (10, 2), (12, 0)]): cv.p(x, y, (192, 203, 220, 180 - i * 40))
    return cv.im


def junk_pile(seed):
    R = random.Random(seed); cv = Canvas(36, 24)
    for _ in range(14):
        x, y = R.randrange(2, 30), R.randrange(6, 20)
        kind = R.random()
        if kind < .35: cv.r(x, y, 8, 2, 'brown'); cv.r(x, y, 8, 1, 'clay')                      # plank
        elif kind < .55: cv.r(x, y, 5, 4, 'slate'); cv.r(x, y, 5, 1, 'grey'); cv.p(x + 2, y + 1, 'dusk')  # pot
        elif kind < .75: cv.r(x, y, 6, 3, R.choice(['wine', 'navy', 'purple', 'leaf'])); cv.r(x, y + 2, 6, 1, 'plum')  # rag
        else: circle(cv, x + 3, y + 3, 3, 'brown'); circle(cv, x + 3, y + 3, 1, 'plum')          # wheel
    cv.r(4, 21, 28, 2, (24, 20, 37, 80))
    return cv.im


def wagon():
    """Old Mags's covered wagon, her shop and home."""
    cv = Canvas(64, 48)
    for x in range(6, 58):                                     # canvas cover, arched
        top = 4 + int(((x - 32) / 26) ** 2 * 10)
        cv.r(x, top, 1, 26 - top, 'sand'); cv.p(x, top, 'plum')
        if x % 7 == 0: cv.r(x, top + 1, 1, 25 - top, 'tan')
    cv.r(6, 4, 1, 24, 'plum'); cv.r(57, 4, 1, 24, 'plum')
    cv.r(22, 14, 20, 12, 'plum'); cv.r(23, 15, 18, 11, 'night')     # opening
    cv.r(25, 15, 1, 11, 'rose'); cv.r(38, 15, 1, 11, 'rose')         # curtain
    cv.p(30, 20, 'gold'); cv.p(34, 22, 'gold'); cv.r(31, 23, 3, 2, 'yellow')  # lamp inside
    cv.r(3, 26, 58, 10, 'plum'); cv.r(4, 27, 56, 8, 'brown'); cv.r(4, 27, 56, 2, 'clay')      # wagon bed
    for x in range(10, 56, 8): cv.r(x, 29, 1, 5, 'plum')
    for wx in (14, 48):                                          # wheels
        circle(cv, wx, 38, 9, 'plum'); circle(cv, wx, 38, 7, 'brown'); circle(cv, wx, 38, 5, 'plum'); circle(cv, wx, 38, 2, 'clay')
        for (dx, dy) in [(0, -6), (0, 6), (-6, 0), (6, 0)]: cv.p(wx + dx, 38 + dy, 'clay')
    cv.r(58, 30, 6, 2, 'brown')                                  # shaft
    for i, c in enumerate(['red', 'gold', 'cyan', 'green', 'pink']):    # hanging trinkets
        cv.r(10 + i * 9, 26, 1, 3, 'plum'); cv.r(9 + i * 9, 29, 3, 3, c)
    return cv.im


def bedroll(c1, c2):
    cv = Canvas(28, 12)
    cv.r(1, 2, 26, 9, 'plum'); cv.r(2, 3, 24, 7, c1); cv.r(2, 3, 24, 1, c2); cv.r(2, 3, 6, 7, 'sand'); cv.r(2, 3, 6, 1, 'white')
    for x in range(10, 26, 4): cv.r(x, 4, 1, 6, c2)
    return cv.im


def town_wall(width_tiles, gate=True):
    cv = Canvas(width_tiles * 16, 56)
    R = random.Random(5)
    w = width_tiles * 16
    cv.r(0, 8, w, 48, 'slate')
    for row in range(12):
        o = (row % 2) * 6
        for c in range(-1, w // 12 + 1):
            x = c * 12 + o
            x0, x1 = max(0, x), min(w, x + 11)
            if x1 > x0:
                cv.r(x0, 8 + row * 4, x1 - x0, 3, R.choice(['tan', 'skin2', 'tan', 'sand']))
                cv.r(x0, 8 + row * 4, x1 - x0, 1, 'sand')
    for x in range(0, w, 10):                                       # crenellations
        cv.r(x, 0, 6, 9, 'plum'); cv.r(x + 1, 1, 4, 8, 'tan'); cv.r(x + 1, 1, 4, 1, 'sand')
    cv.r(0, 8, w, 2, 'clay')
    for _ in range(w // 10):
        x, y = R.randrange(2, w - 4), R.randrange(14, 50); cv.p(x, y, 'clay'); cv.p(x + 1, y, 'brown')
    if gate:
        gx = w // 2 - 16
        cv.r(gx - 2, 14, 36, 42, 'plum')
        for i in range(16): cv.r(gx + 16 - i, 14 + int((i / 16) ** 2 * 12) - 12 + 12, 2 * i, 1, 'plum')
        cv.r(gx, 22, 32, 34, 'ink')
        for x in range(gx + 2, gx + 32, 5): cv.r(x, 22, 2, 34, 'slate'); cv.r(x, 22, 1, 34, 'grey')          # portcullis
        for y in range(26, 56, 6): cv.r(gx, y, 32, 1, 'slate')
        for i in range(17): cv.r(gx - 2 + i, 16 - int(((i - 16) / 16) ** 2 * 6) + 4, 36 - 2 * i, 1, 'tan') if False else None
        cv.r(gx - 4, 14, 40, 4, 'clay'); cv.r(gx - 4, 14, 40, 1, 'tan')          # lintel
        cv.r(gx + 12, 6, 8, 10, 'plum'); cv.r(gx + 13, 7, 6, 8, 'wine'); cv.r(gx + 14, 9, 4, 4, 'gold'); cv.p(gx + 15, 10, 'wine'); cv.p(gx + 16, 11, 'wine')  # Ledger seal over the gate
    for x in range(8, w - 8, 37): vine(cv, x, 20, 54, R)
    return cv.im


# ---------------- home town buildings ----------------
def forge(sealed=True, seed=21):
    """Bram's forge: a stone workshop with an open front, anvil, chimney. Sealed by the Ledger."""
    R = random.Random(seed); cv = Canvas(96, 90)
    tile_roof(cv, 2, 8, 92, 30, R)
    chimney(cv, 72, 0); chimney(cv, 20, 2)
    # stone walls instead of plaster
    cv.r(2, 38, 92, 46, 'plum')
    for row in range(11):
        o = (row % 2) * 5
        for c in range(-1, 10):
            x = 3 + c * 10 + o; x0, x1 = max(3, x), min(93, x + 9)
            if x1 > x0: cv.r(x0, 38 + row * 4, x1 - x0, 3, R.choice(['grey', 'silver', 'grey'])); cv.r(x0, 38 + row * 4, x1 - x0, 1, 'silver')
    cv.r(3, 38, 90, 2, 'slate')
    # wide workshop opening, boarded up
    cv.r(30, 48, 40, 36, 'plum'); cv.r(31, 50, 38, 34, 'ink')
    if sealed:
        for (y, tilt) in [(54, 3), (64, -2), (74, 2)]:
            for x in range(28, 72):
                yy = y + int((x - 50) * tilt / 22)
                cv.r(x, yy, 1, 4, 'clay'); cv.p(x, yy, 'tan'); cv.p(x, yy + 3, 'brown')
            cv.p(30, y + 1 - tilt, 'silver'); cv.p(69, y + 1 + tilt, 'silver')
        cv.r(44, 57, 12, 14, 'plum'); cv.r(45, 58, 10, 12, 'sand'); cv.r(46, 59, 8, 1, 'ink'); cv.r(46, 61, 6, 1, 'ink'); cv.r(46, 63, 7, 1, 'ink')  # Ledger notice
        cv.r(48, 66, 4, 3, 'wine'); cv.p(49, 67, 'red')
    # anvil and quench barrel outside, cold
    cv.r(8, 74, 14, 4, 'ink'); cv.r(9, 72, 14, 3, 'slate'); cv.r(9, 72, 14, 1, 'grey'); cv.r(12, 76, 6, 8, 'night'); cv.r(10, 82, 10, 2, 'ink')
    cv.r(76, 70, 12, 14, 'plum'); cv.r(77, 71, 10, 12, 'brown'); cv.r(77, 71, 10, 2, 'night'); cv.r(77, 74, 10, 1, 'slate'); cv.r(77, 79, 10, 1, 'slate')
    # hanging sign: hammer
    sign(cv, 80, 42, [(2, 3, 'grey'), (3, 3, 'silver'), (4, 3, 'grey'), (3, 4, 'brown'), (3, 5, 'brown'), (3, 6, 'brown')])
    return cv.im


def ledger_house(seed=33):
    """Three-storey dark stone house of the Ledger: barred windows, iron door, red banners with the gold seal."""
    R = random.Random(seed); cv = Canvas(128, 132)
    # slate roof (darker tiles)
    cv.r(1, 10, 126, 40, 'plum')
    for row in range(0, 38, 4):
        off = 2 if (row // 4) % 2 else 0
        for tx in range(2 - off, 126, 4):
            for yy in range(11 + row, 14 + row):
                for xx in range(tx + 1, tx + 4):
                    if 2 <= xx < 126: cv.p(xx, yy, 'slate' if yy > 11 + row else 'grey')
            cv.p(tx + 3, 13 + row, 'dusk')
    cv.r(2, 10, 124, 2, 'dusk')
    for tx in (14, 110):                                             # corner turrets
        cv.r(tx - 10, 0, 20, 50, 'plum')
        for i in range(10): cv.r(tx - i, 0 + i, 2 * i, 1, 'night'); cv.r(tx - i + 1, 1 + i, max(0, 2 * i - 2), 1, 'dusk')
        cv.r(tx - 9, 10, 18, 40, 'slate'); cv.r(tx - 9, 10, 2, 40, 'grey')
        cv.r(tx - 1, 0, 2, 3, 'gold')
    # walls: dark grey stone
    cv.r(1, 50, 126, 78, 'ink')
    for row in range(19):
        o = (row % 2) * 6
        for c in range(-1, 12):
            x = 2 + c * 12 + o; x0, x1 = max(2, x), min(126, x + 11)
            if x1 > x0: cv.r(x0, 50 + row * 4, x1 - x0, 3, R.choice(['dusk', 'slate', 'dusk'])); cv.r(x0, 50 + row * 4, x1 - x0, 1, 'slate')
    cv.r(2, 50, 124, 3, 'night')
    # barred windows, two rows
    for wy in (58, 84):
        for wx in (14, 38, 82, 106):
            cv.r(wx - 1, wy - 1, 10, 14, 'ink'); cv.r(wx, wy, 8, 12, 'night')
            if (wx + wy) % 3 == 0: cv.r(wx + 1, wy + 4, 6, 7, 'gold'); cv.r(wx + 1, wy + 4, 3, 2, 'yellow')
            for bx in range(wx + 1, wx + 8, 2): cv.r(bx, wy, 1, 12, 'grey')
            cv.r(wx - 1, wy + 12, 10, 2, 'slate')
    # red banners with the gold ledger seal
    for bx in (54, 66):
        cv.r(bx, 54, 8, 30, 'ink'); cv.r(bx + 1, 54, 6, 28, 'wine'); cv.r(bx + 1, 54, 6, 2, 'gold')
        cv.r(bx + 2, 60, 4, 6, 'gold'); cv.r(bx + 3, 61, 2, 4, 'wine'); cv.r(bx + 3, 62, 2, 1, 'gold')
        cv.p(bx + 1, 82, 'wine'); cv.p(bx + 6, 82, 'wine'); cv.p(bx + 3, 84, 'wine'); cv.p(bx + 4, 84, 'wine')
    # iron-bound door with steps
    cv.r(52, 96, 24, 30, 'ink')
    for i in range(6): cv.r(56 - i // 2, 92 + i, 16 + i, 1, 'ink')
    cv.r(54, 98, 20, 28, 'brown'); cv.r(63, 98, 2, 28, 'ink')
    for y in (102, 112, 122):
        cv.r(54, y, 20, 2, 'slate'); cv.r(54, y, 20, 1, 'grey')
        for x in range(56, 74, 4): cv.p(x, y, 'silver')
    cv.r(60, 108, 2, 3, 'gold'); cv.r(66, 108, 2, 3, 'gold')
    for i in range(3): cv.r(48 - i * 2, 126 + i * 2, 32 + i * 4, 2, 'slate' if i % 2 else 'grey')
    # wall torches
    for tx in (46, 82):
        cv.r(tx, 104, 2, 8, 'brown'); cv.r(tx - 1, 101, 4, 4, 'orange'); cv.r(tx, 99, 2, 3, 'yellow')
    return cv.im


def market_stall(color, goods, seed):
    R = random.Random(seed); cv = Canvas(48, 40)
    cv.r(3, 10, 2, 28, 'brown'); cv.r(43, 10, 2, 28, 'brown')
    cv.r(1, 22, 46, 16, 'plum'); cv.r(2, 23, 44, 14, 'clay'); cv.r(2, 23, 44, 2, 'tan')
    for x in range(4, 44, 4):                                          # goods
        c = R.choice(goods); cv.r(x, 19, 3, 4, 'plum'); cv.r(x, 20, 3, 2, c); cv.p(x, 20, 'white' if c not in ('sand', 'white') else 'tan')
    cv.r(0, 2, 48, 13, 'plum')
    for i in range(12): cv.r(1 + i * 4, 3, 4, 10, color if i % 2 == 0 else 'sand')
    for i in range(12): cv.r(1 + i * 4, 13, 4, 1, color if i % 2 == 0 else 'sand'); cv.r(2 + i * 4, 14, 2, 1, 'plum')
    cv.r(0, 1, 48, 2, 'brown')
    return cv.im


# ---------------- preview scenes ----------------
def ground(w, h, kind, seed=0):
    R = random.Random(seed); cv = Canvas(w, h)
    if kind == 'dirt':
        cv.r(0, 0, w, h, 'clay')
        for _ in range(w * h // 18): cv.p(R.randrange(w), R.randrange(h), R.choice(['tan', 'brown', 'skin2', 'clay']))
        for _ in range(w * h // 300):
            x, y = R.randrange(w), R.randrange(h)
            for i in range(5): cv.p(x + R.randrange(-2, 3), y + R.randrange(-2, 3), R.choice(['leaf', 'forest']))
    return cv.im


def put_char(sc, im, x, y):
    sc.alpha_composite(shadow(12), (x + 2, y + im.height - 2)); sc.alpha_composite(im, (x, y))


if __name__ == '__main__':
    from art import char
    # Scene 1: the Warren camp outside the walls
    W, H = 320, 200
    sc = ground(W, H, 'dirt', 2)
    sc.alpha_composite(town_wall(20), (0, 0))
    sc.alpha_composite(wagon(), (220, 54))
    sc.alpha_composite(patched_tent(1), (16, 58))
    sc.alpha_composite(patched_tent(2, ('navy', 'blue', 'night')), (74, 50))
    sc.alpha_composite(patched_tent(3, ('wine', 'red', 'plum')), (150, 72))
    sc.alpha_composite(bedroll('wine', 'red'), (20, 120)); sc.alpha_composite(bedroll('leaf', 'forest'), (56, 140))
    sc.alpha_composite(junk_pile(4), (110, 120)); sc.alpha_composite(junk_pile(7), (276, 150))
    sc.alpha_composite(campfire(0), (150, 140)); sc.alpha_composite(cook_pot(), (151, 128))
    sc.alpha_composite(BARREL, (200, 116)); sc.alpha_composite(CRATE, (214, 118)); sc.alpha_composite(HAY, (292, 110))
    put_char(sc, build('Old Mags', CAST['Old Mags']), 186, 136)
    put_char(sc, char('rags', hood=False), 128, 148)
    put_char(sc, build('Hob', CAST['Hob']), 92, 120)
    put_char(sc, build('Quiet Nell', CAST['Quiet Nell']), 252, 104)
    put_char(sc, build('Sim', CAST['Sim']), 40, 150)
    put_char(sc, build('Brack', CAST['Brack']), 220, 160)
    put_char(sc, build('Wren', CAST['Wren']), 70, 96)
    sc.alpha_composite(pip(), (166, 176))
    sc.resize((W * 4, H * 4), Image.NEAREST).save(HERE + '/scene_warren.png')

    # Scene 2: the home town square with the forge and the Ledger House
    W, H = 320, 200
    sc = Image.new('RGBA', (W, H))
    for ty in range(H // 16 + 1):
        for tx in range(W // 16): sc.alpha_composite(cobble(tx * 17 + ty * 5), (tx * 16, ty * 16))
    sc.alpha_composite(ledger_house(), (180, 0))
    sc.alpha_composite(forge(), (8, 40))
    sc.alpha_composite(market_stall('red', ['orange', 'gold', 'green', 'red'], 1), (114, 118))
    sc.alpha_composite(market_stall('navy', ['sand', 'white', 'tan', 'peach'], 2), (120, 50))
    put_char(sc, build('Reeve Halden', CAST['Reeve Halden']), 236, 140)
    put_char(sc, build('Ledger clerk', CAST['Ledger clerk']), 214, 146)
    put_char(sc, char('guard', {'s': 'skin2', 'S': 'skin'}), 196, 126)
    put_char(sc, char('guard', {'s': 'skin2', 'S': 'skin'}), 286, 128)
    put_char(sc, char('rags'), 60, 150)
    put_char(sc, build('Lina', CAST['Lina']), 268, 150)
    sc.resize((W * 4, H * 4), Image.NEAREST).save(HERE + '/scene_town.png')
    print('ok')
