"""The new Warren, built from the approved plan: island terraces, one winding road, districts.
    python build5.py -> warren5.png (lit), warren5_unlit.png
"""
import math, random
import numpy as np
from PIL import Image
from scipy import ndimage
import terrain4, build2, build3
from terrain4 import LH, W, H
build2.OLD['shacks'] = 0.2266
build3.terrain2 = terrain4
build3.STAIRS = terrain4.STAIRS
build3.wall_y, build3.wall_x = terrain4.wall_y, terrain4.wall_x
from build3 import put, row, terrace, market_row, stores, p, sprite, extent, ITEMS, CRATE, FCRATE, BARREL, WBARREL, SACKS, BENCH, POST_OFF, POST
R = random.Random(11)
R1, R2 = 'rows', 'rows2'
LEAN_R, LEAN_L = (R1, 7), (R1, 8)
GROUND = {}      # filled in by render(): E, M, face, cap, block
HOUSES = [(R1, 0), (R1, 1), (R1, 2), (R1, 3), (R1, 4), (R1, 5), (R1, 6), (R2, 3), (R2, 4), (R2, 5)]


def free(x0, x1, feet, depth=12):
    E, B = GROUND['E'], GROUND['block']
    if x0 < 2 or x1 >= W - 2 or feet - depth < 0 or feet + 3 >= H: return False
    y0, y1 = feet - depth, feet + 3
    sub = E[y0:y1, x0:x1]
    return bool((sub >= 2).all() and not B[y0:y1, x0:x1].any() and (sub == sub[0, 0]).all())


SOLID = ('house', 'workshop', 'dome', 'wren', 'tower', 'gate', 'stall', 'furnace', 'scrap', 'cart', 'outlet')


def crowded(x0, x1, top, feet, thresh=0.14):
    a = (x1 - x0) * (feet - top)
    for it in ITEMS:
        if it['name'] not in SOLID: continue
        ix = min(x1, it['x'] + it['im'].width) - max(x0, it['x'])
        iy = min(feet, it['feet']) - max(top, it['y'])
        if ix > 4 and iy > 4 and ix * iy / a > thresh: return True
    return False


def road_behind(x0, x1, feet, h):
    B = GROUND['block']
    return B[max(0, feet - int(h * 0.62)):feet - 14, x0:x1].mean() > 0.04 if feet - 14 > 0 else False


def runs(feet, xlo, xhi, minw=46):
    out = []; x = xlo; a = None
    while x < xhi:
        ok = free(x, x + 4, feet)
        if ok and a is None: a = x
        if not ok and a is not None:
            if x - a >= minw: out.append((a, x))
            a = None
        x += 3
    if a is not None and xhi - a >= minw: out.append((a, xhi))
    return out


CANDS = [(R1, i) for i in range(7)] + [(R2, 3), (R2, 4), (R2, 5), (R1, 2, True), (R1, 5, True), (R2, 4, True), (R1, 0, True)]
LEANS = [(R1, 7), (R1, 8)]
_widths = {}
def width(pc):
    if pc not in _widths:
        im = sprite(pc[0], pc[1], 1.0, len(pc) > 2 and pc[2]); bl, br = extent(im, slice(im.height - 10, im.height))
        _widths[pc] = (br - bl, bl, im.height)
    return _widths[pc]


def fill(feet, xlo, xhi, name='house', careful=True, seq=None):
    """Wall-to-wall rows: for each free run of ground choose houses so the run is filled to its end."""
    for a, b in runs(feet, xlo, xhi):
        x = a; first = True; last = None; guard = 0
        while b - x >= 44 and guard < 12:
            guard += 1; rem = b - x + (0 if first else 3)
            fits = [pc for pc in CANDS if width(pc)[0] <= rem]
            if rem < 80: fits += [pc for pc in LEANS if width(pc)[0] <= rem]
            good = [pc for pc in fits if -2 <= rem - width(pc)[0] <= 8 or rem - width(pc)[0] >= 46]
            pool = [pc for pc in (good or fits) if pc != last] or (good or fits)
            if not pool: break
            pc = R.choice(pool); w, bl, h = width(pc)
            left = (x - bl) if first else (x - bl - 3)
            if careful and (crowded(left + bl, left + bl + w, feet - h, feet) or road_behind(left + bl, left + bl + w, feet, h)):
                x += 40; first = True; continue
            put(pc[0], pc[1], 0, feet, name, left=left, flip=len(pc) > 2 and pc[2])
            x = left + bl + w; first = False; last = pc


