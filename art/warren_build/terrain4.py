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


# ---------------------------------------------------------------- the new Warren: island terraces, one winding road
from scipy.interpolate import splprep, splev
def spl(pts, closed=True, n=160):
    p = np.array(pts, float)
    if closed: p = np.vstack([p, p[:1]])
    tck, _ = splprep([p[:, 0], p[:, 1]], s=0, per=closed, k=min(3, len(p) - 1))
    x, y = splev(np.linspace(0, 1, n), tck); return [(float(a), float(b)) for a, b in zip(x, y)]
def blob(cx, cy, rx, ry, wob, seed, n=11, k=1.0):
    r = np.random.default_rng(seed); pts = []
    for i in range(n):
        a = 2 * np.pi * i / n; f = 1 + wob * (r.random() - 0.5)
        pts.append((cx + rx * k * f * np.cos(a), cy + ry * k * 1.12 * f * np.sin(a)))
    return spl(pts)
def ribbon(pts, w):
    c = np.array(spl(pts, False, 80)); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    nrm = np.stack([-t[:, 1], t[:, 0]], 1) * w / 2
    return [tuple(p) for p in (c + nrm)] + [tuple(p) for p in (c - nrm)[::-1]]
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

RIVER = spl([(1536,150),(1440,260),(1390,420),(1400,600),(1340,780),(1180,900),(900,960),(600,975),(300,960),(0,990),(0,1024),(1536,1024)], True, 400)
TOWN = spl([(520,70),(760,40),(980,70),(1110,60),(1240,110),(1280,250),(1230,360),(1280,470),(1250,620),(1300,760),(1180,860),(940,900),(700,930),(470,940),(260,905),(160,820),(190,700),(130,600),(170,470),(140,330),(200,200),(330,130)], True, 500)
K = 1.12
RAG = spl([(470,820),(640,800),(780,830),(880,880),(760,920),(560,925),(420,890)])
SEWER = spl([(180,820),(300,800),(330,880),(230,905),(170,870)])
LOWERST = blob(390, 720, 170, 70, 0.35, 4, k=K)
DOCKS = blob(1040, 760, 210, 85, 0.3, 5, k=K)
INK = blob(300, 520, 150, 75, 0.35, 6, k=K)
MARKET_B = blob(760, 480, 190, 135, 0.25, 7, 14, k=1.08)
EASTSHELF = blob(1120, 420, 135, 85, 0.35, 8, k=K)
KNOLL = blob(300, 260, 150, 100, 0.35, 9, k=K)
GATEQ = blob(720, 170, 170, 95, 0.3, 10, k=K)
KNOB = blob(1130, 180, 85, 65, 0.3, 11, k=1.05)
BOARD = ribbon([(500, 925), (700, 928), (900, 925), (1060, 905), (1200, 870)], 34)
BRIDGE = rect(1396, 322, 1540, 354)
PIERS = [rect(934, 912, 982, 1010), rect(1164, 872, 1212, 960), rect(706, 922, 748, 1000)]
NECKS = [  # (level, polygon): the lane joining two terraces
    (3, rect(760, 240, 860, 380)),      # Gate Street: gate quarter down to the market
    (3, rect(430, 450, 660, 560)),      # Ink Lane to the market
    (3, rect(900, 390, 1010, 470)),     # East Street
    (4, rect(400, 210, 600, 280)),      # upper ledge, plank bridge over the gully
    (3, rect(280, 330, 350, 470)),      # alley, knoll down to Ink Lane
    (2, rect(560, 580, 680, 740)),      # Gate Street on down to Lower Street
    (2, rect(310, 560, 380, 680)),      # alley, Ink Lane down to Lower Street
    (2, rect(560, 700, 840, 780)),      # Lower Street into the docks
    (2, rect(1090, 470, 1170, 690)),    # East Shelf down to the docks
    (4, rect(1080, 210, 1180, 345)),    # to the watchtower
    (3, rect(1220, 302, 1412, 392)),    # East Street on out to the river
]
LEVELS = ([(1, [(-40, -40), (1576, -40), (1576, 1064), (-40, 1064)], False), (0, RIVER, False), (1, RAG, False), (1, SEWER, False),
           (1, BOARD, False)] + [(1, p, False) for p in PIERS] + [(1, BRIDGE, False)]
          + sorted([(2, LOWERST, False), (2, DOCKS, False), (3, INK, False), (3, MARKET_B, False), (3, EASTSHELF, False), (4, KNOLL, False), (4, GATEQ, False)]
                   + [(l, p, False) for l, p in NECKS] + [(5, KNOB, False)], key=lambda v: v[0]))
