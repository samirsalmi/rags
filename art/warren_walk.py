"""The walkable ground of the Warren, traced by hand on source/warren_map_hd.png,
following Mr.Salmi's highlighted version (source/warren_map_walkable.png).

The Warren sits on three levels, and the only ways between them are stairs:
  high   - the north gate, Hob's yard, the north road and the north-east houses
  market - the fire and the stalls in the middle, Wren's street, the east houses
  low    - the south road above the river; below it the docks square and the
           boardwalks (low2), and the sewer bank (low3)
Areas of different levels never touch; each flight of stairs joins exactly two.

Writes godot/assets/maps/warren_walk.png (white = walkable) and
warren_walk_preview.png (each level in its own colour, stairs in pink).
"""
import os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1536, 1024

# (level, kind, points, width): 'road' = a line of the given width, 'area' = a filled polygon
SHAPES = [
    # ---------------------------------------------------------------- high ground
    ('high', 'area', [(796, 102), (872, 102), (876, 170), (792, 170)], 0),                          # stairs inside the gate (part of the gate square)
    ('high', 'area', [(765, 165), (905, 165), (915, 198), (1200, 196), (1200, 254), (905, 255), (860, 275), (760, 282), (740, 240)], 0),   # gate square and the north road east
    ('high', 'road', [(770, 250), (700, 262), (620, 282), (560, 300)], 52),                         # from the gate square down between the houses
    ('high', 'road', [(560, 300), (470, 298), (380, 288), (300, 270), (190, 258)], 50),             # the road west, past Hob's sheds, to the sewer pipe
    ('high', 'area', [(300, 216), (382, 214), (400, 270), (300, 276)], 0),                          # Hob's yard in front of his workshop
    ('high', 'road', [(458, 300), (460, 340)], 50),                                                 # to the top of Hob's stairs
    ('high', 'road', [(640, 286), (668, 300), (690, 312)], 40),                                     # to the top of the market stairs
    ('high', 'road', [(950, 232), (1060, 262), (1130, 296), (1160, 304)], 40),                      # the slanted road to the east stairs
    # the watchtower yard, a step higher still
    ('tower', 'area', [(1250, 140), (1392, 140), (1398, 200), (1250, 206)], 0),
    # ---------------------------------------------------------------- market level
    ('market', 'road', [(720, 372), (760, 410), (840, 450), (960, 470), (1000, 470)], 64),          # into the market past the fire
    ('market', 'area', [(760, 400), (870, 395), (990, 425), (1010, 480), (940, 495), (760, 490), (700, 470)], 0),   # round the fire
    ('market', 'area', [(633, 472), (760, 472), (760, 552), (633, 552)], 0),                         # west side of the market
    ('market', 'area', [(560, 560), (745, 556), (750, 600), (945, 600), (950, 556), (1070, 556), (1075, 624), (560, 628)], 0),   # south edge of the market
    ('market', 'road', [(640, 500), (600, 520), (585, 580), (575, 630)], 46),                       # down the west side towards Wren
    ('market', 'road', [(165, 650), (330, 650), (470, 648), (600, 640)], 52),                       # Wren's street, in front of her workshop
    ('market', 'road', [(990, 478), (1050, 486), (1104, 500)], 28),                                 # between the stalls to the east road
    ('market', 'area', [(1100, 497), (1222, 497), (1226, 652), (1080, 652), (1076, 596), (1100, 590)], 0),                     # the road south-east of the stalls
    ('market', 'road', [(1180, 640), (1260, 672), (1296, 680)], 46),                                # in front of the east houses
    ('market', 'road', [(1340, 676), (1398, 676)], 40),
    ('market', 'area', [(1205, 438), (1270, 438), (1276, 484), (1212, 505)], 0),                     # a few steps up to the east road
    ('market', 'road', [(1210, 405), (1300, 418), (1400, 432), (1470, 458), (1512, 478)], 52),     # the east road to the bridge
    ('market', 'area', [(1125, 346), (1224, 346), (1230, 398), (1125, 398)], 0),                     # at the foot of the east stairs
    ('market', 'area', [(1460, 478), (1536, 478), (1536, 522), (1460, 522)], 0),                     # the bridge out over the river (east)
    # ---------------------------------------------------------------- low ground
    ('low', 'road', [(120, 766), (330, 768), (450, 764), (600, 764), (688, 768)], 38),             # the south road above the sewer
    ('low', 'area', [(253, 778), (322, 778), (322, 828), (262, 828)], 0),                            # by the pillar at the top of the sewer stairs
    ('low2', 'area', [(745, 852), (990, 852), (990, 716), (1074, 712), (1112, 772), (1120, 880), (900, 892), (760, 882)], 0),   # the square above the docks
    ('low2', 'road', [(870, 885), (900, 935), (1000, 950), (1260, 950), (1380, 920)], 36),          # the boardwalk along the river
    ('low2', 'road', [(1280, 846), (1330, 884), (1370, 930)], 54),                                  # the east piers, by the crane
    ('low2', 'road', [(1300, 760), (1440, 742), (1536, 740)], 26),                                  # the east boardwalk bridge
    ('low3', 'area', [(198, 890), (270, 890), (276, 935), (205, 940)], 0),                           # the sewer bank, bottom left
    # ---------------------------------------------------------------- stairs (each joins two levels)
    ('stairs', 'area', [(428, 330), (490, 330), (494, 412), (426, 412)], 0),                         # Hob's yard down to the market level
    ('stairs', 'area', [(686, 314), (750, 310), (758, 380), (700, 384)], 0),                         # north road down into the market
    ('stairs', 'area', [(1132, 298), (1188, 294), (1192, 352), (1136, 354)], 0),                     # north-east road down to the east road
    ('stairs', 'area', [(1194, 198), (1256, 190), (1262, 252), (1198, 254)], 0),                     # north road up to the watchtower
    ('stairs', 'area', [(944, 618), (1010, 618), (1016, 724), (942, 724)], 0),                       # market down to the docks square
    ('stairs', 'area', [(512, 632), (580, 632), (584, 772), (510, 772)], 0),                         # Wren's street down to the south road
    ('stairs', 'area', [(688, 756), (746, 760), (762, 852), (704, 852)], 0),                         # south road down to the docks square
    ('stairs', 'area', [(1250, 676), (1300, 686), (1322, 852), (1270, 852)], 0),                     # east houses down to the piers
    ('stairs', 'area', [(186, 796), (262, 796), (266, 896), (196, 896)], 0),                         # south road down to the sewer bank
]

