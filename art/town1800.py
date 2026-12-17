"""The home town as a respectable 1800s European town: brick and stone townhouses, slate roofs, shopfronts, gas lamps."""
import random, sys, math
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from art import C, shadow, char, BARREL, CRATE, cobble
from houses import Canvas, vine
from cast import build, CAST, pip
from env import forge, circle
from world import Map, T, person, groups, CAT, PLANT, BASKET, SACK, tree_sprite, cart, puddle, recolor


def slate_roof(cv, x, y, w, h, R):
    cv.r(x - 1, y, w + 2, h, 'ink')
    for row in range(0, h - 2, 3):
        off = 2 if (row // 3) % 2 else 0
        for tx in range(x - off, x + w, 5):
            for yy in range(y + row + 1, y + row + 3):
                for xx in range(tx + 1, tx + 5):
                    if x <= xx < x + w: cv.p(xx, yy, 'slate' if yy == y + row + 1 else 'dusk')
            if x <= tx + 1 < x + w: cv.p(tx + 1, y + row + 1, 'grey')
    cv.r(x, y, w, 1, 'grey'); cv.r(x - 1, y + h - 2, w + 2, 2, 'ink')
    for _ in range(w // 10): cv.p(R.randrange(x + 2, x + w - 2), R.randrange(y + 2, y + h - 3), 'night')


def brick_chimney(cv, x, y, smoke=True):
    cv.r(x, y, 7, 11, 'ink'); cv.r(x + 1, y + 1, 5, 10, 'rust')
    for yy in range(y + 2, y + 11, 2): cv.r(x + 1, yy, 5, 1, 'brown')
    cv.r(x - 1, y, 9, 2, 'ink'); cv.r(x, y, 7, 1, 'grey')
    cv.r(x + 1, y - 3, 2, 3, 'clay'); cv.r(x + 4, y - 3, 2, 3, 'clay')
    if smoke:
        for i, (a, b) in enumerate([(2, -5), (3, -8), (1, -11), (4, -13)]): cv.p(x + a, y + b, (192, 203, 220, 160 - i * 35))


def facade(cv, x, y, w, h, kind, R):
    if kind == 'brick':
        cv.r(x, y, w, h, 'brown')
        for row in range(0, h, 3):
            o = (row // 3 % 2) * 3
            for bx in range(x - 3 + o, x + w, 6):
                x0, x1 = max(x, bx), min(x + w, bx + 5)
                if x1 > x0: cv.r(x0, y + row, x1 - x0, 2, R.choice(['rust', 'rust', 'wine', 'terra']))
    elif kind == 'stone':
        cv.r(x, y, w, h, 'grey')
        for row in range(0, h, 5):
            o = (row // 5 % 2) * 6
            for bx in range(x - 6 + o, x + w, 12):
                x0, x1 = max(x, bx), min(x + w, bx + 11)
                if x1 > x0: cv.r(x0, y + row, x1 - x0, 4, R.choice(['silver', 'silver', 'grey'])); cv.r(x0, y + row, x1 - x0, 1, 'white')
    else:  # painted stucco
        base, sh = R.choice([('sand', 'tan'), ('peach', 'skin'), ('silver', 'grey'), ('cyan', 'blue'), ('green', 'leaf')]) if kind == 'stucco' else ('sand', 'tan')
        if base in ('cyan', 'green'): base, sh = ('silver', 'grey')
        cv.r(x, y, w, h, base); cv.r(x + w - 2, y, 2, h, sh)
        for _ in range(w // 4): cv.p(R.randrange(x + 1, x + w - 1), R.randrange(y + 1, y + h - 1), sh)


def sash(cv, x, y, lit, R, h=12):
    cv.r(x - 1, y - 2, 9, 2, 'silver')                         # lintel
    cv.r(x - 1, y, 9, h + 1, 'ink'); cv.r(x, y + 1, 7, h - 1, 'white')
    cv.r(x + 1, y + 2, 5, h - 3, 'gold' if lit else 'night')
    if lit: cv.r(x + 1, y + 2, 2, 3, 'yellow')
    else: cv.p(x + 2, y + 3, 'dusk'); cv.p(x + 4, y + 6, 'dusk')
    cv.r(x + 1, y + h // 2, 5, 1, 'white'); cv.r(x + 3, y + 2, 1, h - 3, 'white')
    cv.r(x - 1, y + h, 9, 2, 'silver')                         # sill
    if R.random() < .25:                                       # window box
        cv.r(x - 1, y + h + 2, 9, 2, 'brown')
        for i in range(4): cv.p(x + i * 2, y + h + 1, R.choice(['red', 'pink', 'leaf', 'yellow']))


def townhouse(seed, w=None, shop=None):
    R = random.Random(seed)
    w = w or R.choice([48, 56, 64, 72])
    st = R.choice([2, 3, 3])
    roof_h = R.randrange(18, 24)
    wall_h = st * 20 + 6
    H = roof_h + wall_h
    cv = Canvas(w + 4, H + 20)
    top = 14
    slate_roof(cv, 2, top, w, roof_h, R)
    for cx in R.sample(range(6, w - 8, 4), 2): brick_chimney(cv, cx, top - 10, smoke=R.random() < .6)
    if R.random() < .6:                                        # dormer window
        dx = R.randrange(10, w - 18)
        cv.r(dx, top + 3, 12, 12, 'ink'); cv.r(dx + 1, top + 4, 10, 10, 'grey'); sash(cv, dx + 3, top + 6, R.random() < .3, R, 6)
        for i in range(7): cv.r(dx + 6 - i, top + 3 - i // 2, 2 * i, 1, 'dusk')
    fy = top + roof_h
    kind = R.choice(['brick', 'brick', 'stone', 'stucco', 'stucco'])
    cv.r(1, fy, w + 2, wall_h + 1, 'ink')
    facade(cv, 2, fy, w, wall_h, kind, R)
    cv.r(2, fy, w, 2, 'ink'); cv.r(2, fy + 2, w, 1, 'grey')     # cornice
    for s in range(1, st):                                     # string course between floors
        cv.r(2, fy + s * 20 + 2, w, 2, 'silver' if kind != 'stone' else 'white')
    nwin = max(2, (w - 8) // 16)
    xs = [4 + int((w - 12) * (i + .5) / nwin) for i in range(nwin)]
    for s in range(st - 1):
        for wx in xs: sash(cv, wx, fy + 6 + s * 20, R.random() < .2, R)
    gy = fy + (st - 1) * 20 + 4                                # ground floor
    if shop:
        name, col, goods = shop
        cv.r(2, gy, w, 7, 'ink'); cv.r(3, gy + 1, w - 2, 5, col)
        for i in range(min(len(name) * 3, w - 10)):
            if i % 3 != 2: cv.p(6 + i, gy + 3, 'gold'); cv.p(6 + i, gy + 2 + (i % 2), 'gold')
        cv.r(2, gy + 7, w, wall_h - (gy - fy) - 7, col)
        for wx in (5, w - 20):
            cv.r(wx, gy + 9, 17, 12, 'ink'); cv.r(wx + 1, gy + 10, 15, 10, 'night'); cv.r(wx + 1, gy + 10, 15, 2, 'dusk')
            for i in range(5): cv.r(wx + 2 + i * 3, gy + 15, 2, 4, R.choice(goods))
            cv.r(wx + 8, gy + 10, 1, 10, col)
        dx = w // 2 - 4
        cv.r(dx, gy + 8, 10, wall_h - (gy - fy) - 8, 'ink'); cv.r(dx + 1, gy + 9, 8, wall_h - (gy - fy) - 9, col); cv.r(dx + 2, gy + 11, 6, 6, 'night')
        for x in range(2, w + 2):                              # striped awning
            cv.r(x, gy + 6, 1, 4, col if (x // 4) % 2 else 'white'); cv.p(x, gy + 10, 'ink')
    else:
        dc = R.choice(['navy', 'forest', 'wine', 'ink', 'brown'])
        dx = R.choice([xs[0] - 2, xs[-1] - 2]) if len(xs) > 1 else w // 2 - 4
        dh = 16
        dy = fy + wall_h - dh - 2
        cv.r(dx - 2, dy - 6, 14, dh + 6, 'silver')            # stone door surround with fanlight
        for i in range(5): cv.r(dx + 5 - i, dy - 5 + i // 2, 2 * i, 1, 'gold' if i > 0 else 'ink')
        cv.r(dx, dy, 10, dh, 'ink'); cv.r(dx + 1, dy + 1, 8, dh - 1, dc)
        cv.r(dx + 2, dy + 3, 2, 5, 'ink'); cv.r(dx + 6, dy + 3, 2, 5, 'ink'); cv.r(dx + 2, dy + 10, 2, 4, 'ink'); cv.r(dx + 6, dy + 10, 2, 4, 'ink')
        cv.p(dx + 7, dy + 9, 'gold')
        for wx in xs:
            if abs(wx - dx) > 10: sash(cv, wx, gy + 4, R.random() < .3, R)
        cv.r(dx - 3, fy + wall_h - 2, 16, 2, 'white'); cv.r(dx - 4, fy + wall_h, 18, 2, 'silver')   # steps
        for rx in (dx - 5, dx + 14):                           # iron railings
            cv.r(rx, fy + wall_h - 6, 1, 8, 'ink'); cv.p(rx, fy + wall_h - 7, 'ink')
    cv.r(2, fy + wall_h - 1, w, 1, 'ink')
    return cv.im


def gas_lamp():
    cv = Canvas(10, 34)
    cv.r(4, 8, 2, 24, 'ink'); cv.r(2, 31, 6, 3, 'ink'); cv.r(1, 2, 8, 8, 'ink'); cv.r(2, 3, 6, 5, 'yellow'); cv.r(3, 4, 4, 3, 'white')
    cv.r(0, 1, 10, 2, 'ink'); cv.p(4, 0, 'ink'); cv.p(5, 0, 'ink')
    return cv.im


def clock_tower():
    R = random.Random(1); cv = Canvas(60, 140)
    slate_roof(cv, 6, 18, 48, 22, R)
    for i in range(18): cv.r(30 - i - 6, 18 - i, 2 * (i + 6), 1, 'dusk' if i % 2 else 'slate')
    cv.r(29, 0, 2, 8, 'gold')
    cv.r(6, 40, 48, 96, 'ink'); facade(cv, 7, 40, 46, 95, 'stone', R)
    circle(cv, 30, 60, 12, 'ink'); circle(cv, 30, 60, 11, 'gold'); circle(cv, 30, 60, 9, 'white')
    for a in range(12):
        ang = a / 12 * 6.283; cv.p(int(30 + math.cos(ang) * 8), int(60 + math.sin(ang) * 8), 'ink')
    cv.r(30, 53, 1, 7, 'ink'); cv.r(30, 60, 5, 1, 'ink')
    for wy in (80, 104): sash(cv, 26, wy, False, R)
    cv.r(20, 118, 20, 18, 'ink'); cv.r(21, 120, 18, 16, 'brown'); cv.r(29, 120, 2, 16, 'ink')
    return cv.im


def statue():
    cv = Canvas(30, 48)
    cv.r(3, 32, 24, 16, 'ink'); cv.r(4, 33, 22, 14, 'grey'); cv.r(4, 33, 22, 2, 'silver'); cv.r(2, 44, 26, 4, 'slate')
    cv.r(10, 6, 10, 26, 'ink'); cv.r(11, 7, 8, 25, 'leaf'); cv.r(11, 7, 3, 25, 'green')
    circle(cv, 15, 5, 4, 'ink'); circle(cv, 15, 5, 3, 'leaf'); cv.r(18, 10, 8, 2, 'leaf')
    return cv.im


def carriage():
    cv = Canvas(64, 34)
    cv.r(0, 14, 18, 12, 'ink'); cv.r(1, 15, 16, 10, 'brown'); cv.r(14, 10, 6, 8, 'ink'); cv.r(15, 11, 4, 6, 'brown')  # horse
    for x in (3, 7, 12, 15): cv.r(x, 26, 2, 6, 'ink')
    cv.r(18, 16, 6, 2, 'ink')
    cv.r(24, 4, 34, 20, 'ink'); cv.r(25, 5, 32, 18, 'wine'); cv.r(25, 5, 32, 3, 'red'); cv.r(30, 9, 10, 8, 'night'); cv.r(44, 9, 10, 8, 'night')
    cv.r(24, 4, 34, 1, 'gold')
    for wx in (30, 52): circle(cv, wx, 26, 7, 'ink'); circle(cv, wx, 26, 5, 'brown'); circle(cv, wx, 26, 1, 'gold')
    return cv.im


def flower_seller():
    cv = Canvas(30, 22)
    cv.r(1, 10, 28, 10, 'ink'); cv.r(2, 11, 26, 8, 'brown'); cv.r(2, 11, 26, 2, 'clay')
    R = random.Random(4)
    for x in range(3, 27, 2):
        cv.p(x, 9, 'leaf'); cv.p(x, 8, R.choice(['red', 'pink', 'yellow', 'white', 'rose'])); cv.p(x + 1, 7, R.choice(['red', 'pink', 'yellow']))
    circle(cv, 6, 20, 2, 'ink'); circle(cv, 24, 20, 2, 'ink')
    return cv.im


TW, TH = 56 * T, 40 * T
STREETS = [   # gently curving streets, a few wide, a few narrow
    ([(-10, 300), (120, 296), (260, 310), (400, 320), (540, 312), (680, 300), (820, 306), (900, 310)], 64),   # high street
    ([(420, 320), (430, 420), (420, 520), (440, 650)], 48),                                                    # market street south
    ([(420, 320), (400, 220), (420, 120), (410, -10)], 44),                                                    # north road
    ([(-10, 520), (150, 510), (300, 530), (420, 520)], 40),
    ([(420, 520), (560, 530), (720, 510), (900, 520)], 40),
    ([(180, 300), (190, 200), (170, 100), (180, -10)], 30),
    ([(660, 300), (650, 200), (680, 100), (670, -10)], 30),
    ([(170, 130), (300, 136), (410, 138)], 40),                                                                # back lane: Bram's street
    ([(150, 510), (170, 600), (160, 660)], 28),
    ([(720, 510), (700, 600), (710, 660)], 28),
]
SQUARE = (420, 320, 110, 60)


def mask_streets():
    m = np.zeros((TH, TW), bool); yy, xx = np.mgrid[0:TH, 0:TW]
    for pts, w in STREETS:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) / 4) + 1
            for i in range(n + 1):
                cx, cy = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; r = w / 2
                xa, xb, ya, yb = int(max(0, cx - r)), int(min(TW, cx + r + 1)), int(max(0, cy - r)), int(min(TH, cy + r + 1))
                if xa < xb and ya < yb: m[ya:yb, xa:xb] |= (xx[ya:yb, xa:xb] - cx) ** 2 + (yy[ya:yb, xa:xb] - cy) ** 2 <= r * r
    cx, cy, rx, ry = SQUARE; m |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    return m


def build_town1800():
    R = random.Random(8)
    mask = mask_streets()
    m = Map(56, 40)
    base = Image.new('RGBA', (TW, TH))
    for ty in range(40):
        for tx in range(56): base.alpha_composite(cobble(tx * 13 + ty * 7), (tx * T, ty * T))
    # sea of slate roofs everywhere that is not a street
    roofs = Canvas(TW, TH); RR = random.Random(3)
    for by in range(0, TH, 26):
        x = -RR.randrange(0, 40)
        while x < TW:
            w = RR.randrange(40, 90)
            if RR.random() < .45:
                from houses import tile_roof
                tile_roof(roofs, x, by + RR.randrange(-2, 3), w, 26, RR)
            else: slate_roof(roofs, x, by + RR.randrange(-2, 3), w, 26, RR)
            if RR.random() < .7: brick_chimney(roofs, x + RR.randrange(4, max(5, w - 10)), by + 4, smoke=RR.random() < .4)
            x += w + 1
    base.paste(roofs.im, (0, 0), Image.fromarray(((~mask) * 255).astype('uint8')))
    # pavements: a strip of pale flagstones along the top edge of each street
    px = base.load()
    top_edge = mask[1:, :] & ~mask[:-1, :]
    ys, xs = np.nonzero(top_edge)
    for y, x in zip(ys, xs):
        for k in range(1, 9):
            if y + k < TH and mask[y + k, x]: px[x, y + k] = C['silver'] if (x // 8 + k // 4) % 2 else C['grey']
        if y + 9 < TH and mask[y + 9, x]: px[x, y + 9] = C['slate']
    m.im = base
    occ = mask.copy()
    # buildings along the streets, front on the street edge; shops on the high street and market street
    SHOPS = [('BAKER', 'gold', ['tan', 'sand', 'clay']), ('DRAPER', 'navy', ['red', 'blue', 'sand']), ('APOTHECARY', 'forest', ['green', 'cyan', 'white']),
             ('BOOKS', 'wine', ['brown', 'red', 'navy']), ('TEA', 'leaf', ['tan', 'gold', 'clay']), ('HATTER', 'ink', ['dusk', 'wine', 'grey']),
             ('BUTCHER', 'red', ['peach', 'red', 'white']), ('CLOCKS', 'navy', ['gold', 'silver', 'gold']), ('GROCER', 'forest', ['orange', 'red', 'green'])]
    pool = [townhouse(1500 + i, shop=(SHOPS[i % len(SHOPS)] if i % 3 == 0 else None)) for i in range(54)]
    def street_y(pts, x):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / max(1, x1 - x0)
        return None
    hocc = np.zeros((TH, TW), bool)
    for si in (0, 3, 4, 7):
        pts, w = STREETS[si]
        x = pts[0][0] + R.randrange(-20, 0)
        while x < pts[-1][0]:
            h = pool[R.randrange(len(pool))]; hw, hh = h.width, h.height
            cy = street_y(pts, x + hw / 2)
            if cy is None: x += 8; continue
            band0 = int(cy - w / 2 - 80); band1 = int(cy + 4)
            cols = []
            for xx in range(max(0, x + 4), min(TW, x + hw - 4), 4):
                col = mask[max(0, band0):band1, xx]
                if col.any(): cols.append(max(0, band0) + int(np.argmax(col)))
            if not cols: x += 8; continue
            y_front = int(np.median(cols)) + 2
            y = y_front - hh + 18
            x0, x1 = max(0, x + 2), min(TW, x + hw - 2)
            if x1 <= x0: x += hw; continue
            body = mask[max(0, y + 24):max(1, y_front - 14), x0:x1]
            crossing = body.size and body.mean() > .2
            if crossing or hocc[max(0, y + 16):y_front - 2, x0:x1].any():
                x += 10; continue
            hocc[max(0, y):y_front, x0:x1] = True; m.put(h, x, y); x += hw - 3
    # Bram's smithy on the back lane, sealed by the Ledger; slate roof to match the town
    f = recolor(forge(), {'terra': 'slate', 'rust': 'dusk', 'orange': 'grey', 'brown': 'ink'})
    m.put(f, 250, 112 - f.height + 6)
    # the square: clock tower, statue, trees, benches, flower seller, carriage
    cx, cy = SQUARE[0], SQUARE[1]
    m.put(clock_tower(), cx + 60, cy - 150)
    m.put(statue(), cx - 15, cy - 30)
    for (x, y) in [(cx - 90, cy - 40), (cx - 70, cy + 20), (cx + 70, cy + 18)]: m.put(tree_sprite(x), x, y)
    m.put(flower_seller(), cx - 50, cy + 30)
    m.put(carriage(), cx + 120, cy + 6)
    for i in range(0, TW, 96):
        for (sy) in (300 - 26, 520 - 20):
            if mask[min(TH - 1, sy + 30), min(TW - 1, i + 30)]: m.put(gas_lamp(), i + 24, sy)
    # people: well-dressed townsfolk, a newspaper boy, a constable (guard) near the smithy
    import world as _w
    _orig_put = m.put
    def _put(sp, x, y, z=None):
        if sp.height in (24,) or (sp.height == 3 and sp.width == 12):
            fx, fy = int(x + 8), int((z if z is not None else y + sp.height) - 1)
            if not (0 <= fx < TW and 0 <= fy < TH and mask[fy, fx]): return
        _orig_put(sp, x, y, z)
    m.put = _put
    groups(m, [(cx, cy + 40, 5), (120, 330, 3), (300, 330, 3), (560, 330, 3), (760, 330, 3), (420, 460, 3), (200, 540, 2), (620, 540, 3), (420, 200, 2)], 88, poor=False)
    for (x, y) in [(60, 300), (240, 320), (500, 300), (700, 320), (850, 300), (430, 400), (410, 600), (330, 520), (540, 520), (180, 160), (660, 160)]:
        p = person(x * 7 + y, child=R.random() < .15, poor=False); m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(p, x, y)
    for (x, y) in [(330, 300), (500, 520), (200, 520)]: m.put(CAT, x, y)
    g = char('guard', {'s': 'skin2', 'S': 'skin'}); m.put(shadow(12), 300, 112 + 4 + 22, z=112 + 27); m.put(g, 298, 116)
    m.put(shadow(12), 230, 118 + 22, z=118 + 23); m.put(char('rags'), 228, 118)
    return m.render()


if __name__ == '__main__':
    img = build_town1800(); img.save(HERE + '/map_town_full.png')
    img.crop((300, 190, 540, 340)).resize((960, 600), Image.NEAREST).save(HERE + '/map_town_close.png')
    img.crop((140, 20, 380, 170)).resize((960, 600), Image.NEAREST).save(HERE + '/map_town_close2.png')
    print('ok')
