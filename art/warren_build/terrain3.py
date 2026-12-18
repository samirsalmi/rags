"""The Warren's ground, second version: curved terraces built from the new wall kit.

Levels (E): 0 water, 1 boardwalk/piers/sewer bank, 2 south road/docks square/east lower,
3 market, 4 high ground, 5 watchtower yard. Every pair of levels the player moves
between is one level apart and joined by stairs (nine flights).
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import newkit

W, H = 1536, 1024
S = newkit.S
WALL_MUL = 1.33     # the wall kit stands a third larger, so walls are a little taller than a man
WS = S * WALL_MUL
CAP = round(43 * WS)            # capstone band on top of every wall, px
LH = round(147 * WS) - CAP      # wall face height per level, px
STAIR_S = WS


def chaikin(pts, it=4):
    """Round a closed outline. Three points in a row stay a straight run (flat spots for stairs and houses)."""
    p = np.array(pts, float)
    for _ in range(it):
        q = np.roll(p, -1, 0)
        p = np.stack([p * 0.75 + q * 0.25, p * 0.25 + q * 0.75], 1).reshape(-1, 2)
    return [tuple(v) for v in p]


def flat(x0, x1, y, n=4):
    return [(x0 + (x1 - x0) * i / (n - 1), y) for i in range(n)]


# ---------------------------------------------------------------- levels, painted low to high
# HIGH: gate quarter and Tinkers' Row; MARKET: market square, Ink Lane, Rag Camp; LOW: Lower Street and docks
HIGH = ([(-300, -300), (1494, -300), (1490, 60), (1478, 200), (1484, 350)] + flat(1470, 1150, 350, 8)
        + [(1140, 334), (1134, 312)] + flat(1130, 560, 300, 12) + [(548, 306), (532, 330)] + flat(520, 40, 360, 8)
        + [(-300, 360)])
MARKET = ([(-300, 250), (1478, 250), (1478, 330), (1470, 410), (1482, 470), (1482, 520), (1462, 600)]
          + flat(1450, 1190, 650, 6) + [(1180, 651)] + flat(1170, 940, 652, 6) + [(930, 666), (924, 700)]
          + flat(920, 560, 700, 8) + [(548, 694)] + flat(536, 40, 684, 8) + [(-300, 684)])
LOW = ([(-300, 600), (1450, 600), (1446, 690), (1440, 760), (1446, 860)] + flat(1440, 820, 860, 8)
       + [(780, 858), (700, 846), (600, 830), (480, 818)] + flat(320, 168, 812) + [(168, 960), (150, 1300), (-300, 1300)])
DECK = [(168, 790), (310, 790), (312, 950), (168, 958)]                                    # Sim's sewer bank
BOARD = [(560, 790), (1440, 790), (1440, 830), (1476, 830), (1476, 960), (1420, 960), (1420, 990), (1300, 990),
         (1300, 976), (1040, 976), (1040, 962), (560, 962)]
PIERS = [[(934, 958), (982, 958), (982, 1040), (934, 1040)], [(1164, 970), (1212, 970), (1212, 1044), (1164, 1044)],
         [(706, 958), (748, 958), (748, 1024), (706, 1024)]]
TOWER = chaikin([(1262, -200), (1700, -200), (1700, 200)] + flat(1470, 1286, 200, 6) + [(1262, 176)], 3)
BRIDGE = [(1474, 468), (1540, 468), (1540, 522), (1474, 522)]
EBRIDGE = [(1436, 840), (1540, 840), (1540, 880), (1436, 880)]

LEVELS = [(1, DECK, False), (1, BOARD, False)] + [(1, p, False) for p in PIERS] + [(1, EBRIDGE, False),
          (2, LOW, True), (3, MARKET, True), (3, BRIDGE, False), (4, HIGH, True), (5, TOWER, False)]

# ---------------------------------------------------------------- nine stairs: (name, left x, edge y)
STAIRS = [('gate_street', 792, 300), ('west', 446, 360), ('north_east', 1052, 300), ('tower', 1270, 200),
          ('gate_south', 846, 700), ('south_west', 472, 684), ('rag', 1252, 650), ('sewer', 214, 812), ('boardwalk', 900, 860)]

import math as _m
def wall_y(x):          # the north palisade line, wavy
    if 720 < x < 940: return 104
    return 92 + 22 * _m.sin(x / 170.0 + 0.6) + 8 * _m.sin(x / 47.0 + 1.0)
def wall_x(y):          # the west stockade line
    return 58 + 20 * _m.sin(y / 110.0) + 7 * _m.sin(y / 41.0)
NORTH_EDGE = [(-40, -40), (1540, -40)] + [(x, wall_y(x) - 10) for x in range(1540, -41, -20)]
WEST_EDGE = [(-40, -40), (130, -40), (130, 290)] + [(wall_x(y) - 4, y) for y in range(290, 812, 16)] + [(-40, 812)]

# ---------------------------------------------------------------- ground: yards are dirt, roads by rank
GATE_STREET = [(830, 110), (826, 200), (822, 290), (828, 380), (840, 470), (868, 560), (882, 640), (884, 700)]
UPPER_ROAD = [(140, 200), (330, 198), (520, 200), (700, 198), (830, 200), (1000, 202), (1180, 204), (1300, 232)]
EAST_STREET = [(900, 448), (1040, 446), (1180, 444), (1320, 452), (1480, 494)]
INK_LANE = [(560, 586), (450, 588), (300, 592), (120, 590)]
LOWER_STREET = [(900, 790), (760, 784), (600, 776), (420, 782), (200, 786), (60, 784)]
DOCK_ROAD = [(880, 790), (1060, 800), (1250, 800), (1440, 806)]
MATS = [
    ('dirt', 'poly', [(-40, -40), (1540, -40), (1540, 1060), (-40, 1060)]),
    ('wild', 'poly', NORTH_EDGE),
    ('wild', 'poly', WEST_EDGE),
    ('wild', 'poly', [(-40, 806), (168, 806), (168, 960), (110, 1060), (-40, 1060)]),
    ('mud', 'poly', [(130, 210), (420, 210), (410, 360), (130, 360)]),                        # scrap yard
    ('mud', 'poly', [(1180, 480), (1470, 480), (1460, 650), (1180, 650)]),                    # Rag Camp
    ('mud', 'poly', [(40, 690), (186, 690), (186, 812), (40, 812)]),                          # Nell's alley
    ('pebble', 'poly', [(1262, -40), (1500, -40), (1500, 200), (1262, 200)]),                 # watchtower yard
    ('slab', 'poly', [(560, 330), (1180, 330), (1180, 560), (930, 560), (930, 610), (560, 610)]),   # Market Square
    ('stone', 'poly', [(712, 104), (950, 104), (946, 232), (712, 232)]),                      # gate square
    ('stone', 'line', (GATE_STREET, 62)),
    ('stone', 'line', (UPPER_ROAD, 40)),
    ('stone', 'line', (EAST_STREET, 52)),
    ('flag', 'line', (INK_LANE, 48)),
    ('mud', 'line', ([(486, 590), (482, 520), (482, 440)], 34)),                              # Ink Alley up to the west stairs
    ('mud', 'line', ([(1288, 470), (1288, 560), (1288, 648)], 40)),                           # Rag lane down to the docks
    ('mud', 'line', ([(1088, 300), (1088, 380), (1092, 440)], 36)),                           # lane down from the north-east stairs
    ('dark', 'line', (LOWER_STREET, 52)),
    ('slab', 'poly', [(760, 740), (1000, 740), (1000, 860), (760, 860)]),                     # docks square
    ('dark', 'line', (DOCK_ROAD, 48)),
    ('slime', 'poly', DECK),
    ('planks', 'poly', BOARD), ('planks', 'poly', EBRIDGE), ('planks', 'poly', BRIDGE),
] + [('broken', 'poly', p) for p in PIERS]

TEX = {'cobble': 0, 'dark': 1, 'flag': 2, 'dirt': 3, 'mud': 4, 'pebble': 5, 'planks': 6, 'broken': 7, 'wild': 8,
       'slime': 9, 'slab': 11, 'stone': 0}


def poly_mask(pts):
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
    return np.array(im) > 0


def shape_mask(kind, data):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    if kind == 'poly': d.polygon(data, fill=255)
    else:
        pts, w = data
        d.line(pts, fill=255, width=w, joint='curve')
        for x, y in (pts[0], pts[-1]): d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    return np.array(im) > 0


_rng = np.random.default_rng(5)
NOISE = ndimage.gaussian_filter(_rng.random((H, W)), 4)
NOISE = (NOISE - NOISE.mean()) / NOISE.std()
GRAIN = _rng.random((H, W))


def ragged(m, amount=7):
    """Break a hard border into a ragged, dithered one, a few pixels either way."""
    d = ndimage.gaussian_filter(m.astype(np.float32), amount * 0.5)
    return (d + NOISE * 0.16 + (GRAIN - 0.5) * 0.18) > 0.5


def elevation():
    E = np.zeros((H, W), np.int8)
    for lv, pts, smooth in LEVELS:
        E[poly_mask(chaikin(pts) if smooth else pts)] = lv
    return E


# ---------------------------------------------------------------- textures from the new kit
def seamless(a):
    a = a.astype(float); h, w = a.shape[:2]
    sh = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
    yy, xx = np.mgrid[0:h, 0:w]
    m = np.clip(np.minimum(np.minimum(xx, w - 1 - xx) / (w * 0.25), np.minimum(yy, h - 1 - yy) / (h * 0.25)), 0, 1)
    keep = m > np.random.default_rng(3).random((h, w))
    return np.where(keep[..., None], a, sh).astype(np.uint8)


def textures():
    T = {}
    tiles = newkit.sheet('textures', 3000)
    for name, i in TEX.items():
        a = np.array(tiles[i])[22:-22, 22:-22, :3]
        size = 50 if name in ('cobble', 'dark', 'flag', 'slab', 'slime', 'stone') else 60
        T[name] = seamless(np.array(Image.fromarray(a).resize((size, size), Image.LANCZOS)))
    T['wild'] = (T['wild'].astype(float) * 0.62).astype(np.uint8)
    T['dark'] = (T['dark'].astype(float) * 0.90).astype(np.uint8)
    T['stone'] = np.clip(T['stone'].astype(float) * 1.10, 0, 255).astype(np.uint8)
    T['dirt'] = (T['dirt'].astype(float) * 0.82).astype(np.uint8)
    T['mud'] = (T['mud'].astype(float) * 0.85).astype(np.uint8)
    old = __import__('kit').sheet('water_docks')
    for k, i in (('water', 0), ('water2', 4)):
        a = np.array(old[i])[4:-4, 4:-4, :3]
        T[k] = seamless(np.array(Image.fromarray(a).resize((70, 70), Image.LANCZOS)))
    return T


def wall_textures():
    """Face strip (LH tall) and cap strip (CAP tall) from the three straight walls, side by side; wet face from the quay."""
    def strip(sheet):
        ps = newkit.sheet(sheet, 3000)[1:4]
        a = np.concatenate([np.array(p)[:147, :225] for p in ps], 1)
        im = Image.fromarray(a).resize((round(a.shape[1] * WS), round(147 * WS)), Image.LANCZOS)
        return np.array(im)
    dry, wet = strip('walls'), strip('quay')
    c = CAP
    cap, face = dry[:c, :, :3], dry[c:, :, :3]
    wface = wet[c:, :, :3]
    ns = np.array(newkit.sheet('walls_fix', 3000)[0])[20:600, 6:-6]
    ns = np.array(Image.fromarray(ns).resize((round(ns.shape[1] * WS), round(ns.shape[0] * WS)), Image.LANCZOS))[..., :3]
    return cap, face, wface, ns


_FACE_MEAN = None
def face_mean():
    global _FACE_MEAN
    if _FACE_MEAN is None:
        cap, face, wface, ns = wall_textures()
        f = face.reshape(-1, 3).astype(float); g = f[(np.abs(f[:, 0] - f[:, 2]) < 22) & (f.sum(1) > 60)]
        _FACE_MEAN = g.mean(0)
    return _FACE_MEAN


def match_stone(a, rows=None):
    """Shift a sprite (or the given rows of it) so its grey stone has the same colour as the wall faces."""
    a = a.copy(); sub = a if rows is None else a[rows]
    px = sub[..., :3].reshape(-1, 3).astype(float); al = sub[..., 3].reshape(-1) > 0
    grey = al & (np.abs(px[:, 0] - px[:, 2]) < 22) & (np.abs(px[:, 0] - px[:, 1]) < 22) & (px.sum(1) > 60)
    if grey.sum() < 30: return a
    gain = face_mean() / px[grey].mean(0)
    sub[..., :3] = np.clip(sub[..., :3].astype(float) * gain, 0, 255).astype(np.uint8)
    if rows is not None: a[rows] = sub
    return a


def stair_sprite(i=1):
    st = newkit.sheet('stairs', 3000)[i]
    a = np.array(st)[:, 62:253]                      # the flight and its own side walls
    im = Image.fromarray(a)
    im = im.resize((round(im.width * STAIR_S), round(im.height * STAIR_S)), Image.LANCZOS)
    b = np.array(im); b[..., 3] = np.where(b[..., 3] > 110, 255, 0)
    return Image.fromarray(match_stone(b)), round(43 * STAIR_S)    # sprite, rows above the edge line


def tile_fill(canvas, tex, mask, off=(0, 0)):
    th, tw = tex.shape[:2]
    reps = np.tile(tex, (H // th + 2, W // tw + 2, 1))[off[1]:off[1] + H, off[0]:off[0] + W]
    canvas[mask] = reps[mask]


def build_ground():
    E = elevation()
    T = textures()
    base = np.zeros((H, W, 3), np.uint8)
    M = np.full((H, W), '', object)
    M[E > 0] = 'dirt'
    for n, kind, data in MATS:
        m = shape_mask(kind, data)
        if n in ('planks', 'broken', 'slime'):
            m &= (E == 1) | ((E == 3) & poly_mask(BRIDGE))
        else:
            m = ragged(m) & (E >= 2) if n != 'wild' else ragged(m)
        M[m & (E > 0)] = n
    for n in set(M[E > 0].ravel()):
        if not n: continue
        tile_fill(base, T[n], (M == n) & (E > 0), (abs(hash(n)) % 40, abs(hash(n)) % 23))
    water = E == 0
    tile_fill(base, T['water'], water)
    patch = ndimage.zoom(np.random.default_rng(7).random((H // 64 + 2, W // 64 + 2)), 64, order=1)[:H, :W] > 0.55
    tile_fill(base, T['water2'], water & patch, (35, 35))
    base[water] = (base[water] * 0.8).astype(np.uint8)

    cap, face, wface, ns = wall_textures()
    fw = face.shape[1]
    face_mask = np.zeros((H, W), bool)
    vis = E.copy()                          # the level you see at each pixel (a wall face shows its upper level)
    plank_wood = (T['planks'].astype(float) * 0.42).astype(np.uint8)

    # ------------------------------------------------ faces: every drop going south
    for x in range(W):
        col = E[:, x]
        for y in np.nonzero(col[:-1] > col[1:])[0]:
            top, low = int(col[y]), int(col[y + 1])
            if M[y, x] in ('planks', 'broken'):
                for r in range(12):
                    yy = y + 1 + r
                    if yy >= H or E[yy, x] != low: break
                    c = plank_wood[r % plank_wood.shape[0], x % plank_wood.shape[1]].astype(float) * (1 - r / 20)
                    if x % 30 < 4: c = c * 0.55 + 20
                    base[yy, x] = c; face_mask[yy, x] = True; vis[yy, x] = top
                continue
            n = min(top - low, 2)
            h = n * LH
            for r in range(h):
                yy = y + 1 + r
                if yy >= H or E[yy, x] != low: break
                tex = face
                if low == 0 and r >= h - LH: tex = wface      # wet stone where it meets the river
                c = tex[r % LH, (x + top * 53) % fw].astype(float)
                base[yy, x] = c * (1 - 0.18 * r / h)
                face_mask[yy, x] = True; vis[yy, x] = top
            for r in range(9):                               # shade at the foot of the wall
                yy = y + 1 + h + r
                if yy >= H or E[yy, x] != low: break
                base[yy, x] = (base[yy, x] * (0.5 + 0.5 * r / 9)).astype(np.uint8)

    # ------------------------------------------------ capstones along every edge of a higher level
    cap_mask = np.zeros((H, W), bool)
    for lv in range(1, 6):
        up = E == lv
        lower = (E < lv) & ~(face_mask & (vis >= lv))
        if not up.any(): continue
        dist, (iy, ix) = ndimage.distance_transform_edt(~lower, return_indices=True)
        band = up & (dist <= CAP)
        planks = np.isin(M, ['planks', 'broken'])
        band &= ~planks
        ys, xs = np.nonzero(band)
        dy, dx = iy[ys, xs] - ys, ix[ys, xs] - xs
        south = dy > np.abs(dx)
        d = dist[ys, xs]
        # facing south: the cap's own rows, front edge at the wall; sideways or north: coping slabs from the long wall
        r = np.clip(CAP - np.round(d).astype(int), 0, CAP - 1)
        c1 = cap[r, (xs + lv * 53) % cap.shape[1]]
        c2 = ns[ys % ns.shape[0], np.clip(np.round(d * ns.shape[1] / (CAP + 1)).astype(int), 0, ns.shape[1] - 1)]
        base[ys, xs] = np.where(south[:, None], c1, c2)
        cap_mask[ys, xs] = True
        # a dark line where the cap meets the ground behind it
        inner = up & (dist > CAP) & (dist <= CAP + 1.5) & ~planks
        base[inner] = (base[inner] * 0.45).astype(np.uint8)
    # sideways drops: the lower ground next to a higher level is in its shadow
    for dx in (1, -1, 2, -2, 3, -3):
        sh = np.roll(vis, dx, 1)
        m = (sh > vis) & ~face_mask & (E > 0)
        base[m] = (base[m] * (0.55 + 0.12 * abs(dx))).astype(np.uint8)

    # ------------------------------------------------ stairs, cut into the walls
    img = Image.fromarray(base).convert('RGBA')
    stair_boxes = []
    for k, (name, x0, ey) in enumerate(STAIRS):
        sp, above = stair_sprite(1 if k % 2 == 0 else 2)
        img.alpha_composite(sp, (x0, ey - above))
        stair_boxes.append((x0, x0 + sp.width, ey - above, ey - above + sp.height))
    return np.array(img.convert('RGB')), E, M, face_mask, cap_mask, stair_boxes


if __name__ == '__main__':
    import time; t = time.time()
    base, E, M, face, cap, st = build_ground()
    Image.fromarray(base).save('terrain3.png')
    print('ground', round(time.time() - t, 1), 's')