def scatter(mask, n, kinds, mind=34, mul=(1.1, 1.4), seed=0, feetoff=0):
    r = random.Random(seed); pts = []; tries = 0
    ys, xs = np.nonzero(mask)
    while len(pts) < n and tries < n * 60:
        tries += 1; i = r.randrange(len(xs)); x, y = int(xs[i]), int(ys[i])
        if any((x - a) ** 2 + (y - b) ** 2 < mind ** 2 for a, b in pts): continue
        pts.append((x, y)); k = r.choice(kinds)
        put(k[0], k[1], x, y + feetoff, k[2] if len(k) > 2 else '', mul=r.uniform(*mul), flip=r.random() < .5)
    return pts


def layout():
    E, M, B = GROUND['E'], GROUND['M'], GROUND['block']
    oak, pine, oak2 = ('rocks_trees', 11), ('rocks_trees', 13), ('rocks_trees', 15)
    # ---------------------------------------------------------------- the wild: forest all round, rocks on the river bank
    town = terrain4.poly_mask(terrain4.TOWN)
    land = (E == 1) & ~town & (M == 'wild')
    land &= ~ndimage.binary_dilation(E == 0, iterations=26)
    land &= ~ndimage.binary_dilation(GROUND['face'] | GROUND['cap'], iterations=10)
    land[:, :8] = False
    scatter(land, 150, [oak, pine, oak2, oak, pine], mind=40, mul=(1.2, 1.6), seed=3)
    scatter(land, 14, [('rocks_trees', 2), ('rocks_trees', 4), ('rocks_trees', 6), ('rocks_trees', 8), ('rocks_trees', 9)], mind=70, mul=(1.0, 1.4), seed=5)
    bush = [('rocks_trees', 10), ('rocks_trees', 12), ('rocks_trees', 14), ('rocks_trees', 16)]
    scatter(land, 40, bush, mind=30, mul=(0.9, 1.2), seed=6)
    # gullies between terraces: rock, scrub, a few trees clinging on
    gul = (E == 1) & town & (M == 'dark')
    gul &= ~ndimage.binary_dilation(GROUND['face'] | GROUND['cap'], iterations=12)
    gul &= ~ndimage.binary_dilation(B, iterations=14)
    gul &= ~ndimage.binary_dilation(E >= 2, iterations=4) | (E >= 2)
    gul[900:] = False; gul[:150] = False
    scatter(gul, 22, bush + [('rocks_trees', 2), ('rocks_trees', 6)], mind=46, mul=(0.9, 1.2), seed=7)
    scatter(gul, 6, [pine, oak2], mind=80, mul=(1.1, 1.4), seed=8)
    # shacks clinging to the gullies: lean-to hovels on the slope
    scatter(gul, 7, [('shacks', 0), ('shacks', 1)], mind=100, mul=(0.62, 0.8), seed=9)

    # ---------------------------------------------------------------- 1. Gate Quarter: palisade, gate, Brack
    put('gate_walls', 0, 742, 112, 'gate')
    wall = sprite('gate_walls', 2)
    for x0, x1 in ((530, 692), (790, 940)):
        x = x0
        while x < x1:
            put('gate_walls', 2, 0, 92, left=min(x, x1 - wall.width)); x += wall.width - 10
    row(548, 172, [(R1, 1), (R2, 3), LEAN_R]); row(808, 172, [LEAN_L, (R1, 4)])
    row(552, 262, [(R1, 1), (R2, 5)]); row(848, 262, [(R2, 5, True)])
    for (x, f) in ((690, False), (800, True)): p(POST, x, 130, 'lantern', flip=f)
    terrace(560, 300, [5, 7, 1]) if False else None
    stores(560, 218, 1, 0); stores(880, 224, -1, 3)
    # ---------------------------------------------------------------- watchtower
    put('watchtower', 0, 1062, 208, 'tower'); stores(1150, 150, 1, 1); p(POST, 1170, 190, 'lantern', flip=True)

    # ---------------------------------------------------------------- 2. Tinkers' Knoll: Hob's workshop, furnace, scrap yard
    e = row(150, 230, [LEAN_L, (R1, 3), (R1, 2, True)], 'workshop')
    fur = sprite('hob_sewer_pipes', 5, 0.95)
    put('hob_sewer_pipes', 5, 0, 234, 'furnace', mul=0.95, left=e - 12)
    put('hob_sewer_pipes', 8, 0, 236, 'bench', mul=0.9, left=e - 12 + fur.width - 18)
    pass
    put('hob_sewer_pipes', 6, 190, 340, 'scrap'); put('fillers', 11, 360, 340); put('hob_sewer_pipes', 9, 400, 312, 'cart', mul=0.85)
    put('fillers', 13, 240, 352)
    for fx in range(230, 440, 54): put('fences', 0, fx, 366)
    p(POST, 290, 300, 'lantern')

    # ---------------------------------------------------------------- 3. Market: stalls round Mags's fire, houses on the east bank
    put('props', 1, 740, 500, 'fire')
    p(BENCH, 690, 524); p(BENCH, 794, 474); p(BENCH, 786, 532, flip=True); p(BENCH, 696, 472, flip=True)
    market_row(630, 410, [('props', 4), ('props', 2)]); stores(612, 418, -1, 1)
    market_row(850, 398, [('props', 3), ('props', 4)]); stores(960, 404, 1, 2)
    market_row(850, 582, [('props', 2), ('props', 3)]); stores(836, 590, -1, 4)
    for (x, y, f) in [(660, 396, False), (840, 396, True), (780, 600, False), (900, 520, True)]:
        p(POST, x, y, 'lantern', flip=f)
    put('overview_reference', 37, 940, 520, 'stall', mul=0.85)
    terrace(722, 646, [5, 7, 1]); terrace(888, 646, [3, 7])

    # ---------------------------------------------------------------- 4. Ink Lane: Wren's dome and workshop, neighbours
    dome = sprite('wren_dome_workshop', 0)
    put('wren_dome_workshop', 0, 0, 514, 'dome', left=128)
    db = extent(dome, slice(int(dome.height * 0.62), int(dome.height * 0.66)))
    ws = sprite('wren_dome_workshop', 1)
    wb = extent(ws, slice(int(ws.height * 0.55), int(ws.height * 0.6)))
    wl = 368 - wb[0]
    put('wren_dome_workshop', 1, 0, 516, 'wren', left=wl)
    put('wren_dome_workshop', 2, 0, 468, 'green', left=wl + wb[1] - 10)
    terrace(150, 640, [1, 3, 5]); terrace(420, 640, [2, 7])
    terrace(230, 645, [1, 3]) if False else None
    p(POST, 260, 560, 'lantern'); p(POST, 440, 560, 'lantern', flip=True)
    stores(160, 560, 1, 3); put('fillers', 6, 330, 470)

    # ---------------------------------------------------------------- 5. East Shelf: rows facing East Street
    row(1004, 548, [(R2, 3)]); row(1176, 548, [(R1, 2)])
    put('overview_reference', 37, 1000, 460, 'stall', mul=0.85)
    p(POST, 1060, 470, 'lantern'); stores(1230, 470, -1, 0)

    # ---------------------------------------------------------------- 6. Lower Street and Nell's alley
    row(316, 796, [(R1, 1), (R2, 5), (R1, 1)])
    put('fillers', 11, 214, 740); put('fillers', 5, 252, 780); put('clutter', 6, 300, 752)
    p(POST, 560, 720, 'lantern'); p(POST, 300, 718, 'lantern', flip=True)

    # Sim's sewer outlet, below the street
    put('hob_sewer_pipes', 0, 250, 888, 'outlet', mul=1.05)
    put('clutter', 8, 214, 872); put('clutter', 2, 290, 860); p(BARREL, 300, 896)

    # ---------------------------------------------------------------- 7. Rag Camp: shacks and tarps on the mud flats
    put('shacks', 0, 480, 862, 'house', mul=0.8); put('shacks', 1, 548, 886, 'house', mul=0.72); put('shacks', 0, 640, 856, 'house', mul=0.74)
    put('shacks', 1, 720, 880, 'house', mul=0.78); put('shacks', 0, 804, 868, 'house', mul=0.7)
    put('props', 1, 600, 908, 'fire', mul=0.7); put('fillers', 3, 520, 920); put('fillers', 4, 700, 916)
    put('fillers', 10, 780, 920); put('fillers', 12, 440, 892); put('clutter', 6, 840, 900)

    # ---------------------------------------------------------------- 8. Docks: warehouses, cargo, crane, boats
    row(868, 748, [(R1, 4), (R2, 3), (R1, 1)]); row(1176, 748, [(R1, 2)]); row(1090, 748, [(R2, 5)]) if False else None
    for (cx, cy) in [(1190, 836), (1212, 836), (1201, 852)]: p(CRATE, cx, cy)
    p(BARREL, 1166, 846); p(BARREL, 1240, 846); stores(900, 836, 1, 4)
    put('water_docks', 11, 1262, 905, 'crane', mul=1.1)
    for mx in (940, 976, 1170, 1206): put('water_docks', 18, mx, 982)
    put('water_docks', 20, 958, 1000); put('water_docks', 21, 1188, 960, flip=True); put('water_docks', 20, 728, 986)
    put('fillers', 7, 1100, 925); put('clutter', 2, 1050, 920)
    for x in (620, 860, 1080, 1260): p(POST, x, 922, 'lantern', flip=x > 1000)
    p(POST, 880, 800, 'lantern'); p(POST, 1100, 818, 'lantern', flip=True)


