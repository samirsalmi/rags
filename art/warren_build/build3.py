"""The Warren, third build: houses merged into rows, a real market square, props where people would put them.

    python build3.py  -> warren3.png (lit), warren3_unlit.png
"""
import os, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import kit, newkit, terrain2
from terrain2 import W, H, LH, STAIRS, WALL_MUL, match_stone, wall_y, wall_x
import build2
from build2 import light_and_compose

R = random.Random(8)
S = newkit.S
OLD = build2.OLD
NOGLOW = build2.NOGLOW
STONE_PIECES = {('hob_sewer_pipes', 0), ('gate_walls', 0), ('gate_walls', 2)}

_sp = {}
def sprite(sheet, i, mul=1.0, flip=False):
    k = (sheet, i, mul, flip)
    if k not in _sp:
        if sheet in OLD:
            im = kit.shrink(kit.piece(sheet, i), OLD[sheet] * mul)
            if (sheet, i) in STONE_PIECES: im = Image.fromarray(match_stone(np.array(im)))
        else:
            im = newkit.shrink(newkit.sheet(sheet, 3000)[i], S * mul)
            if sheet == 'terrace_houses':
                b = round(147 * S * mul)
                im = Image.fromarray(match_stone(np.array(im), slice(im.height - b, im.height)))
        _sp[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _sp[k]


def extent(im, rows):
    a = np.array(im)[..., 3] > 0
    cols = np.nonzero(a[rows].any(0))[0]
    return int(cols[0]), int(cols[-1])


ITEMS = []
def put(sheet, i, cx, fy, name='', mul=1.0, flip=False, left=None, z=0):
    im = sprite(sheet, i, mul, flip)
    x = int(left) if left is not None else int(cx - im.width / 2)
    if not name and sheet in NOGLOW: name = 'noglow'
    ITEMS.append(dict(im=im, x=x, y=int(fy - im.height), feet=fy + z, name=name, order=len(ITEMS)))
    return im


def row(x0, feet, pieces, name='house', overlap=3):
    """Houses merged into one block: each wall base pushed into the last one's by a few pixels; roofs may overlap."""
    x_wall = x0                                # where the previous house's wall ends
    first = True
    for p in pieces:
        sheet, i = p[0], p[1]
        flip = len(p) > 2 and p[2]
        mul = p[3] if len(p) > 3 else 1.0
        im = sprite(sheet, i, mul, flip)
        bl, br = extent(im, slice(im.height - 10, im.height))
        left = x_wall - bl - (0 if first else overlap)
        put(sheet, i, 0, feet, name, mul=mul, flip=flip, left=left)
        x_wall = left + br
        first = False
    return x_wall


def terrace(x0, edge_y, pieces, overlap=2):
    """Houses on the upper level, their ground-floor walls touching; the cellar walls merge into one."""
    x_wall, first = x0, True
    for p in pieces:
        i = p if isinstance(p, int) else p[0]
        flip = not isinstance(p, int) and p[1]
        im = sprite('terrace_houses', i, WALL_MUL, flip)
        b = round(147 * S * WALL_MUL)
        bl, br = extent(im, slice(im.height - b - 12, im.height - b - 2))
        left = x_wall - bl - (0 if first else overlap)
        put('terrace_houses', i, 0, edge_y + LH + 1, 'house', mul=WALL_MUL, flip=flip, left=left)
        x_wall = left + br
        first = False
    return x_wall


CRATE, FCRATE, BARREL, WBARREL, SACKS, BENCH, POST_OFF, POST = [('props', i) for i in range(5, 13)]
def p(t, cx, fy, name='', **k): return put(t[0], t[1], cx, fy, name, **k)
R1, R2 = 'rows', 'rows2'
LEAN_R, LEAN_L = (R1, 7), (R1, 8)


def stores(x, fy, side=1, kind=0):
    """A small heap of stores against a wall: barrel, crate and sacks touching, as people stack them."""
    sets = [[BARREL, CRATE], [CRATE, CRATE, BARREL], [SACKS, BARREL], [WBARREL, CRATE], [BARREL, BARREL, FCRATE]]
    for k, t in enumerate(sets[kind % len(sets)]):
        im = sprite(*t)
        p(t, x + side * k * (im.width - 6), fy + (k % 2) * 3)


def market_row(x0, feet, stalls, gap=0):
    """Stalls side by side, canopies touching, a crate between each pair."""
    x = x0
    for t in stalls:
        im = sprite(*t)
        put(t[0], t[1], 0, feet, 'stall', left=x, mul=t[2] if len(t) > 2 else 1.0)
        x += im.width - 4 + gap
    return x


def layout():
    # ------------------------------------------------------------------ forest and the outer walls, following the land
    oak, pine, oak2 = ('rocks_trees', 11), ('rocks_trees', 13), ('rocks_trees', 15)
    x = -10
    while x < 1500:
        if not (720 < x < 940):
            put(*R.choice([oak, pine, oak2, oak]), x + R.randint(-8, 8), int(wall_y(x)) - R.randint(14, 44),
                mul=R.uniform(1.25, 1.6), flip=R.random() < .5)
        x += R.randint(34, 52)
    for y in range(110, 806, 40):
        put(*R.choice([oak, pine, oak2]), int(wall_x(y)) - R.randint(24, 50), y + R.randint(-6, 6), mul=R.uniform(1.2, 1.5), flip=R.random() < .5)
    for y in range(40, 300, 52): put(*R.choice([pine, oak]), R.randint(34, 74), y, mul=1.3)
    put('rocks_trees', 2, 70, 880, mul=1.3); put('rocks_trees', 4, 136, 950, mul=1.2)
    put('rocks_trees', 9, 56, 1004, mul=1.3); put(*pine, 30, 836, mul=1.4)
    put(*oak2, 118, 860, mul=1.3); put(*pine, 150, 1000, mul=1.2)
    for (rx, ry, ri, m) in [(1500, 300, 6, 1.0), (1510, 620, 8, 1.0), (1500, 1000, 6, 1.0), (470, 1012, 8, 1.0), (560, 990, 6, 0.8)]:
        put('rocks_trees', ri, rx, ry, mul=m)

    put('gate_walls', 0, 830, 118, 'gate')
    wall = sprite('gate_walls', 2)
    for x0, x1 in ((130, 742), (918, 1262)):
        x = x0
        while x < x1:
            w = min(wall.width - 10, x1 - x)
            put('gate_walls', 2, 0, int(wall_y(x + w / 2)) + 6, left=x if x + wall.width < x1 + 30 else x1 - wall.width)
            x += wall.width - 10
    for fy in range(316, 808, 22): put('fences', 1, int(wall_x(fy)), fy)
    for fy in range(232, 396, 22): put('fences', 1, 1474 + int(8 * math.sin(fy / 40)), fy)

    # ------------------------------------------------------------------ watchtower yard
    put('watchtower', 0, 1430, 196, 'tower')
    stores(1360, 196, 1, 1); p(POST, 1300, 150, 'lantern')

    # ------------------------------------------------------------------ high ground: Brack's gate square and the north road
    end = row(938, 172, [('watchtower', 1), LEAN_L, (R1, 2), (R1, 1), (R2, 0), (R2, 3), (R2, 1), LEAN_R], 'house')
    row(528, 226, [(R1, 0), (R1, 1), (R2, 5), LEAN_R])
    stores(512, 228, -1, 0)
    p(POST, 772, 176, 'lantern'); p(POST, 900, 176, 'lantern', flip=True)

    # Hob's yard: workshop row, the furnace built onto its end, the bench against the furnace
    put('hob_sewer_pipes', 0, 86, 268, 'outlet', mul=1.15)
    for px in range(150, 250, 50): put('hob_sewer_pipes', 1, px, 140)
    put('hob_sewer_pipes', 4, 160, 170)
    e = row(250, 222, [LEAN_L, (R1, 3), (R1, 2, True)], 'workshop')
    fur = sprite('hob_sewer_pipes', 5, 0.95)
    put('hob_sewer_pipes', 5, 0, 222, 'furnace', mul=0.95, left=e - 14)
    put('hob_sewer_pipes', 8, 0, 248, 'bench', mul=0.9, left=e - 14 + fur.width - 18)
    put('hob_sewer_pipes', 9, 226, 250, 'cart', mul=0.85)
    # the scrap yard: heaps pushed up against its back fence, a path through the middle
    for fx in list(range(146, 250, 54)) + list(range(318, 404, 54)): put('fences', 0, fx, 322)
    put('hob_sewer_pipes', 6, 186, 404, 'scrap'); put('fillers', 11, 290, 400)
    put('hob_sewer_pipes', 6, 360, 432, 'scrap', mul=0.85, flip=True); put('fillers', 13, 170, 452)
    p(POST, 270, 318, 'lantern')

    # ------------------------------------------------------------------ houses built into the walls
    terrace(800, 330, [1, 6, 3])
    terrace(1282, 396, [4, 7])
    terrace(658, 746, [5, 7, 3])

    # ------------------------------------------------------------------ the market square round Mags's fire
    FX, FY = 930, 536
    put('props', 1, FX, FY, 'fire')
    p(BENCH, 846, FY + 26); p(BENCH, 956, FY - 28); p(BENCH, 946, FY + 34, flip=True); p(BENCH, 852, FY - 30, flip=True)
    # north side: one long line of stalls, canopies touching, facing the fire
    market_row(752, 458, [('props', 4), ('props', 2), ('props', 3), ('props', 4), ('props', 2)])
    # south side, facing the same square
    market_row(890, 652, [('props', 3), ('props', 2), ('props', 4)])
    # stores at the ends of each line of stalls
    stores(742, 466, -1, 1); stores(1130, 466, 1, 2); stores(880, 660, -1, 4); stores(1124, 660, 1, 0)
    # the corners of the square are lit
    for (x, y, f) in [(720, 450, False), (1170, 450, True), (860, 610, False), (1150, 614, True)]:
        p(POST, x, y, 'lantern', flip=f)
    # a cart parked where the east road comes in
    put('overview_reference', 37, 1196, 470, 'stall', mul=0.85)
    # by the west road down to Wren: a covered double stall and its crates
    put('overview_reference', 31, 640, 660, 'stall'); stores(574, 664, 1, 4)

    # ------------------------------------------------------------------ Wren's street: dome, workshop and houses in one block
    dome = sprite('wren_dome_workshop', 0)
    put('wren_dome_workshop', 0, 0, 586, 'dome', left=62)
    db = extent(dome, slice(int(dome.height * 0.62), int(dome.height * 0.66)))      # the tower's wall, not its steps
    ws = sprite('wren_dome_workshop', 1)
    wb = extent(ws, slice(int(ws.height * 0.55), int(ws.height * 0.6)))
    wl = 62 + db[1] - wb[0] - 6
    put('wren_dome_workshop', 1, 0, 588, 'wren', left=wl)
    put('wren_dome_workshop', 2, 0, 540, 'green', left=wl + wb[1] - 10)
    row(wl + wb[1] - 4, 586, [(R2, 3), (R2, 1), (R1, 1), LEAN_R])
    put('fillers', 6, 300, 492)
    p(POST, 520, 640, 'lantern'); p(POST, 200, 646, 'lantern', flip=True)

    # ------------------------------------------------------------------ east road and the east houses
    row(1145, 650, [(R1, 0), (R1, 1), (R2, 0), (R1, 6), (R1, 4)])
    put('fillers', 6, 1300, 520)
    p(POST, 1320, 470, 'lantern'); p(POST, 1446, 466, 'lantern', flip=True)
    for fx in range(1478, 1540, 24):
        put('fences', 7, fx, 470, mul=0.6); put('fences', 7, fx, 524, mul=0.6)

    # ------------------------------------------------------------------ south road and Nell's nook
    e = row(178, 766, [LEAN_L, (R1, 0), (R1, 1), (R1, 2), (R2, 5), LEAN_R])
    stores(e + 8, 770, 1, 0)
    put('fillers', 11, 108, 742); put('fillers', 12, 150, 800); put('fillers', 5, 104, 792)
    p(POST, 640, 806, 'lantern')

    # ------------------------------------------------------------------ Sim's sewer bank
    put('hob_sewer_pipes', 0, 400, 904, 'outlet', mul=1.05)
    put('clutter', 8, 214, 934); put('clutter', 2, 250, 940); p(BARREL, 280, 930)
    p(POST, 290, 852, 'lantern', flip=True)
    put('water_docks', 20, 290, 996, mul=0.9)

    # ------------------------------------------------------------------ docks: row against the wall, cargo by the crane, boats at the piers
    row(1030, 772, [LEAN_L, (R2, 5), (R1, 1, True), LEAN_R])
    p(BARREL, 1000, 790); p(CRATE, 980, 794)
    put('water_docks', 11, 1420, 900, 'crane', mul=1.1)
    for k, (cx, cy) in enumerate([(1340, 860), (1362, 860), (1351, 878), (1376, 880)]): p(CRATE, cx, cy)
    p(BARREL, 1320, 880); p(BARREL, 1306, 884)
    put('clutter', 2, 960, 920); put('clutter', 8, 1000, 930); put('fillers', 7, 1110, 940)
    for mx in (936, 980, 1166, 1210): put('water_docks', 18, mx, 1032)
    put('water_docks', 20, 958, 1040); put('water_docks', 21, 1188, 1036, flip=True); put('water_docks', 20, 728, 1030)
    for x in (640, 880, 1120, 1360): p(POST, x, 946, 'lantern', flip=x > 1000)
    p(POST, 1010, 832, 'lantern')


def blend(base, E, M, face, cap, stair_boxes):
    """Dirt under every house and at the foot of every stair; ivy on the longest walls; nothing random."""
    img = Image.fromarray(base).convert('RGBA')
    pt = [newkit.shrink(q, 0.2) for q in newkit.sheet('patches', 2000, close=14)]
    def patch(i, x, y):
        q = pt[i]; img.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2)))
    for it in ITEMS:
        if it['name'] in ('house', 'workshop', 'dome', 'wren'):
            n = max(1, it['im'].width // 46)
            for k in range(n):
                patch([0, 3, 1, 2][k % 4], it['x'] + (k + 0.5) * it['im'].width / n, it['feet'] - 3)
    for name, x0, ey in STAIRS:
        y = ey + LH + 38
        patch(6, x0 - 4, y); patch(3, x0 + 76, y)
    for (i, x, y) in [(10, 640, 790), (11, 1000, 830), (10, 1100, 760), (12, 590, 296), (13, 380, 288)]:
        patch(i, x, y)
    out = np.array(img.convert('RGB'))
    # ivy: once on each long plain run of wall, at a third of the way along
    lab, k = ndimage.label(ndimage.binary_dilation(face, iterations=1))
    for sl in ndimage.find_objects(lab):
        x0, x1 = sl[1].start, sl[1].stop
        if x1 - x0 < 160: continue
        for x in (x0 + (x1 - x0) // 3,):
            col = np.nonzero(face[sl[0], x])[0]
            if len(col) < 30: continue
            y_top = sl[0].start + col[0]
            near = any(sx - 50 < x < sx + 120 for _, sx, _ in STAIRS) or any(
                it['x'] - 30 < x < it['x'] + it['im'].width + 30 and abs(it['feet'] - (y_top + LH)) < 60 for it in ITEMS if it['name'] == 'house')
            if not near: put('fillers', 1, x, y_top + 46)
    return out


def people():
    REPO = build2.REPO
    sheet = Image.open(os.path.join(REPO, 'godot', 'assets', 'sprites', 'warren_people.png'))
    meta = json.load(open(os.path.join(REPO, 'godot', 'assets', 'sprites', 'warren_people.json')))
    CW, CH = meta['cell']
    def person(who, d='down', flip=False):
        r = meta['rows'].index(who); st, cnt = meta['frames'][who][d]
        fr = sheet.crop((st * CW, r * CH, (st + 1) * CW, (r + 1) * CH))
        return fr.transpose(Image.FLIP_LEFT_RIGHT) if flip else fr
    cast = [('mags', 'side', 898, 542, True), ('bram_hood', 'side', 964, 544, False), ('brack', 'down', 838, 200, False),
            ('hob', 'down', 470, 262, False), ('wren', 'down', 290, 622, False), ('sim', 'down', 240, 900, False),
            ('nell', 'side', 96, 784, True), ('woman', 'up', 880, 500, False), ('boy', 'down', 1000, 506, False),
            ('merchant', 'down', 1040, 690, False), ('old_man', 'down', 700, 600, False), ('woman', 'down', 1060, 900, False),
            ('old_man', 'side', 400, 792, True), ('boy', 'down', 990, 820, False)]
    for who, d, cx, fy, fl in cast:
        im = person(who, d, fl)
        ITEMS.append(dict(im=im, x=int(cx - CW / 2), y=int(fy - CH + 2), feet=fy, name='person', order=len(ITEMS)))


def render():
    base, E, M, face, cap, stair_boxes = terrain2.build_ground()
    layout()
    base = blend(base, E, M, face, cap, stair_boxes)
    people()
    build2.ITEMS = ITEMS
    return light_and_compose(base, E) + (E,)


if __name__ == '__main__':
    import time; t = time.time()
    lit, day, E = render()
    lit.save('warren3.png'); day.save('warren3_unlit.png')
    print('rendered', round(time.time() - t, 1), 's', len(ITEMS), 'sprites')
