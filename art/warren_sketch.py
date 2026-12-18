"""The Warren as the game uses it: Mr.Salmi's painted sketch (art/source/warren_sketch.png),
used at full size, with each mentor's quarter lit in its own colour and marked with a banner.

build() returns (ground, light map, walk mask) for export_godot.py. The walk mask is traced by
hand from the picture (see POLYS); docs/map-layout.md lists the quarters.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from art import C

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'source', 'warren_sketch.png')
W, H = 1536, 1024

# ---------------- where Bram can walk ----------------
POLYS = {
    'gate':        [(805, 42), (855, 42), (858, 98), (872, 108), (875, 228), (785, 230), (788, 108), (802, 98)],
    'west_road':   [(790, 200), (700, 204), (560, 212), (505, 215), (505, 248), (640, 245), (790, 242)],
    'hob_yard':    [(172, 215), (300, 210), (420, 212), (512, 214), (520, 300), (520, 378), (445, 378), (440, 345), (420, 330),
                    (300, 305), (230, 302), (170, 285)],
    'hob_link':    [(505, 245), (650, 245), (652, 325), (606, 330), (606, 412), (572, 412), (570, 330), (505, 305)],
    'market':      [(572, 405), (600, 430), (700, 440), (760, 395), (940, 395), (990, 470), (1040, 472), (1040, 560),
                    (665, 565), (612, 470), (572, 468)],
    'south_road':  [(560, 558), (1150, 560), (1150, 604), (960, 604), (650, 602), (560, 606)],
    'sw_road':     [(560, 558), (655, 560), (600, 612), (552, 650), (522, 692), (470, 692), (470, 655), (520, 630)],
    'wren_street': [(200, 656), (512, 654), (520, 692), (200, 694)],
    'wren_stairs': [(448, 688), (492, 688), (494, 770), (448, 770)],
    'lower_street': [(165, 765), (495, 765), (495, 800), (165, 802)],
    'sim_stairs':  [(210, 796), (262, 796), (268, 906), (205, 906)],
    'sim_landing': [(205, 900), (285, 900), (292, 935), (330, 945), (400, 950), (420, 975), (300, 982), (215, 980)],
    'east_road':   [(865, 205), (1112, 205), (1115, 248), (865, 248)],
    'yard_stairs': [(1110, 140), (1150, 140), (1152, 248), (1108, 248)],
    'tower_yard':  [(1145, 145), (1420, 150), (1420, 212), (1145, 215)],
    'east_lane':   [(1070, 245), (1125, 245), (1122, 352), (1150, 356), (1150, 640), (1100, 640), (1098, 380), (1078, 355)],
    'east_pier':   [(1430, 458), (1536, 458), (1536, 488), (1430, 488)],
    'east_plaza':  [(960, 598), (1150, 600), (1200, 640), (1460, 642), (1470, 692), (1300, 698), (1205, 692), (1100, 665),
                    (1000, 662), (960, 650)],
    'down_south':  [(900, 600), (1000, 600), (1000, 660), (985, 720), (960, 790), (950, 840), (870, 845), (820, 840),
                    (860, 760), (880, 690)],
    'deck_link':   [(780, 815), (880, 800), (905, 868), (780, 872)],
    'deck':        [(580, 822), (800, 818), (805, 870), (580, 872)],
    'boardwalk':   [(740, 868), (1260, 870), (1260, 925), (1100, 926), (905, 915), (905, 958), (740, 958)],
    'docks':       [(1250, 862), (1480, 862), (1480, 940), (1250, 940)],
    'upper_pier':  [(1300, 690), (1440, 690), (1440, 700), (1536, 700), (1536, 742), (1440, 742), (1440, 712), (1300, 712)],
}
LINES = {  # (centre line, width)
    'east_walk': ([(1148, 405), (1200, 415), (1300, 440), (1440, 474)], 28),
    'diag_walk': ([(1200, 668), (1240, 770), (1292, 866)], 52),
}
BLOCKS = {  # stalls and tables standing on the open ground: (x0, y0, x1, y1)
    'blue_stall': (598, 340, 692, 432), 'stall2': (680, 400, 762, 458), 'red_stall': (795, 330, 928, 402),
    'cream_tents': (920, 362, 1125, 482), 'fire': (828, 418, 892, 462), 'blue_s_stall': (735, 468, 862, 560),
    'red_se_stall': (925, 482, 1062, 565), 'wren_table': (295, 605, 352, 664),
}


def walk_mask():
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for p in POLYS.values(): d.polygon(p, fill=255)
    for pts, w in LINES.values():
        d.line(pts, fill=255, width=w, joint='curve')
        for (x, y) in pts: d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)
    for b in BLOCKS.values(): d.rectangle(b, fill=0)
    d.line([(300, 292), (432, 342)], fill=0, width=26)        # the big pipe lying in Hob's yard
    return im


# ---------------- the quarters ----------------
# Each quarter is tinted in its own colour (tint: centre, radius, colour, strength), with a brighter
# glow at its heart (glows) and a banner where you walk in. Nell's corner is darkened instead.
QUARTERS = {
    'hob':   {'tint': ((340, 245), 175, (1.0, 0.55, 0.20), 0.70), 'glows': [((372, 192), 46, 0.45), ((455, 125), 30, 0.35)],
              'banner': ((519, 212), 'rust', 'orange', 'gear')},
    'mags':  {'tint': ((860, 450), 150, (1.0, 0.72, 0.35), 0.50), 'glows': [((860, 440), 42, 0.55)],
              'banner': ((766, 398), 'plum', 'purple', 'key')},
    'wren':  {'tint': ((330, 630), 150, (0.40, 1.0, 0.55), 0.70), 'glows': [((325, 612), 40, 0.45)],
              'banner': ((466, 655), 'forest', 'green', 'quill')},
    'sim':   {'tint': ((285, 870), 140, (0.35, 0.62, 1.0), 0.75), 'glows': [((336, 862), 38, 0.40)],
              'banner': ((273, 797), 'navy', 'blue', 'rat')},
    'brack': {'tint': ((830, 135), 125, (1.0, 0.30, 0.20), 0.65), 'glows': [((772, 94), 26, 0.70), ((866, 94), 26, 0.70)],
              'banner': ((787, 112), 'wine', 'red', 'swords')},
}
NELL_DARK = ((600, 846), 85, 0.55)       # Quiet Nell's spot under the deck stays dark

EMBLEMS = {
    'gear':   ["..#.#..", ".#####.", "###.###", "##...##", "###.###", ".#####.", "..#.#.."],
    'key':    ["..###..", ".#...#.", ".#...#.", "..###..", "...#...", "...##..", "...##.."],
    'quill':  [".....##", "....###", "...###.", "..###..", ".###...", ".#.....", "#......"],
    'rat':    ["...#.#.", "..####.", ".######", "######.", "#####..", "#..#.#.", "##....."],
    'swords': ["#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#"],
}


def _falloff(cx, cy, r):
    yy, xx = np.mgrid[0:H, 0:W]
    d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / float(r * r)
    return np.exp(-2.2 * d2)


def banner(dark, light, emblem):
    """A cloth banner on a post with a crossbar: 18x46, feet at the bottom middle."""
    bw, bh = 18, 46
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); px = im.load()
    wood, wood_d, edge = C['brown'], C['ink'], C['night']
    for y in range(4, bh): px[8, y] = wood; px[9, y] = wood_d        # post
    for x in range(1, 17): px[x, 3] = wood; px[x, 4] = wood_d        # crossbar
    px[8, 2] = C['gold']; px[9, 2] = C['gold']                       # finial
    cd, cl = np.array(C[dark][:3]), np.array(C[light][:3])
    for y in range(5, 31):                                           # the cloth, swallowtail at the foot
        for x in range(2, 16):
            if y >= 27 and abs(x - 8.5) < (y - 26) * 1.6: continue
            t = 1.0 - (x - 2) / 13.0
            fold = 0.08 * np.sin((x - 2) * 1.3)
            c = cd + (cl - cd) * min(1, max(0, 0.25 + 0.6 * t + fold))
            if x in (2, 15) or y == 5: c = cd * 0.7
            px[x, y] = tuple(int(v) for v in c) + (255,)
    for r, row in enumerate(EMBLEMS[emblem]):                         # the emblem in pale gold
        for c_, ch in enumerate(row):
            if ch == '#': px[5 + c_, 11 + r] = C['yellow'] if c_ < 4 else C['gold']
    a = np.asarray(im).copy()                                         # dark outline round the cloth
    alpha = a[..., 3] > 0
    grow = np.zeros_like(alpha)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        grow |= np.roll(np.roll(alpha, dy, 0), dx, 1)
    ring = grow & ~alpha
    a[ring] = edge
    return Image.fromarray(a)


def ground_image():
    img = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32) / 255.0
    for q in QUARTERS.values():
        (cx, cy), r, col, s = q['tint']
        f = (_falloff(cx, cy, r) * s)[..., None]
        mult = 1.0 + f * (np.array(col, np.float32) * 1.5 - 0.75)
        img = img * mult
        for (gx, gy), gr, gs in q['glows']:                            # screen-blend glow at the heart
            g = (_falloff(gx, gy, gr) * gs)[..., None] * np.array(col, np.float32)
            img = 1.0 - (1.0 - np.clip(img, 0, 1)) * (1.0 - g)
    (cx, cy), r, s = NELL_DARK
    img = img * (1.0 - _falloff(cx, cy, r) * s)[..., None]
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    for q in QUARTERS.values():
        (bx, by), dark, light, emb = q['banner']
        b = banner(dark, light, emb)
        out.alpha_composite(b, (bx - b.width // 2, by - b.height))
    return out.convert('RGB')


def light_map(ground):
    """How lit each spot is, so people take on the light of where they stand.
    explore.gd multiplies the stored value by 1.35, so 1/1.35 leaves a sprite unchanged."""
    a = np.asarray(ground.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255.0
    lum = a @ np.array([0.3, 0.59, 0.11], np.float32)
    ref = np.percentile(lum[np.asarray(walk_mask()) > 127], 96)
    level = np.clip(0.28 + 0.9 * lum / ref, 0.3, 1.25)
    hue = a / np.maximum(a.mean(axis=2, keepdims=True), 1e-3)
    tint = level[..., None] * (0.7 + 0.3 * np.clip(hue, 0.4, 1.8))
    return Image.fromarray((np.clip(tint / 1.35, 0, 1) * 255).astype(np.uint8))


def build():
    g = ground_image()
    return g, light_map(g), walk_mask()


if __name__ == '__main__':
    g, l, w = build()
    g.save('/tmp/warren_ground.png'); l.save('/tmp/warren_light.png'); w.save('/tmp/warren_walk.png')