CAST = [('mags', 'side', 712, 506, True), ('bram_hood', 'side', 772, 508, False), ('brack', 'down', 770, 130, False),
        ('hob', 'down', 360, 270, False), ('wren', 'down', 258, 548, False), ('sim', 'down', 262, 918, False),
        ('nell', 'side', 214, 770, True), ('woman', 'down', 880, 460, False), ('boy', 'side', 600, 880, True),
        ('merchant', 'down', 1040, 600, False), ('old_man', 'down', 1120, 520, False), ('woman', 'down', 1000, 810, False),
        ('old_man', 'side', 420, 716, True), ('boy', 'down', 700, 460, False), ('merchant', 'side', 1000, 440, True)]


def people():
    import os, json
    REPO = build2.REPO
    sheet = Image.open(os.path.join(REPO, 'godot', 'assets', 'sprites', 'warren_people.png'))
    meta = json.load(open(os.path.join(REPO, 'godot', 'assets', 'sprites', 'warren_people.json')))
    CW, CH = meta['cell']
    for who, d, cx, fy, fl in CAST:
        r = meta['rows'].index(who)
        st, cnt = meta['frames'][who][d]
        fr = sheet.crop((st * CW, r * CH, (st + 1) * CW, (r + 1) * CH))
        if fl: fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
        ITEMS.append(dict(im=fr, x=int(cx - CW / 2), y=int(fy - CH + 2), feet=fy, name='person', order=len(ITEMS)))


