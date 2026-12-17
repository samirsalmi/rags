"""The Warren as a place that feels underground: stacked shacks, alleys roofed over with planks and tarps, lit only by fire and lanterns."""
import random, sys, math
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import world
from world import PATHS, SQUARE, path_mask
from houses import Canvas
from art import C

W3, H3 = 56 * 16, 40 * 16


def col(c): return np.array(C[c][:3], float)


def tarp(w, h, R):
    base, dark, light = R.choice([('clay', 'brown', 'tan'), ('navy', 'night', 'blue'), ('wine', 'plum', 'red'), ('forest', 'deep', 'leaf'), ('brown', 'plum', 'clay'), ('grey', 'slate', 'silver')])
    cv = Canvas(w, h)
    cv.r(0, 0, w, h, 'plum'); cv.r(1, 1, w - 2, h - 2, base)
    for yy in range(h // 2 - 2, h // 2 + 3): cv.r(2, yy, w - 4, 1, dark)                # sag
    for _ in range(R.randrange(1, 4)):                                                   # patches
        pw, ph = R.randrange(5, 12), R.randrange(4, 8); px, py = R.randrange(1, max(2, w - pw)), R.randrange(1, max(2, h - ph))
        pc = R.choice(['tan', 'navy', 'wine', 'sand', 'leaf', 'grey'])
        cv.r(px, py, pw, ph, 'plum'); cv.r(px + 1, py + 1, pw - 2, ph - 2, pc)
        for i in range(px, px + pw, 2): cv.p(i, py, light)
    for x in range(3, w - 2, 7): cv.p(x, 1, light)
    for (x, y) in [(0, 0), (w - 2, 0), (0, h - 2), (w - 2, h - 2)]: cv.r(x, y, 2, 2, 'ink')
    if R.random() < .4:                                                                   # a torn hole that lets a little light through
        hx, hy = R.randrange(3, max(4, w - 8)), R.randrange(3, max(4, h - 6))
        cv.im.paste((0, 0, 0, 0), (hx, hy, hx + 4, hy + 3))
    return cv.im


def planks(w, h, vertical, R):
    """A plank walkway or a run of boards laid over the alley."""
    cv = Canvas(w, h)
    if vertical:   # boards run across a horizontal alley (top to bottom)
        cv.r(0, 0, w, h, 'plum')
        x = 1
        while x < w - 1:
            bw = R.randrange(4, 7); c = R.choice(['brown', 'clay', 'brown', 'plum'])
            if R.random() < .1: x += bw; continue                                         # missing board
            cv.r(x, 1, min(bw - 1, w - 1 - x), h - 2, c); cv.r(x, 1, min(bw - 1, w - 1 - x), 1, 'tan' if c == 'clay' else 'clay')
            cv.p(x + 1, 3, 'ink'); cv.p(x + 1, h - 4, 'ink'); x += bw
        cv.r(0, 2, w, 2, 'plum'); cv.r(0, h - 4, w, 2, 'plum')                         # joists
    else:
        cv.r(0, 0, w, h, 'plum')
        y = 1
        while y < h - 1:
            bh = R.randrange(3, 5); c = R.choice(['brown', 'clay', 'brown'])
            if R.random() < .1: y += bh; continue
            cv.r(1, y, w - 2, min(bh - 1, h - 1 - y), c); cv.r(1, y, w - 2, 1, 'tan' if c == 'clay' else 'clay')
            cv.p(3, y + 1, 'ink'); cv.p(w - 4, y + 1, 'ink'); y += bh
        cv.r(2, 0, 2, h, 'plum'); cv.r(w - 4, 0, 2, h, 'plum')
    return cv.im


def lantern():
    cv = Canvas(9, 16)
    cv.r(0, 0, 9, 2, 'brown'); cv.r(4, 2, 1, 4, 'ink')
    cv.r(2, 6, 5, 8, 'ink'); cv.r(3, 7, 3, 6, 'orange'); cv.r(3, 8, 3, 3, 'yellow'); cv.p(4, 9, 'white'); cv.r(2, 14, 5, 1, 'ink')
    return cv.im


def build():
    world.STACK = .6
    img = world.build_warren3().convert('RGBA')
    mask = path_mask()
    R = random.Random(77)
    over = Image.new('RGBA', (W3, H3))
    holes = []        # where daylight gets through
    lamps = []
    cx, cy, rx, ry = SQUARE
    # roof the alleys over, piece by piece, leaving the odd gap
    for pi, (pts, w) in enumerate(PATHS):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); vert = abs(y1 - y0) > abs(x1 - x0)
            d = 0
            while d < L:
                seg = R.randrange(14, 26); t = (d + seg / 2) / L; d += seg
                px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                if py < 120: continue
                if ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 < 1.1: continue
                k = R.random()
                if k < .13: holes.append((px, py, w * .6)); continue
                if vert:
                    sw, sh = int(w + 10), seg + 2
                    sp = planks(sw, sh, False, R) if k < .7 else tarp(sw, sh, R)
                else:
                    sw, sh = seg + 2, int(w + 10)
                    sp = planks(sw, sh, True, R) if k < .7 else tarp(sw, sh, R)
                over.alpha_composite(sp, (int(px - sw / 2), int(py - sh / 2 - 6)))
            for i in range(max(1, int(L / 60))):
                t = R.random(); px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                if py < 110 or ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 < 1.4: continue
                side = R.choice((-1, 1))
                lx, ly = (px + side * (w / 2 + 2), py - 14) if vert else (px, py - w / 2 - 10)
                lamps.append((lx + 4, ly + 10, R.uniform(30, 46)))
    # light map: dim blue ambient, bright at the entrance from the road
    yy, xx = np.mgrid[0:H3, 0:W3].astype(float)
    amb = np.array([.17, .18, .28])
    day = np.clip(1 - (yy - 70) / 110, 0, 1)[..., None]
    light = amb * (1 - day) + np.array([1.0, 1.0, 1.0]) * day
    def pool(x, y, r, c, s):
        d = np.sqrt((xx - x) ** 2 + ((yy - y) * 1.25) ** 2)
        f = np.clip(1 - d / r, 0, 1) ** 1.6
        return f[..., None] * np.array(c) * s
    light += pool(cx, cy - 4, 105, [1.0, .6, .28], 1.35)                                 # the fire in the square
    light += pool(cx, cy - 10, 70, [.75, .8, .9], .45)                                    # grey daylight down the hole above it
    for (x, y, r) in holes: light += pool(x, y + 4, r + 10, [.6, .66, .75], .55)
    for (x, y, r) in lamps: light += pool(x, y + 8, r, [1.0, .66, .34], 1.05)
    light = np.clip(light, 0, 1.35)
    # covers sit above the alleys: composite them first, then light everything (covers get a bit less light)
    over_a = np.array(over)[..., 3:4] / 255.
    base = np.array(img).astype(float)
    base[..., :3] = base[..., :3] * (1 - over_a) + np.array(over)[..., :3] * over_a
    lit = base[..., :3] * (light * (1 - over_a * .45))
    out = Image.fromarray(np.clip(lit, 0, 255).astype('uint8')).convert('RGBA')
    # lanterns and the flame drawn unlit on top, with a soft glow
    glow = Image.new('RGBA', (W3, H3))
    for (x, y, r) in lamps:
        out.alpha_composite(lantern(), (int(x - 4), int(y - 10)))
    g = np.zeros((H3, W3))
    for (x, y, r) in lamps + [(cx, cy - 2, 40)]:
        d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2); g += np.clip(1 - d / 12, 0, 1) ** 2 * .5
    a = np.array(out).astype(float)
    a[..., :3] += g[..., None] * np.array([255, 170, 80])
    out = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    return out


if __name__ == '__main__':
    img = build(); img.save(HERE + '/map_warren_dark.png')
    img.crop((300, 200, 540, 350)).resize((960, 600), Image.NEAREST).save(HERE + '/map_warren_dark_close.png')
    img.crop((480, 140, 720, 290)).resize((960, 600), Image.NEAREST).save(HERE + '/map_warren_dark_close2.png')
    img.crop((330, 20, 570, 170)).resize((960, 600), Image.NEAREST).save(HERE + '/map_warren_dark_entry.png')
    print('ok')
