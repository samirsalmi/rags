"""The Warren, second build: curved terraces, houses built into the walls, joined rows.

    python build2.py  -> warren2.png (lit), warren2_unlit.png
"""
import os, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import kit, newkit, terrain2
from terrain2 import W, H, LH, STAIRS, WALL_MUL

REPO = '/home/claude/samirsalmi/rags'
R = random.Random(21)
S = newkit.S
OLD = {'props': 46 / 203, 'clutter': 46 / 205, 'rocks_trees': 46 / 164, 'watchtower': 0.2, 'wren_dome_workshop': 0.22,
       'hob_sewer_pipes': 0.2, 'gate_walls': 0.19, 'fences': 0.16, 'water_docks': 0.22, 'overview_reference': 0.62}
NOGLOW = {'clutter', 'rocks_trees', 'fences', 'water_docks', 'fillers', 'patches'}

_sp = {}
def sprite(sheet, i, mul=1.0, flip=False):
    k = (sheet, i, mul, flip)
    if k not in _sp:
        if sheet in OLD: im = kit.shrink(kit.piece(sheet, i), OLD[sheet] * mul)
        else:
            im = newkit.shrink(newkit.sheet(sheet, 3000)[i], S * mul)
            if sheet == 'terrace_houses':           # cellar wall the same stone as the retaining walls
                a = np.array(im).astype(np.float32); b = round(147 * S * mul)
                a[-b:, :, :3] *= np.array([0.74, 0.69, 0.74], np.float32)
                im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        _sp[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _sp[k]

ITEMS = []      # dicts: im, x, y, feet, name, order
KEEP_OUT = []   # boxes where nothing small is scattered (buildings, stairs, roads in use)
def put(sheet, i, cx, fy, name='', mul=1.0, flip=False, box=True, left=None):
    im = sprite(sheet, i, mul, flip)
    x = int(left) if left is not None else int(cx - im.width / 2)
    if not name and sheet in NOGLOW: name = 'noglow'
    ITEMS.append(dict(im=im, x=x, y=int(fy - im.height), feet=fy, name=name, order=len(ITEMS)))
    if box: KEEP_OUT.append((x - 4, x + im.width + 4, fy - im.height * 0.6, fy + 8))
    return im


def row(x0, feet, pieces, name='house'):
    """Houses side by side, each one's straight side against the next. Pieces: (sheet, i[, flip])."""
    x = x0
    for p in pieces:
        sheet, i = p[0], p[1]
        flip = len(p) > 2 and p[2]
        im = sprite(sheet, i, 1.0, flip)
        put(sheet, i, 0, feet, name, flip=flip, left=x)
        x += im.width - 1
    return x


def terrace(x0, edge_y, pieces):
    """Houses standing on the upper level with their cellar wall in place of the retaining wall."""
    x = x0
    for p in pieces:
        i = p if isinstance(p, int) else p[0]
        flip = not isinstance(p, int) and p[1]
        im = sprite('terrace_houses', i, WALL_MUL, flip)
        put('terrace_houses', i, 0, edge_y + LH + 1, 'house', mul=WALL_MUL, flip=flip, left=x)
        x += im.width - 1
    return x


# shorthand for old props
CRATE, FCRATE, BARREL, WBARREL, SACKS, BENCH, POST_OFF, POST = [('props', i) for i in range(5, 13)]
def p(t, cx, fy, name='', **k): return put(t[0], t[1], cx, fy, name, **k)
R1, R2 = 'rows', 'rows2'
LEAN_R, LEAN_L = (R1, 7), (R1, 8)       # lean-to on the right side of a house / on the left side


def layout():
    # ------------------------------------------------------------------ forest and the walls round the outside
    oak, pine, oak2 = ('rocks_trees', 11), ('rocks_trees', 13), ('rocks_trees', 15)
    x = -10
    while x < 1270:
        if not (735 < x < 925):
            put(*R.choice([oak, pine, oak2, oak]), x + R.randint(-8, 8), R.randint(44, 80), mul=R.uniform(1.25, 1.6), flip=R.random() < .5, box=False)
        x += R.randint(36, 56)
    for y in range(110, 806, 44):
        put(*R.choice([oak, pine, oak2]), R.randint(-4, 24), y + R.randint(-6, 6), mul=R.uniform(1.2, 1.5), flip=R.random() < .5, box=False)
    for y in range(40, 300, 56): put(*R.choice([pine, oak]), R.randint(34, 70), y, mul=1.3, box=False)
    put('rocks_trees', 2, 70, 880, mul=1.3, box=False); put('rocks_trees', 4, 136, 950, mul=1.2, box=False)
    put('rocks_trees', 9, 56, 1004, mul=1.3, box=False); put(*pine, 30, 836, mul=1.4, box=False)
    put(*oak2, 118, 860, mul=1.3, box=False); put(*pine, 150, 1000, mul=1.2, box=False)
    put('rocks_trees', 8, 470, 1012, box=False); put('rocks_trees', 6, 1470, 1016, box=False)

    put('gate_walls', 0, 830, 118, 'gate')
    wall = sprite('gate_walls', 2)
    for x in list(range(150, 660, wall.width - 12)) + list(range(1000, 1262, wall.width - 12)):
        put('gate_walls', 2, x, 96, box=False)
    put('gate_walls', 2, 700, 96, box=False)
    for fy in range(316, 808, 24): put('fences', 1, 50, fy, box=False)
    for fy in range(232, 400, 24): put('fences', 1, 1490, fy, box=False)
    put('watchtower', 0, 1430, 196, 'tower'); p(CRATE, 1372, 190); p(BARREL, 1390, 200); p(POST, 1300, 120, 'lantern')
    put('fillers', 10, 1470, 118, box=False)

    # ------------------------------------------------------------------ high ground: gate square, Brack, north road
    put('watchtower', 1, 976, 172, 'hut')                                              # Brack's guard hut
    row(1022, 172, [LEAN_L, (R1, 2), (R1, 1), LEAN_R])                                 # north road row
    row(528, 226, [(R1, 0), (R1, 1), (R2, 5), LEAN_R])                                 # row west of the gate square
    p(POST, 772, 176, 'lantern'); p(POST, 900, 176, 'lantern', flip=True); p(BARREL, 928, 176)
    p(POST, 1100, 250, 'lantern', flip=True); p(POST, 640, 276, 'lantern')

    # Hob's yard and scrap yard (north-west)
    put('hob_sewer_pipes', 0, 86, 268, 'outlet', mul=1.15)
    for px in range(150, 250, 50): put('hob_sewer_pipes', 1, px, 140, box=False)
    put('hob_sewer_pipes', 4, 160, 170, box=False)
    row(250, 222, [(R1, 3), (R1, 2, True)], 'workshop')
    put('hob_sewer_pipes', 5, 428, 220, 'furnace', mul=0.95)
    put('hob_sewer_pipes', 8, 486, 246, 'bench', mul=0.9)
    put('hob_sewer_pipes', 9, 196, 236, 'cart', mul=0.85)
    put('hob_sewer_pipes', 6, 200, 400, 'scrap'); put('hob_sewer_pipes', 6, 330, 440, 'scrap', mul=0.9, flip=True)
    put('fillers', 11, 150, 330); put('fillers', 9, 360, 352); put('fillers', 13, 270, 456)
    put('clutter', 4, 262, 350); p(WBARREL, 300, 312)
    p(POST, 236, 300, 'lantern')

    # ------------------------------------------------------------------ houses built into the walls
    terrace(800, 330, [1, 6, 3])                       # above the market, cellars open onto it
    terrace(1282, 396, [4, 7])                            # above the east road
    terrace(658, 746, [5, 7, 3])                  # the market's south bulge, cellars on the docks square

    # ------------------------------------------------------------------ the market round Mags's fire
    put('props', 1, 900, 476, 'fire')
    p(BENCH, 845, 506); p(BENCH, 958, 446); p(BENCH, 944, 512, flip=True)
    p(BARREL, 846, 384); p(CRATE, 870, 388); p(SACKS, 980, 386); p(WBARREL, 1046, 384); put('props', 2, 1000, 430, 'stall'); put('props', 3, 610, 430, 'stall', mul=0.9)
    put('props', 4, 796, 586, 'stall'); put('props', 3, 878, 590, 'stall'); put('props', 2, 1012, 584, 'stall')
    p(CRATE, 838, 598); p(FCRATE, 944, 592); p(BARREL, 1056, 590); p(SACKS, 962, 552)
    put('overview_reference', 31, 1120, 470, 'stall'); put('overview_reference', 37, 1160, 580, 'stall', mul=0.9)
    put('fillers', 3, 700, 470, 'stall'); put('fillers', 4, 1080, 640, 'stall')
    put('props', 3, 640, 656, 'stall'); put('props', 2, 720, 664, 'stall', flip=True); p(CRATE, 680, 670); p(SACKS, 600, 668)
    put('fillers', 10, 1130, 690); p(FCRATE, 1180, 692)
    for (x, y, f) in [(820, 430, False), (1000, 520, True), (760, 540, False), (676, 400, False), (1110, 660, True), (560, 470, True)]:
        p(POST, x, y, 'lantern', flip=f)

    # ------------------------------------------------------------------ Wren's street (west)
    put('wren_dome_workshop', 0, 118, 586, 'dome')
    put('wren_dome_workshop', 1, 268, 586, 'wren')
    put('wren_dome_workshop', 2, 366, 540, 'green', box=False)
    row(356, 586, [(R2, 3), (R2, 1), (R1, 1), LEAN_R])
    put('fillers', 6, 250, 488, box=False); put('fillers', 10, 420, 470); put('fillers', 5, 480, 500, box=False)
    p(POST, 520, 640, 'lantern'); p(POST, 200, 646, 'lantern', flip=True)

    # ------------------------------------------------------------------ east road and the east houses
    row(1145, 650, [(R1, 0), (R1, 1), (R2, 0), (R1, 6), (R1, 4)])
    put('fillers', 6, 1250, 510, box=False); put('fillers', 9, 1180, 534); put('fillers', 15, 1470, 600, box=False)
    p(POST, 1320, 476, 'lantern'); p(POST, 1462, 470, 'lantern', flip=True)
    for fx in range(1482, 1540, 26):
        put('fences', 7, fx, 472, mul=0.6, box=False); put('fences', 7, fx, 524, mul=0.6, box=False)

    # ------------------------------------------------------------------ south road and Nell's dark nook
    row(178, 766, [LEAN_L, (R1, 0), (R1, 1), (R1, 2), LEAN_R])
    put('fillers', 12, 150, 802); put('fillers', 11, 104, 744); put('fillers', 5, 120, 790, box=False)
    p(BARREL, 610, 780); p(POST, 640, 806, 'lantern')

    # ------------------------------------------------------------------ Sim's sewer
    put('hob_sewer_pipes', 0, 400, 904, 'outlet', mul=1.05)
    put('clutter', 8, 200, 934); p(BARREL, 284, 862); put('clutter', 2, 270, 940, box=False)
    put('water_docks', 20, 520, 960, mul=0.9, box=False)
    p(POST, 290, 832, 'lantern', flip=True)

    # ------------------------------------------------------------------ docks square, east lower, boardwalk
    row(1030, 772, [LEAN_L, (R2, 5), (R1, 1, True), LEAN_R])
    p(CRATE, 860, 812); p(FCRATE, 884, 826); p(BARREL, 1070, 820); put('clutter', 2, 1030, 832, box=False)
    put('fillers', 7, 1100, 960)
    put('water_docks', 11, 1430, 900, 'crane', mul=1.1)
    for cx, cy in [(1360, 840), (1386, 852), (1330, 896)]: p(CRATE, cx, cy)
    p(BARREL, 1460, 820); put('clutter', 8, 1240, 944, box=False); put('clutter', 2, 1100, 944, box=False)
    put('water_docks', 20, 1070, 1008, box=False); put('water_docks', 21, 1290, 1014, flip=True, box=False)
    put('water_docks', 20, 800, 1000, box=False, flip=True)
    for mx in (936, 980, 1166, 1210): put('water_docks', 18, mx, 1032, box=False)
    p(POST, 1010, 832, 'lantern'); p(POST, 1300, 808, 'lantern', flip=True); p(POST, 760, 950, 'lantern')
    p(POST, 1200, 800, 'lantern')


def blend(base, E, M, face, cap, stair_boxes):
    """Ground patches, ivy and weeds along every join, drawn before the buildings."""
    img = Image.fromarray(base).convert('RGBA')
    pt = [newkit.shrink(q, 0.2) for q in newkit.sheet('patches', 2000, close=14)]
    def free(x, y, pad=0):
        return not any(a - pad < x < b + pad and c - pad < y < d + pad for a, b, c, d in stair_boxes)
    def patch(i, x, y):
        q = pt[i]; img.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2)))
    # under every house row: a strip of dirt so walls meet the ground
    for it in ITEMS:
        if it['name'] in ('house', 'workshop', 'hut', 'dome', 'wren'):
            for k in range(max(1, it['im'].width // 50)):
                patch(R.choice([0, 1, 2, 3]), it['x'] + 20 + k * 46 + R.randint(-6, 6), it['feet'] - 2)
    # at the foot of every wall: dirt and moss, now and then
    bottoms = face & ~np.roll(face, -1, 0)
    ys, xs = np.nonzero(bottoms)
    order = np.argsort(xs)
    last = -99
    for j in order:
        x, y = xs[j], ys[j]
        if x - last < 55 or not free(x, y, 20): continue
        if y + 8 >= H or E[y + 8, x] <= 0 or M[y + 8, x] in ('planks', 'broken'): continue
        last = x + R.randint(0, 40)
        if R.random() < 0.6: patch(R.choice([0, 3, 4, 5, 6, 7]), x, y + 6)
    # puddles, worn paths and loose cobbles on the streets
    for (i, x, y) in [(10, 640, 784), (11, 980, 830), (10, 1380, 760), (11, 300, 790), (10, 760, 640), (11, 1150, 440),
                      (12, 600, 292), (13, 360, 288), (12, 1150, 220), (8, 740, 250), (9, 1260, 244), (8, 470, 392),
                      (9, 640, 520), (14, 140, 760), (15, 380, 420), (8, 1100, 760), (9, 560, 690), (4, 1340, 140), (5, 1210, 290)]:
        if free(x, y, 10): patch(i, x, y)
    out = np.array(img.convert('RGB'))
    # ivy over the plain stretches of wall, weeds at their feet
    tops = cap & ~np.roll(cap, 1, 0)
    lab, k = ndimage.label(ndimage.binary_dilation(face, iterations=1))
    for sl in ndimage.find_objects(lab):
        x0, x1 = sl[1].start, sl[1].stop
        if x1 - x0 < 60: continue
        x = x0 + R.randint(10, 50)
        while x < x1 - 30:
            col = np.nonzero(face[sl[0], x])[0]
            if len(col) >= 20:
                y_top = sl[0].start + col[0]; y_bot = sl[0].start + col[-1]
                if y_bot + 8 >= H or E[y_bot + 8, x] <= 0: x += 60; continue
                blocked = any(it['x'] < x < it['x'] + it['im'].width and y_top - 20 < it['feet'] < y_bot + 40 and it['name'] == 'house' for it in ITEMS)
                side = [np.nonzero(face[sl[0], min(max(x + d, 0), W - 1)])[0] for d in (-28, 28)]
                straight = all(len(c) and abs(sl[0].start + c[0] - y_top) <= 2 for c in side)
                if free(x, y_top, 30) and not blocked and straight:
                    r = R.random()
                    if r < 0.35: put('fillers', R.choice([0, 1, 2]), x, y_top + 42, box=False)
                    elif r < 0.6: put('fillers', R.choice([14, 15]), x, y_bot + 8, box=False)
            x += R.randint(70, 140)
    return out


def edge_items_overlap_fix():
    pass


def people():
    sheet = Image.open(os.path.join(REPO, 'godot', 'assets', 'sprites', 'warren_people.png'))
    meta = json.load(open(os.path.join(REPO, 'godot', 'assets', 'sprites', 'warren_people.json')))
    CW, CH = meta['cell']
    def person(who, d='down', flip=False):
        row_ = meta['rows'].index(who); st, cnt = meta['frames'][who][d]
        fr = sheet.crop((st * CW, row_ * CH, (st + 1) * CW, (row_ + 1) * CH))
        return fr.transpose(Image.FLIP_LEFT_RIGHT) if flip else fr
    cast = [('mags', 'side', 860, 486, True), ('bram_hood', 'side', 946, 488, False), ('brack', 'down', 838, 196, False),
            ('hob', 'down', 400, 262, False), ('wren', 'down', 290, 620, False), ('sim', 'down', 240, 900, False),
            ('nell', 'side', 96, 784, True), ('woman', 'down', 1050, 680, False), ('boy', 'side', 760, 480, True),
            ('old_man', 'down', 1170, 516, False), ('merchant', 'down', 1074, 444, False), ('woman', 'up', 1060, 900, False),
            ('old_man', 'side', 400, 790, True), ('boy', 'down', 980, 820, False)]
    for who, d, cx, fy, fl in cast:
        im = person(who, d, fl)
        ITEMS.append(dict(im=im, x=int(cx - CW / 2), y=int(fy - CH + 2), feet=fy, name='person', order=len(ITEMS)))


def light_and_compose(base, E):
    img = Image.fromarray(base).convert('RGBA')
    shadow = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(shadow)
    for it in ITEMS:
        if it['name'] in ('noglow',) and it['im'].height < 30: continue
        a = np.array(it['im'])[..., 3] > 0
        cols = np.nonzero(a[-10:].any(0))[0]
        if not len(cols): continue
        w = (cols[-1] - cols[0]) * 0.98; cx = it['x'] + (cols[0] + cols[-1]) / 2; fy = it['feet']
        sd.ellipse([cx - w / 2, fy - 5, cx + w / 2, fy + 4], fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(2.5))
    img.paste((8, 5, 4, 255), (0, 0), shadow)
    emissive = np.zeros((H, W), np.float32); green_em = np.zeros((H, W), bool)
    for it in sorted(ITEMS, key=lambda t: (t['feet'], t['order'])):
        im, x, y = it['im'], it['x'], it['y']
        cx0, cy0 = max(-x, 0), max(-y, 0)
        img.alpha_composite(im, (max(x, 0), max(y, 0)), (cx0, cy0))
        s = np.array(im).astype(np.int16)
        hot = (s[..., 3] > 0) & (s[..., 0] > 175) & (s[..., 0] - s[..., 2] > 80) & (s[..., 1] > 95)
        grn = (s[..., 3] > 0) & (s[..., 1] > 150) & (s[..., 1] - s[..., 0] > 50) & (s[..., 1] - s[..., 2] > 30)
        if it['name'] in ('person', 'noglow'): hot[:] = False; grn[:] = False
        ys, xs = np.nonzero(s[..., 3] > 0); ys, xs = ys + y, xs + x
        ok = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)
        emissive[ys[ok], xs[ok]] = 0; green_em[ys[ok], xs[ok]] = False
        for m, g in ((hot, False), (grn, True)):
            ys, xs = np.nonzero(m); ys, xs = ys + y, xs + x
            ok = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)
            emissive[ys[ok], xs[ok]] = 1.0
            if g: green_em[ys[ok], xs[ok]] = True
    day = img.convert('RGB')
    lights = []
    for it in ITEMS:
        im, x, y, n = it['im'], it['x'], it['y'], it['name']
        if n == 'fire': lights.append((x + im.width / 2, it['feet'] - 14, 250, (1.0, 0.60, 0.28), 1.5))
        if n == 'lantern':
            a = np.array(im); hot = (a[..., 0] > 175) & (a[..., 0].astype(int) - a[..., 2] > 80)
            ys, xs = np.nonzero(hot)
            if len(xs): lights.append((x + xs.mean(), y + ys.mean(), 140, (1.0, 0.68, 0.36), 1.05))
        if n == 'furnace': lights.append((x + im.width * 0.5, y + im.height * 0.8, 100, (1.0, 0.5, 0.2), 0.9))
        if n == 'green': lights.append((x + im.width * 0.5, y + im.height * 0.7, 150, (0.35, 1.0, 0.45), 1.1))
        if n == 'wren': lights.append((x + im.width * 0.55, y + im.height * 0.7, 110, (0.35, 1.0, 0.45), 0.8))
        if n == 'gate':
            for tx in (0.29, 0.71): lights.append((x + im.width * tx, y + im.height * 0.45, 120, (1.0, 0.62, 0.30), 1.1))
        if n == 'stall': lights.append((x + im.width * 0.5, y + im.height * 0.45, 60, (1.0, 0.72, 0.40), 0.5))
    lab, k = ndimage.label(ndimage.binary_dilation(emissive > 0, iterations=2))
    for sl, n in zip(ndimage.find_objects(lab), ndimage.sum(emissive > 0, lab, range(1, k + 1))):
        if n < 6: continue
        cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
        lights.append((cx, cy + 6, 26 + 3.5 * math.sqrt(n), (1.0, 0.70, 0.40), 0.55))
    amb = np.array([0.36, 0.35, 0.47], np.float32)
    light = np.ones((H, W, 3), np.float32) * amb
    for lx, ly, r, c, s in lights:
        x0, x1 = int(max(0, lx - r)), int(min(W, lx + r)); y0, y1 = int(max(0, ly - r / 1.3)), int(min(H, ly + r / 1.3))
        if x0 >= x1 or y0 >= y1: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        f = np.clip(1 - np.sqrt((xx - lx) ** 2 + ((yy - ly) * 1.3) ** 2) / r, 0, 1) ** 1.8
        light[y0:y1, x0:x1] += f[..., None] * np.array(c, np.float32) * s
    nook = np.zeros((H, W), np.float32); nook[700:820, 40:180] = 1
    light *= 1 - 0.45 * ndimage.gaussian_filter(nook, 18)[..., None]
    light = np.where((E == 0)[..., None], light + np.array([0.04, 0.07, 0.10], np.float32), light)
    light = np.clip(light, 0, 1.35)
    global LAST_LIGHT; LAST_LIGHT = light.copy()
    rgb = np.array(day).astype(np.float32)
    em = emissive[..., None]
    lit = rgb * light * (1 - em) + rgb * em * 1.05
    lit += ndimage.gaussian_filter(emissive, 6)[..., None] * np.array([255, 150, 60]) * 0.5
    lit += ndimage.gaussian_filter(green_em.astype(np.float32), 6)[..., None] * np.array([80, 255, 110]) * 0.5
    return Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8)), day


def render():
    base, E, M, face, cap, stair_boxes = terrain2.build_ground()
    for b in stair_boxes: KEEP_OUT.append(b)
    layout()
    base = blend(base, E, M, face, cap, stair_boxes)
    people()
    return light_and_compose(base, E) + (E,)


if __name__ == '__main__':
    import time; t = time.time()
    lit, day, E = render()
    lit.save('warren2.png'); day.save('warren2_unlit.png')
    print('rendered', round(time.time() - t, 1), 's', len(ITEMS), 'sprites')