COL = {'high': (90, 220, 120), 'tower': (60, 200, 200), 'market': (240, 200, 70), 'low': (80, 150, 255), 'low2': (60, 110, 230), 'low3': (120, 190, 255), 'stairs': (240, 90, 200)}


def draw_raw(level_filter=None):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for level, kind, pts, w in SHAPES:
        if level_filter and level != level_filter: continue
        if kind == 'area':
            d.polygon(pts, fill=255)
        else:
            d.line(pts, fill=255, width=w, joint='curve')
            for x, y in (pts[0], pts[-1]):
                d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255)
    return np.array(im) > 0


def _disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def smooth(m, close=16, round_=6):
    """One continuous shape: fill notches and gaps narrower than 2*close, then round the corners."""
    from scipy import ndimage
    m = ndimage.binary_closing(np.pad(m, close), structure=_disk(close))[close:-close, close:-close]
    m = ndimage.binary_opening(m, structure=_disk(round_))
    b = ndimage.gaussian_filter(m.astype(float), 3) > 0.5
    return b


_cache = {}
def draw(level_filter=None):
    """A level's ground, smoothed. Stairs grow a little into the levels they join."""
    from scipy import ndimage
    if level_filter in _cache: return _cache[level_filter]
    if level_filter is None:
        out = np.zeros((H, W), bool)
        for lv in COL: out |= draw(lv)
    elif level_filter == 'stairs':
        st = draw_raw('stairs')
        ground = np.zeros((H, W), bool)
        for lv in COL:
            if lv != 'stairs': ground |= draw(lv)
        # each flight reaches 10px onto the ground at both ends, so stepping on and off never snags
        grown = ndimage.binary_dilation(st, structure=_disk(10))
        lab, k = ndimage.label(st)
        out = st | (grown & ground)
        out = smooth(out, close=6, round_=2)
    else:
        out = smooth(draw_raw(level_filter))
    _cache[level_filter] = out
    return out


def narrow_spots(walk, min_width=14):
    """Places too narrow to walk through comfortably (Bram's feet are about 8px wide)."""
    from scipy import ndimage
    dist = ndimage.distance_transform_edt(walk)
    # a point is a squeeze if the widest circle that fits around it is small
    thin = walk & ~ndimage.binary_dilation(dist >= min_width / 2, structure=_disk(int(min_width / 2) + 1))
    return thin


def check(walk):
    """Every level touches every other only through stairs, and it is all one piece."""
    from scipy import ndimage
    lab, k = ndimage.label(walk)
    print('pieces of walkable ground:', k, sorted(np.bincount(lab.ravel())[1:])[:5])
    levels = [lv for lv in COL if lv != 'stairs']
    for i, a in enumerate(levels):
        for b in levels[i + 1:]:
            touch = ndimage.binary_dilation(draw(a), iterations=2) & draw(b)
            if touch.any(): print('  WARNING: %s touches %s without stairs' % (a, b))
    thin = narrow_spots(walk)
    lab, k = ndimage.label(thin)
    print('narrow squeezes:', k, [tuple(int(v) for v in c[::-1]) for c in ndimage.center_of_mass(thin, lab, range(1, k + 1))][:12])
    return thin


if __name__ == '__main__':
    walk = draw()
    thin = check(walk)
    Image.fromarray((walk * 255).astype('uint8')).save(os.path.join(HERE, '..', 'godot', 'assets', 'maps', 'warren_walk.png'))
    base = np.array(Image.open(os.path.join(HERE, 'source', 'warren_map_hd.png')).convert('RGB')).astype(float)
    out = base.copy()
    for lv, c in COL.items():
        m = draw(lv)
        out[m] = base[m] * 0.45 + np.array(c) * 0.55
    out[thin] = (255, 0, 0)
    Image.fromarray(out.astype('uint8')).save(os.path.join(HERE, 'warren_walk_preview.png'))
    print('walkable', round(walk.mean() * 100, 1), '%')