def blockmask(E, face, cap, stair_boxes):
    B = np.zeros((H, W), bool)
    for kind, data in [('line', (terrain4.GATE_STREET, 62)), ('line', (terrain4.INK_LANE, 56)), ('line', (terrain4.EAST_STREET, 56)),
                       ('line', (terrain4.LEDGE, 46)), ('line', (terrain4.LOWER_STREET, 50)), ('line', (terrain4.QUAY_ROAD, 46))] + [('line', (a, 36)) for a in terrain4.ALLEYS]:
        B |= terrain4.shape_mask(kind, data)
    B |= terrain4.poly_mask(terrain4.blob(760, 490, 120, 90, 0.2, 22, 12)) & True
    B |= terrain4.poly_mask(terrain4.blob(1040, 808, 110, 36, 0.2, 23))
    B |= ndimage.binary_dilation(face | cap, iterations=2)
    for x0, x1, y0, y1 in stair_boxes: B[max(0, y0 - 6):y1 + 6, x0 - 10:x1 + 10] = True
    return B


def corridors():
    C = np.zeros((H, W), bool)
    for pts, w in [(terrain4.GATE_STREET, 40), (terrain4.INK_LANE, 30), (terrain4.EAST_STREET, 34), (terrain4.LEDGE, 28),
                   (terrain4.LOWER_STREET, 30), (terrain4.QUAY_ROAD, 30)] + [(a, 24) for a in terrain4.ALLEYS]:
        C |= terrain4.shape_mask('line', (pts, w))
    return C


