"""The home town as a late-medieval (1400s-1500s) kingdom market town: timber-framed houses, thatch and tile, church, keep."""
import random, sys, math
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
from art import C, shadow, char, BARREL, CRATE, HAY, cobble
from houses import Canvas, tile_roof
from env import forge, circle, market_stall
from world import Map, T, person, groups, CAT, CHICKEN, GOAT, SACK, BASKET, WOOD, tree_sprite, cart, well, puddle
from town1800 import STREETS, SQUARE, TW, TH, mask_streets, facade


def thatch_roof(cv, x, y, w, h, R):
    cv.r(x - 2, y + 1, w + 4, h, 'plum'); cv.r(x - 1, y, w + 2, 1, 'plum')
    cv.r(x - 1, y + 1, w + 2, h - 2, 'tan')
    for _ in range(w * h // 5):
        xx, yy = R.randrange(x, x + w), R.randrange(y + 2, y + h - 2)
        cv.r(xx, yy, 1, R.randrange(2, 5), R.choice(['sand', 'clay', 'tan', 'gold']))
    cv.r(x - 1, y, w + 2, 3, 'brown'); cv.r(x - 1, y + 3, w + 2, 1, 'clay')            # ridge
    for xx in range(x, x + w, 6): cv.r(xx, y + 1, 3, 1, 'clay')                         # ridge stitching
    cv.r(x - 2, y + h - 3, w + 4, 2, 'clay'); cv.r(x - 2, y + h - 1, w + 4, 1, 'plum')  # thick eave
    for _ in range(w // 12): cv.p(R.randrange(x, x + w), R.randrange(y + 4, y + h - 4), 'leaf')  # moss


def lattice(cv, x, y, w, h, lit, R):
    cv.r(x - 3, y - 1, 3, h + 2, 'brown'); cv.r(x + w, y - 1, 3, h + 2, 'brown')       # open shutters
    cv.p(x - 2, y + 1, 'plum'); cv.p(x + w + 1, y + 1, 'plum')
    cv.r(x - 1, y - 1, w + 2, h + 2, 'plum')
    cv.r(x, y, w, h, 'gold' if lit else 'night')
    for yy in range(h):
        for xx in range(w):
            if (xx + yy) % 3 == 0 or (xx - yy) % 3 == 0: cv.p(x + xx, y + yy, 'plum' if lit else 'dusk')
    cv.r(x - 1, y + h + 1, w + 2, 1, 'brown')


def timber_wall(cv, x, y, w, h, R, plaster):
    cv.r(x, y, w, h, plaster)
    for _ in range(w * h // 40): cv.p(R.randrange(x, x + w), R.randrange(y, y + h), 'sand' if plaster == 'white' else 'tan')
    cv.r(x, y, w, 2, 'plum'); cv.r(x, y + h - 2, w, 2, 'plum')
    posts = list(range(x, x + w - 1, R.choice([10, 12, 14]))) + [x + w - 2]
    for px_ in posts: cv.r(px_, y, 2, h, 'plum')
    cv.r(x, y + h // 2, w, 1, 'plum')
    for a, b in zip(posts, posts[1:]):                                                  # braces in some panels
        if R.random() < .45:
            span = b - a - 2
            for i in range(span):
                yy = y + 2 + int(i * (h - 4) / max(1, span)) if R.random() < 2 else 0
                cv.r(a + 2 + i, yy, 1, 2, 'plum')


def timber_house(seed, w=None, shop=None):
    R = random.Random(seed)
    w = w or R.choice([36, 44, 52, 60])
    st = R.choice([2, 2, 3])
    gable = R.random() < .45
    thatch = R.random() < .4
    roof_h = R.randrange(22, 30)
    up_h, gr_h = 18, 22
    wall_h = (st - 1) * up_h + gr_h
    H = roof_h + wall_h
    cv = Canvas(w + 10, H + 22); ox = 5
    top = 16
    # roof
    if thatch: thatch_roof(cv, ox - 2, top, w + 4, roof_h + 2, R)
    else: tile_roof(cv, ox - 2, top, w + 4, roof_h + 2, R)
    # chimney (stone)
    if R.random() < .7:
        cx = R.randrange(ox + 4, ox + w - 10); cv.r(cx, top - 10, 7, 14, 'plum'); cv.r(cx + 1, top - 9, 5, 13, 'grey')
        cv.r(cx + 1, top - 9, 5, 1, 'silver')
        for i, (a, b) in enumerate([(2, -13), (3, -16), (1, -19)]): cv.p(cx + a, top + b, (192, 203, 220, 150 - i * 40))
    fy = top + roof_h
    plaster = R.choice(['sand', 'white', 'sand', 'tan', 'white'])
    # upper floors jettied out over the ground floor
    for s in range(st - 1):
        yy = fy + s * up_h
        timber_wall(cv, ox - 2, yy, w + 4, up_h, R, plaster)
        cv.r(ox - 2, yy + up_h, w + 4, 2, 'brown'); cv.r(ox - 2, yy + up_h + 1, w + 4, 1, 'plum')  # jetty beam
        nwin = max(1, (w - 6) // 18)
        for i in range(nwin):
            lattice(cv, ox + 4 + int((w - 14) * (i + .5) / nwin), yy + 5, 7, 8, R.random() < .25, R)
    if gable:                                                                           # front gable in the roof
        gy = fy
        for i in range(roof_h - 4):
            half = (w // 2) * (roof_h - 4 - i) // (roof_h - 4)
            cv.r(ox + w // 2 - half, gy - 1 - i, 2 * half, 1, plaster)
            cv.p(ox + w // 2 - half - 1, gy - 1 - i, 'plum'); cv.p(ox + w // 2 + half, gy - 1 - i, 'plum')
            cv.p(ox + w // 2 - half - 2, gy - 1 - i, 'brown'); cv.p(ox + w // 2 + half + 1, gy - 1 - i, 'brown')
        cv.r(ox + w // 2 - 1, gy - roof_h + 6, 2, roof_h - 6, 'plum')
        lattice(cv, ox + w // 2 - 4, gy - 11, 7, 6, R.random() < .3, R)
    # ground floor: stone or timber
    gy = fy + (st - 1) * up_h + 2
    if R.random() < .5: facade(cv, ox, gy, w, gr_h - 2, 'stone', R)
    else: timber_wall(cv, ox, gy, w, gr_h - 2, R, plaster)
    if shop:
        name, col, goods = shop
        cv.r(ox + 3, gy + 6, w - 18, 12, 'plum'); cv.r(ox + 4, gy + 7, w - 20, 10, 'night')
        cv.r(ox + 2, gy + 14, w - 16, 3, 'clay'); cv.r(ox + 2, gy + 17, w - 16, 1, 'plum')  # shutter let down as a counter
        for i in range(ox + 4, ox + w - 16, 3): cv.r(i, gy + 12, 2, 2, R.choice(goods))
        cv.r(ox + 3, gy + 3, w - 18, 3, col)                                            # cloth awning
        for i in range(ox + 3, ox + w - 15, 2): cv.p(i, gy + 6, col if i % 4 else 'plum')
        dx = ox + w - 13
        # hanging sign on an iron bracket
        cv.r(ox - 4, gy - 4, 10, 1, 'plum'); cv.r(ox - 3, gy - 3, 1, 2, 'plum'); cv.r(ox + 4, gy - 3, 1, 2, 'plum')
        cv.r(ox - 4, gy - 1, 10, 8, 'plum'); cv.r(ox - 3, gy, 8, 6, col); cv.r(ox - 1, gy + 2, 4, 2, 'gold')
    else:
        dx = R.choice([ox + 4, ox + w - 14])
        lattice(cv, ox + w - 18 if dx < ox + w // 2 else ox + 6, gy + 6, 8, 7, R.random() < .3, R)
    dh = 15
    cv.r(dx, gy + gr_h - dh - 2, 10, dh, 'plum')
    cv.r(dx + 1, gy + gr_h - dh - 1, 8, dh - 1, 'brown')
    for i in range(3): cv.r(dx + 1 + i * 3, gy + gr_h - dh, 1, dh - 2, 'clay')
    cv.r(dx + 1, gy + gr_h - dh + 3, 8, 1, 'plum'); cv.r(dx + 1, gy + gr_h - 6, 8, 1, 'plum')
    cv.p(dx + 7, gy + gr_h - 9, 'gold')
    cv.r(dx + 1, gy + gr_h - dh - 2, 8, 1, 'brown'); cv.r(dx + 2, gy + gr_h - dh - 3, 6, 1, 'plum')  # arch
    cv.r(dx - 1, gy + gr_h - 2, 12, 2, 'grey')                                          # stone step
    if R.random() < .35:                                                                # a barrel or bench by the door
        cv.im.alpha_composite(BARREL, (ox + (w - 10 if dx < ox + w // 2 else 1), cv.im.height - BARREL.height - 4))
    return cv.im


def torch_post():
    cv = Canvas(10, 34)
    cv.r(4, 8, 2, 25, 'brown'); cv.r(3, 31, 4, 3, 'plum'); cv.r(2, 6, 6, 3, 'plum')
    cv.r(3, 2, 4, 4, 'orange'); cv.r(4, 0, 2, 3, 'yellow'); cv.p(4, 3, 'white')
    return cv.im


def market_cross():
    cv = Canvas(30, 46)
    for i, (w_, c) in enumerate([(28, 'grey'), (22, 'silver'), (16, 'grey')]):
        x = (30 - w_) // 2; y = 40 - i * 4
        cv.r(x, y, w_, 5, 'plum'); cv.r(x + 1, y, w_ - 2, 4, c); cv.r(x + 1, y, w_ - 2, 1, 'white')
    cv.r(13, 6, 4, 28, 'plum'); cv.r(14, 6, 2, 28, 'silver')
    cv.r(8, 11, 14, 4, 'plum'); cv.r(9, 12, 12, 2, 'silver'); cv.r(14, 4, 2, 2, 'plum')
    return cv.im


def church():
    R = random.Random(5); cv = Canvas(96, 170)
    # tower with spire
    for i in range(44):
        half = 2 + i * 12 // 44
        cv.r(24 - half, 4 + i, 2 * half, 1, 'slate' if i % 3 else 'dusk'); cv.p(24 - half, 4 + i, 'plum')
    cv.r(23, 0, 2, 6, 'gold'); cv.r(21, 2, 6, 1, 'gold')
    cv.r(8, 48, 32, 118, 'plum'); facade(cv, 9, 48, 30, 117, 'stone', R)
    for x in range(9, 39, 6): cv.r(x, 46, 4, 3, 'grey'); cv.p(x, 46, 'plum')
    for wy in (60, 90):
        cv.r(20, wy, 8, 16, 'plum'); cv.r(21, wy + 2, 6, 14, 'night'); cv.r(22, wy, 4, 2, 'plum'); cv.r(23, wy + 1, 2, 15, 'dusk')
    # nave with tall roof and pointed windows
    tile_roof(cv, 38, 78, 56, 40, R)
    cv.r(38, 118, 56, 48, 'plum'); facade(cv, 39, 118, 54, 47, 'stone', R)
    for wx in (46, 62, 78):
        cv.r(wx, 124, 8, 22, 'plum'); cv.r(wx + 1, 127, 6, 19, 'blue'); cv.r(wx + 2, 125, 4, 2, 'plum')
        for yy in range(128, 146, 3): cv.r(wx + 1, yy, 6, 1, 'navy')
        cv.p(wx + 3, 131, 'red'); cv.p(wx + 4, 137, 'gold'); cv.p(wx + 2, 141, 'leaf')
    # west door
    cv.r(16, 140, 16, 26, 'plum'); cv.r(17, 144, 14, 22, 'brown'); cv.r(18, 141, 12, 3, 'plum'); cv.r(23, 144, 2, 22, 'plum')
    for yy in (149, 158): cv.r(17, yy, 14, 1, 'night')
    return cv.im


def keep():
    """The lord's keep: thick stone, crenellations, the king's banners."""
    R = random.Random(9); cv = Canvas(150, 150)
    for (x, w_, top) in [(0, 34, 20), (116, 34, 20), (30, 90, 40)]:
        cv.r(x, top, w_, 150 - top, 'plum'); facade(cv, x + 1, top + 4, w_ - 2, 146 - top - 4, 'stone', R)
        for cx in range(x, x + w_, 8): cv.r(cx, top, 5, 5, 'plum'); cv.r(cx + 1, top + 1, 3, 4, 'silver')
        cv.r(x, top + 5, w_, 2, 'plum')
    for tx in (0, 116):                                                                 # conical tower roofs
        for i in range(24):
            half = 2 + i * 17 // 24
            cv.r(tx + 17 - half, i - 4 + 0, 2 * half, 1, 'navy' if i % 3 else 'blue')
        cv.r(tx + 16, 0, 2, 6, 'plum')
    for tx in (14, 130):
        for wy in (50, 80): cv.r(tx, wy, 4, 10, 'plum'); cv.r(tx + 1, wy + 1, 2, 8, 'night')
    # banners: the king's colours (red and gold)
    for bx in (46, 98):
        cv.r(bx, 52, 14, 34, 'plum'); cv.r(bx + 1, 53, 12, 32, 'red'); cv.r(bx + 1, 53, 12, 2, 'gold')
        cv.r(bx + 4, 62, 6, 8, 'gold'); cv.r(bx + 6, 60, 2, 2, 'gold')
        for i in range(6): cv.p(bx + 1 + i * 2, 85, 'plum')
    # gate with portcullis
    cv.r(60, 104, 30, 46, 'plum'); cv.r(62, 108, 26, 42, 'night')
    for x in range(64, 88, 4): cv.r(x, 108, 1, 30, 'grey')
    for y in range(112, 138, 5): cv.r(62, y, 26, 1, 'grey')
    for i in range(5): cv.r(62 + i, 104 + 4 - i, 26 - 2 * i, 1, 'plum')
    return cv.im


def stocks():
    cv = Canvas(28, 18)
    cv.r(2, 6, 2, 12, 'brown'); cv.r(24, 6, 2, 12, 'brown')
    cv.r(0, 6, 28, 6, 'plum'); cv.r(1, 7, 26, 4, 'clay')
    for hx in (7, 14, 20): circle(cv, hx, 9, 1, 'night')
    return cv.im


def banner_pole(col):
    cv = Canvas(14, 40)
    cv.r(1, 0, 2, 40, 'brown'); cv.r(3, 3, 10, 16, 'plum'); cv.r(3, 4, 9, 14, col); cv.r(6, 8, 4, 4, 'gold')
    for i in range(5): cv.p(3 + i * 2, 18, 'plum')
    return cv.im


def build_town1400():
    R = random.Random(8)
    mask = mask_streets()
    m = Map(56, 40)
    base = Image.new('RGBA', (TW, TH))
    for ty in range(40):
        for tx in range(56): base.alpha_composite(cobble(tx * 13 + ty * 7), (tx * T, ty * T))
    # muddy edges and dung on the cobbles, darker centre gutter
    arr = np.array(base)
    yy, xx = np.mgrid[0:TH, 0:TW]
    rng = np.random.default_rng(3)
    n = (np.sin(xx / 23.0) + np.sin(yy / 17.0 + xx / 41.0) + rng.random((TH, TW)) * .15)
    edge = mask & ~(np.roll(mask, 10, 0) & np.roll(mask, -10, 0) & np.roll(mask, 10, 1) & np.roll(mask, -10, 1))
    mud = (edge & (n > .2)) | (mask & (n > 1.6))
    arr[mud] = (arr[mud] * .35 + np.array(tuple(C['brown'][:3]) + (255,)) * .65).astype('uint8')
    st_ = mask & ~mud
    arr[st_, :3] = (arr[st_, :3] * np.array([.86, .82, .74])).astype('uint8')
    base = Image.fromarray(arr)
    # sea of thatch and red tile roofs (no slate) off the streets, with a few garden plots
    roofs = Canvas(TW, TH); RR = random.Random(3)
    for by in range(0, TH, 28):
        x = -RR.randrange(0, 40)
        while x < TW:
            w = RR.randrange(34, 72); yo = by + RR.randrange(-3, 4)
            k = RR.random()
            if k < .45: thatch_roof(roofs, x, yo, w, 28, RR)
            elif k < .92: tile_roof(roofs, x, yo, w, 28, RR)
            else:                                                                       # a kitchen garden
                roofs.r(x, yo, w, 28, 'forest')
                for gx in range(x + 2, x + w - 2, 4):
                    roofs.r(gx, yo + 3, 2, 22, 'brown')
                    for gy in range(yo + 4, yo + 24, 3): roofs.p(gx + RR.choice((0, 1)), gy, RR.choice(['leaf', 'green', 'leaf']))
            if k < .92 and RR.random() < .6:
                cx = x + RR.randrange(4, max(5, w - 10)); roofs.r(cx, yo + 2, 6, 9, 'plum'); roofs.r(cx + 1, yo + 3, 4, 8, 'grey')
            x += w + 1
    base.paste(roofs.im, (0, 0), Image.fromarray(((~mask) * 255).astype('uint8')))
    m.im = base

    SHOPS = [('BAKER', 'gold', ['tan', 'sand', 'clay']), ('WEAVER', 'navy', ['red', 'blue', 'sand']), ('HERBS', 'forest', ['green', 'leaf', 'white']),
             ('CHANDLER', 'wine', ['white', 'sand', 'gold']), ('ALE', 'clay', ['tan', 'gold', 'brown']), ('COOPER', 'brown', ['clay', 'brown', 'tan']),
             ('BUTCHER', 'red', ['peach', 'red', 'white']), ('POTTER', 'rust', ['clay', 'terra', 'tan']), ('CHEESE', 'gold', ['yellow', 'gold', 'sand'])]
    pool = [timber_house(2500 + i, shop=(SHOPS[i % len(SHOPS)] if i % 3 == 0 else None)) for i in range(60)]

    def street_y(pts, x):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / max(1, x1 - x0)
        return None
    hocc = np.zeros((TH, TW), bool)
    # Bram's smithy on the back lane, sealed by the Ledger: placed first so the row of houses fits round it
    f = forge(); m.put(f, 250, 128 - f.height)
    hocc[0:128, 244:352] = True
    for si in (0, 3, 4, 7):
        pts, w = STREETS[si]
        x = pts[0][0] + R.randrange(-20, 0)
        while x < pts[-1][0]:
            h = pool[R.randrange(len(pool))]; hw, hh = h.width, h.height
            cy = street_y(pts, x + hw / 2)
            if cy is None: x += 8; continue
            band0 = int(cy - w / 2 - 80); band1 = int(cy + 4)
            cols = []
            for xx_ in range(max(0, x + 6), min(TW, x + hw - 6), 4):
                col = mask[max(0, band0):band1, xx_]
                if col.any(): cols.append(max(0, band0) + int(np.argmax(col)))
            if not cols: x += 8; continue
            y_front = int(np.median(cols)) + 2
            y = y_front - hh + 20
            x0, x1 = max(0, x + 4), min(TW, x + hw - 4)
            if x1 <= x0: x += hw; continue
            body = mask[max(0, y + 26):max(1, y_front - 14), x0:x1]
            if (body.size and body.mean() > .2) or hocc[max(0, y + 18):y_front - 2, x0:x1].any():
                x += 10; continue
            hocc[max(0, y):y_front, x0:x1] = True; m.put(h, x, y); x += hw - 5

    cx, cy = SQUARE[0], SQUARE[1]
    # the church looks over the market square; the lord's keep closes the north road
    m.put(church(), cx + 52, cy - 176)
    m.put(keep(), 410 - 75, -24)
    m.put(market_cross(), cx - 15, cy - 26)
    m.put(well(), cx - 80, cy + 10)
    m.put(stocks(), cx + 40, cy + 34)
    for i, (sx, sy, col, goods) in enumerate([(cx - 150, cy - 18, 'red', ['red', 'orange', 'leaf']), (cx - 110, cy + 30, 'navy', ['white', 'sand', 'tan']),
                                              (cx + 92, cy + 22, 'forest', ['leaf', 'green', 'yellow']), (cx - 40, cy + 40, 'gold', ['tan', 'clay', 'sand'])]):
        m.put(market_stall(col, goods, 40 + i), sx, sy)
    for (x, y) in [(cx + 140, cy - 30), (cx - 190, cy + 18)]: m.put(tree_sprite(x), x, y)
    m.put(cart(), cx + 150, cy + 10)
    m.put(HAY, cx + 135, cy + 34); m.put(SACK, cx - 60, cy + 46); m.put(BASKET, cx - 52, cy + 48); m.put(WOOD, 236, 126)
    for (x, y) in [(cx - 30, cy + 52), (cx - 24, cy + 56), (cx + 120, cy + 40)]: m.put(CHICKEN, x, y)
    m.put(GOAT, cx + 165, cy + 40)
    for b in (380, 446): m.put(banner_pole('red'), b, 160)
    for i in range(30, TW, 110):
        for sy in (300 - 30, 520 - 24):
            if mask[min(TH - 1, sy + 32), min(TW - 1, i + 4)]: m.put(torch_post(), i, sy)
    for (x, y) in [(120, 330), (610, 540), (300, 520)]: m.put(puddle(x), x, y)

    _orig_put = m.put
    def _put(sp, x, y, z=None):
        if sp.height == 24 or (sp.height == 3 and sp.width == 12):
            fx, fy = int(x + 8), int((z if z is not None else y + sp.height) - 1)
            if not (0 <= fx < TW and 0 <= fy < TH and mask[fy, fx]): return
        _orig_put(sp, x, y, z)
    m.put = _put
    groups(m, [(cx, cy + 60, 5), (120, 330, 3), (300, 330, 3), (560, 330, 3), (760, 330, 3), (420, 460, 3), (200, 540, 2), (620, 540, 3), (420, 200, 2)], 88, poor=True)
    for (x, y) in [(60, 300), (240, 320), (500, 300), (700, 320), (850, 300), (430, 400), (410, 600), (330, 520), (540, 520), (180, 160), (660, 160)]:
        p = person(x * 7 + y, child=R.random() < .2, poor=R.random() < .6); m.put(shadow(12), x + 2, y + 22, z=y + 23); m.put(p, x, y)
    for (x, y) in [(330, 300), (500, 520)]: m.put(CAT, x, y)
    for (gx, gy) in [(400, 130), (428, 130)]:                                          # keep gate guards
        m.put(shadow(12), gx + 2, gy + 22, z=gy + 23); m.put(char('guard', {'s': 'skin2', 'S': 'skin'}), gx, gy)
    m.put(shadow(12), 300, 138, z=139); m.put(char('guard', {'s': 'skin2', 'S': 'skin'}), 298, 116)
    m.put(shadow(12), 230, 140, z=141); m.put(char('rags'), 228, 118)
    return m.render()


if __name__ == '__main__':
    img = build_town1400(); img.save(HERE + '/map_town_full.png')
    img.crop((300, 150, 540, 300)).resize((960, 600), Image.NEAREST).save(HERE + '/map_town_close.png')
    img.crop((140, 20, 380, 170)).resize((960, 600), Image.NEAREST).save(HERE + '/map_town_close2.png')
    img.crop((40, 380, 280, 530)).resize((960, 600), Image.NEAREST).save(HERE + '/map_town_close3.png')
    print('ok')
