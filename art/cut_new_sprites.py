"""Cut the newer sheets into game sprites.

  source/folk/folk_a..d.png    20 villagers x 4 views (front, front 3/4, side facing left, back)   -> godot/assets/sprites/folk.png + folk.json
  source/animals/*.png         dog x2, cat, pig, rat x2 (4x4 grid), crow (3 rows)                    -> godot/assets/sprites/animals.png + animals.json
  source/walk/bram_*walk*.png  Bram's real walk cycles, replace his two rows of warren_people.png

Scales are chosen so everything is the right size next to Bram (46 px tall).
"""
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'source')
DST = os.path.join(HERE, '..', 'godot', 'assets', 'sprites')


def comps(im, grow=3, minpx=300):
    a = np.array(im)[..., 3] > 24
    lab, k = ndimage.label(ndimage.binary_dilation(a, iterations=grow))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if (lab[sl] == i + 1).sum() < minpx: continue
        out.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, i + 1))
    return a, lab, out


def crop(im, a, lab, c):
    x0, y0, x1, y1, i = c
    keep = (lab[y0:y1, x0:x1] == i) & a[y0:y1, x0:x1]
    arr = np.array(im)[y0:y1, x0:x1].copy()
    arr[..., 3] = np.where(keep, 255, 0)
    ys, xs = np.nonzero(keep)
    return Image.fromarray(arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def scaled(sp, s):
    nw, nh = max(1, round(sp.width * s)), max(1, round(sp.height * s))
    arr = np.array(sp.resize((nw, nh), Image.LANCZOS))
    arr[..., 3] = np.where(arr[..., 3] > 110, 255, 0)
    return Image.fromarray(arr)


# ------------------------------------------------------------------ folk
def folk():
    sprites = []                                          # (name, [front, 3/4, side, back])
    for si, sheet in enumerate('abcd'):
        im = Image.open(os.path.join(SRC, 'folk', f'folk_{sheet}.png')).convert('RGBA')
        a, lab, cs = comps(im, grow=2, minpx=900)
        cs.sort(key=lambda c: (c[1] + c[3]) / 2)
        rows, cur = [], [cs[0]]
        for c in cs[1:]:
            if abs((c[1] + c[3]) / 2 - np.mean([(d[1] + d[3]) / 2 for d in cur])) < 60: cur.append(c)
            else: rows.append(cur); cur = [c]
        rows.append(cur)
        for ri, r in enumerate(rows):
            r.sort(key=lambda c: c[0])
            if len(r) != 4: print('folk', sheet, ri, 'has', len(r), 'views'); continue
            sprites.append((f'folk_{sheet}{ri}', [crop(im, a, lab, c) for c in r]))
    CW, CH = 40, 52
    sheet = Image.new('RGBA', (CW * 4, CH * len(sprites)), (0, 0, 0, 0)); rows = []
    for i, (name, views) in enumerate(sprites):
        s = 44.0 / views[0].height
        for v, sp in enumerate(views):
            f = scaled(sp, s)
            sheet.alpha_composite(f, (v * CW + (CW - f.width) // 2, i * CH + CH - 2 - f.height))
        rows.append(name)
    sheet.save(os.path.join(DST, 'folk.png'))
    json.dump({'cell': [CW, CH], 'rows': rows, 'views': ['front', 'front34', 'side', 'back']}, open(os.path.join(DST, 'folk.json'), 'w'), indent=1)
    print('folk', len(rows))


# ------------------------------------------------------------------ animals
SCALE = {'dog_brown': 0.125, 'dog_grey': 0.125, 'cat_tabby': 0.105, 'pig': 0.15, 'rat_brown': 0.07, 'rat_grey': 0.07, 'crow': 0.09}
POSES = {'walk': 0, 'front': 1, 'back': 2, 'idle': 3}
def animals():
    names = list(SCALE); frames = {}
    for n in names:
        im = Image.open(os.path.join(SRC, 'animals', f'{n}.png')).convert('RGBA')
        a, lab, cs = comps(im, grow=3, minpx=500)
        nrows = 3 if n == 'crow' else 4
        cw, ch = 288, (288 if n == 'crow' else 216)
        grid = [[None] * 4 for _ in range(nrows)]
        for c in cs:
            cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
            r, col = int(cy // ch), int(cx // cw)
            if r < nrows and col < 4:
                sp = crop(im, a, lab, c)
                old = grid[r][col]
                if old is None or sp.width * sp.height > old.width * old.height: grid[r][col] = sp
        miss = [(r, c) for r in range(nrows) for c in range(4) if grid[r][c] is None]
        if miss: print(n, 'missing', miss)
        frames[n] = grid
    CW = CH = 0
    for n, g in frames.items():
        for row in g:
            for sp in row:
                if sp: CW = max(CW, round(sp.width * SCALE[n]) + 2); CH = max(CH, round(sp.height * SCALE[n]) + 2)
    sheet = Image.new('RGBA', (CW * 4, CH * sum(len(g) for g in frames.values())), (0, 0, 0, 0)); rows = {}; y = 0
    for n, g in frames.items():
        rows[n] = y
        for r, row in enumerate(g):
            for c, sp in enumerate(row):
                if sp is None: continue
                f = scaled(sp, SCALE[n])
                x0 = c * CW + (CW - f.width) // 2
                yy = (y + r) * CH + CH - 1 - f.height
                sheet.alpha_composite(f, (x0, yy))
        y += len(g)
    sheet.save(os.path.join(DST, 'animals.png'))
    json.dump({'cell': [CW, CH], 'rows': rows}, open(os.path.join(DST, 'animals.json'), 'w'), indent=1)
    print('animals cell', CW, CH, rows)


# ------------------------------------------------------------------ Bram's real walk cycles
def bram():
    sheet = Image.open(os.path.join(DST, 'warren_people.png')).convert('RGBA')
    meta = json.load(open(os.path.join(DST, 'warren_people.json')))
    CW, CH = meta['cell']
    for who, f in (('bram_hood', 'bram_hood_walk_v2.png'), ('bram', 'bram_walk.png')):
        im = Image.open(os.path.join(SRC, 'walk', f)).convert('RGBA')
        a, lab, cs = comps(im, grow=3, minpx=900)
        cs.sort(key=lambda c: (c[1] + c[3]) / 2)
        rws, cur = [], [cs[0]]
        for c in cs[1:]:
            if abs((c[1] + c[3]) / 2 - np.mean([(d[1] + d[3]) / 2 for d in cur])) < 70: cur.append(c)
            else: rws.append(cur); cur = [c]
        rws.append(cur)
        if len(rws) != 3 or any(len(r) != 4 for r in rws):
            print('bram sheet', f, [len(r) for r in rws]); continue
        for r in rws: r.sort(key=lambda c: c[0])
        pics = [[crop(im, a, lab, c) for c in r] for r in rws]
        s = 46.0 / np.median([p.height for p in pics[0]])
        ri = meta['rows'].index(who)
        sheet.paste((0, 0, 0, 0), (0, ri * CH, sheet.width, (ri + 1) * CH))
        for d, r in enumerate(pics):                      # down, up, side
            for k, sp in enumerate(r):
                fsp = scaled(sp, s * (46.0 / 46.0))
                if d == 2: fsp = fsp.transpose(Image.FLIP_LEFT_RIGHT)   # the sheet keeps side poses facing right
                col = d * 4 + k
                sheet.alpha_composite(fsp, (col * CW + (CW - fsp.width) // 2, ri * CH + CH - 2 - fsp.height))
    sheet.save(os.path.join(DST, 'warren_people.png'))
    print('bram rows replaced')


if __name__ == '__main__':
    folk(); animals(); bram()