def clear_roads():
    """Nothing may stand on a road or the foot of a stair: drop any sprite that would block a lane."""
    C = corridors()
    for x0, x1, y0, y1 in GROUND['sb']: C[y0 - 14:y1 + 16, x0 + int((x1 - x0) * .3):x1 - int((x1 - x0) * .3)] = True
    C &= ~terrain4.poly_mask(terrain4.blob(760, 490, 120, 90, 0.2, 22, 12)) & ~terrain4.poly_mask(terrain4.blob(1040, 808, 110, 36, 0.2, 23))
    keep = []
    for it in ITEMS:
        if it['name'] in ('person', 'gate') or it['feet'] < 130 and it['name'] != 'house': keep.append(it); continue
        a = np.array(it['im'])[..., 3] > 0; h = a.shape[0]
        n = min(16, max(6, int(h * .22)))
        sub = a[h - n:]; ys, xs = np.nonzero(sub); ys = ys + it['y'] + h - n; xs = xs + it['x']
        ok = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)
        if C[ys[ok], xs[ok]].sum() > 6: print('removed', it['name'], it['x'], it['feet']); continue
        keep.append(it)
    ITEMS[:] = keep


def thin_open(limit=70):
    """Where the walkable ground is wider than a lane, put something in it, never on a road or stair."""
    import walk
    walk.GROUND, walk.ITEMS = GROUND, ITEMS
    C = ndimage.binary_dilation(corridors(), iterations=5)
    for x0, x1, y0, y1 in GROUND['sb']: C[y0 - 20:y1 + 22, x0 - 8:x1 + 8] = True
    plaza = terrain4.poly_mask(terrain4.blob(760, 490, 120, 90, 0.2, 22, 12))
    plaza = ndimage.binary_dilation(plaza, iterations=26)
    docks = ndimage.binary_dilation(terrain4.poly_mask(terrain4.blob(1040, 808, 110, 36, 0.2, 23)), iterations=14)
    T = np.full((H, W), 25.0); T[plaza] = 42; T[docks] = 32
    kinds = [[CRATE, CRATE], [BARREL, BARREL, CRATE], [SACKS, BARREL], [FCRATE, CRATE], [WBARREL, BARREL]]
    heaps = [('fillers', 9), ('fillers', 10), ('fillers', 11), ('fillers', 12), ('fillers', 13), ('clutter', 6), ('rocks_trees', 6), ('rocks_trees', 4)]
    n0 = len(ITEMS); k = 0
    for it in range(limit):
        w, _, _ = walk.compute(GROUND['sb'])
        lab, n = ndimage.label(w); sz = ndimage.sum(w, lab, range(1, n + 1)); big0 = (sz > 400).sum()
        dist = ndimage.distance_transform_edt(w)
        cand = np.where(C | (dist < T), 0, dist); cand[:100] = 0 if False else cand[:100]
        y, x = np.unravel_index(np.argmax(cand), cand.shape)
        if cand[y, x] <= 0: break
        mark = len(ITEMS)
        if k % 3 == 2: put(*heaps[(k // 3) % len(heaps)], x, y + 8, 'noglow')
        else:
            for j, t in enumerate(kinds[k % len(kinds)]): p(t, x - 10 + j * 14, y + 6 + (j % 2) * 4, 'noglow')
        k += 1
        w2, _, _ = walk.compute(GROUND['sb']); lab2, n2 = ndimage.label(w2); sz2 = ndimage.sum(w2, lab2, range(1, n2 + 1))
        if (sz2 > 400).sum() > big0: del ITEMS[mark:]; T[max(0, y - 30):y + 30, max(0, x - 30):x + 30] = 999
    print('thinned with', len(ITEMS) - n0, 'sprites')


def render():
    base, E, M, face, cap, stair_boxes = terrain4.build_ground()
    build3.STAIRS = terrain4.STAIRS
    GROUND.update(sb=stair_boxes, E=E, M=M, face=face, cap=cap, block=blockmask(E, face, cap, stair_boxes))
    layout(); clear_roads()
    GROUND['E'] = E; thin_open()
    base = build3.blend(base, E, M, face, cap, stair_boxes)
    people()
    build2.ITEMS = ITEMS
    return build2.light_and_compose(base, E) + (E,)


if __name__ == '__main__':
    import time; t = time.time()
    lit, day, E = render()
    lit.save('warren5.png'); day.save('warren5_unlit.png')
    print('rendered', round(time.time() - t, 1), 's', len(ITEMS), 'sprites')