LEVELS = [x for x in LEVELS]
# river must be painted after the base but the boardwalk and piers over it: reorder so water comes before them
STAIRS = [('gate_street', 790, 285), ('alley_knoll', 300, 395),
          ('alley_ink', 340, 640), ('east_down', 1120, 520), ('tower', 1130, 270),
          ('docks_rag', 975, 835), ('gate_south', 677, 591), ('tower_south', 1130, 340), ('lower_sewer', 272, 790), ('lower_rag', 560, 790)]

def wall_y(x): return 100
def wall_x(y): return 100

# ---------------------------------------------------------------- ground: districts and roads
GATE_STREET = spl([(720,60),(730,140),(790,205),(820,262),(780,330),(740,400),(760,480),(720,560),(640,620),(600,690),(700,760),(860,770),(960,800),(980,860)], False, 200)
INK_LANE = spl([(150,566),(300,566),(430,558),(520,530),(620,495),(700,472)], False)
EAST_STREET = spl([(840,450),(960,430),(1100,415),(1220,400),(1330,360),(1430,330),(1536,320)], False)
LEDGE = spl([(200,272),(330,268),(470,250),(560,232),(650,200),(730,150)], False)
LOWER_STREET = spl([(230,702),(400,698),(560,702),(650,712)], False)
QUAY_ROAD = spl([(860,790),(1000,792),(1160,790),(1250,780)], False)
BOARDWALK = spl([(560,905),(760,900),(960,885),(1180,860)], False)
ALLEYS = [spl(p, False, 60) for p in ([(330,330),(320,400),(300,460)], [(1130,480),(1140,560),(1120,680)], [(330,580),(360,660)],
          [(280,760),(270,820),(300,880)], [(520,770),(540,830),(600,870)], [(200,740),(165,780)], [(620,300),(660,330)])]
MATS = [
    ('mud', 'poly', RAG), ('slime', 'poly', SEWER),
    ('mud', 'poly', blob(300, 262, 120, 70, 0.3, 21)),                               # scrap yard
    ('slab', 'poly', blob(760, 490, 120, 90, 0.2, 22, 12)),                          # market square
    ('slab', 'poly', blob(1040, 808, 110, 36, 0.2, 23)),                             # docks square
    ('pebble', 'poly', KNOB),
    ('stone', 'line', (GATE_STREET, 56)), ('flag', 'line', (INK_LANE, 40)), ('stone', 'line', (EAST_STREET, 44)),
    ('flag', 'line', (LEDGE, 34)), ('dark', 'line', (LOWER_STREET, 38)), ('dark', 'line', (QUAY_ROAD, 34)),
] + [('mud', 'line', (a, 22)) for a in ALLEYS] + [
    ('planks', 'poly', BOARD),
    ('planks', 'poly', BRIDGE),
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
    M[E > 0] = 'wild'
    M[(E >= 1) & poly_mask(TOWN)] = 'dark'
    M[E >= 2] = 'dirt'
    for n, kind, data in MATS:
        m = shape_mask(kind, data)
        if n in ('planks', 'broken', 'slime'):
            m &= (E == 1)
        else:
            m = ragged(m) & (E >= 1) if n != 'wild' else ragged(m)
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
    snapped = []
    for k, (name, cx, cy) in enumerate(STAIRS):
        sp, above = stair_sprite(1 if k % 2 == 0 else 2)
        best = None
        for dy in range(0, 90):
            for sgn in (1, -1):
                y = cy + sgn * dy
                if 0 < y < H - 2 and E[y, cx] > E[y + 1, cx] and E[y, cx] > 0 and E[y + 1, cx] > 0: best = y; break
            if best is not None: break
        if best is None: print('no drop for stair', name); best = cy
        x0, ey = int(cx - sp.width / 2), best
        snapped.append((name, x0, ey))
        img.alpha_composite(sp, (x0, ey - above))
        stair_boxes.append((x0, x0 + sp.width, ey - above, ey - above + sp.height))
    STAIRS[:] = [(n, x0, ey) for n, x0, ey in snapped]
    return np.array(img.convert('RGB')), E, M, face_mask, cap_mask, stair_boxes


if __name__ == '__main__':
    import time; t = time.time()
    base, E, M, face, cap, st = build_ground()
    Image.fromarray(base).save('terrain3.png')
    print('ground', round(time.time() - t, 1), 's')
