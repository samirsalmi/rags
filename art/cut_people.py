"""Cut the Warren cast into the game sheet godot/assets/sprites/warren_people.png.

Main source: source/warren_cast_named.png, Mr.Salmi's sheet grouped by name
(checkerboard drawn into the picture, removed here). It has fronts and sides;
back views for Bram, Hob, Nell and Sim come from the first generated sheet,
source/warren_cast_generated.png, which is in the same style.

Everyone is scaled so Bram is 46 px tall, his size in Mr.Salmi's reference
on the Warren map (source/warren_map_walkable.png).
"""
import os, json
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
BRAM_PX = 46

# ---------------------------------------------------------------- the named sheet
def named_sheet():
    a = np.array(Image.open(os.path.join(HERE, 'source', 'warren_cast_named.png')).convert('RGB')).astype(int)
    light = (a.min(2) > 170) & (a.max(2) - a.min(2) < 28)          # the drawn checkerboard
    lab, k = ndimage.label(light)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    fg = ndimage.binary_opening(~np.isin(lab, list(edge)), iterations=1)
    return np.dstack([a.astype(np.uint8), (fg * 255).astype(np.uint8)])

GX = [(33, 347), (420, 733), (800, 1127), (1187, 1513)]           # each name's column of the sheet
BANDS = [[(50, 160), (163, 260), (263, 357)], [(396, 507), (510, 600), (607, 704)], [(753, 853), (856, 996)]]
NAMES = [['bram_hood', 'bram', 'mags', 'hob'], ['nell', 'sim', 'brack', 'wren'], ['old_man', 'woman', 'boy', 'merchant']]

def cells(rgba):
    fg = rgba[..., 3] > 0
    out = {}
    for gr, bands in enumerate(BANDS):
        for gc, (x0, x1) in enumerate(GX):
            rows = []
            for (y0, y1) in bands:
                sub = fg[y0:y1, x0:x1]
                pr = sub.sum(0) > 0
                sp, i = [], 0
                while i < len(pr):
                    if pr[i]:
                        j = i
                        while j < len(pr) and pr[j]: j += 1
                        sp.append((i, j)); i = j
                    else: i += 1
                m = []
                for s in sp:
                    if m and s[0] - m[-1][1] < 4: m[-1] = (m[-1][0], s[1])
                    else: m.append(s)
                m = sorted(sorted(m, key=lambda s: s[1] - s[0])[-4:])
                row = []
                for (c0, c1) in m:
                    cs = sub[:, c0:c1]
                    lab, k = ndimage.label(ndimage.binary_dilation(cs, iterations=1))
                    big = np.argmax(ndimage.sum(cs, lab, range(1, k + 1))) + 1
                    keep = (lab == big) & cs
                    ys, xs = np.nonzero(keep)
                    crop = rgba[y0 + ys.min():y0 + ys.max() + 1, x0 + c0 + xs.min():x0 + c0 + xs.max() + 1].copy()
                    crop[..., 3] = np.where(keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1], crop[..., 3], 0)
                    row.append(Image.fromarray(crop))
                rows.append(row)
            out[NAMES[gr][gc]] = rows
    return out

# ---------------------------------------------------------------- back views from the first sheet
def old_backs():
    import cut_generated as cg
    get = lambda n, r, c: cg.im.crop(cg.out[n][r][c])
    return {
        'bram_hood': [get('bram_hood', 1, i) for i in range(4)],
        'bram':      [get('bram', 1, i) for i in range(4)],
        'hob':       [get('hob', 2, i) for i in range(3)],
        'nell':      [get('nell', 1, 2)],
    }, 100.0     # Bram's height on that sheet

# which poses face which way; 'L' = faces left (flipped so side poses face right)
PICK = {
    'bram_hood': dict(down=[(0, i) for i in range(4)], up='old', side=[(2, i) for i in range(4)]),
    'bram':      dict(down=[(0, i) for i in range(4)], up='old', side=[(2, i) for i in range(4)]),
    'mags':      dict(down=[(0, i) for i in range(4)], up=[], side=[(2, i) for i in range(4)]),
    'hob':       dict(down=[(0, i) for i in range(4)], up='old', side=[(2, i) for i in range(4)]),
    'nell':      dict(down=[(0, i) for i in range(4)], up='old', side=[(2, i) for i in range(4)]),
    'sim':       dict(down=[(0, i) for i in range(4)], up=[(2, 0), (2, 1), (2, 2)], side=[(1, i) for i in range(4)]),
    'brack':     dict(down=[(0, i) for i in range(4)], up=[], side=[(2, i) for i in range(4)]),
    'wren':      dict(down=[(0, i) for i in range(4)], up=[], side=[(2, 0), (2, 1), (2, 2)]),
    'old_man':   dict(down=[(0, i) for i in range(4)], up=[(1, 1), (1, 2)], side=[(1, 0)]),
    'woman':     dict(down=[(0, i) for i in range(4)], up=[], side=[]),
    'boy':       dict(down=[(0, 0), (0, 1), (0, 2), (1, 1)], up=[(0, 3), (1, 3)], side=[]),
    'merchant':  dict(down=[(0, i) for i in range(4)], up=[], side=[]),
}
ORDER = list(PICK)
CW, CH = 48, 56

def shrink(sp, scale):
    nw, nh = max(1, round(sp.width * scale)), max(1, round(sp.height * scale))
    a = np.array(sp.resize((nw, nh), Image.LANCZOS))
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return Image.fromarray(a)

def build():
    rgba = named_sheet()
    C = cells(rgba)
    bram_h = np.median([im.height for im in C['bram_hood'][0]])
    scale = BRAM_PX / bram_h
    backs, old_h = old_backs()
    sheet = Image.new('RGBA', (CW * 12, CH * len(ORDER)), (0, 0, 0, 0))
    meta = {}
    for ri, name in enumerate(ORDER):
        p = PICK[name]; col = 0; meta[name] = {}
        # every pose of a person is as tall as their front pose (the sheet draws some rows smaller)
        tall = np.median([C[name][r][c].height for (r, c) in p['down']]) * scale
        fit = lambda im: shrink(im, tall / im.height)
        for d in ('down', 'up', 'side'):
            if p[d] == 'old':
                frames = [fit(s) for s in backs[name]]
            else:
                frames = [fit(C[name][r][c]) for (r, c) in (p[d] or p['down'])]
                if d == 'side' and p[d]:
                    frames = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in frames]     # every side pose on the sheet faces left
            start = col
            for f in frames[:4]:
                x = col * CW + (CW - f.width) // 2
                y = ri * CH + CH - 2 - f.height
                sheet.alpha_composite(f, (x, max(ri * CH, y)))
                col += 1
            meta[name][d] = [start, col - start]
    dst = os.path.join(HERE, '..', 'godot', 'assets', 'sprites')
    sheet.save(os.path.join(dst, 'warren_people.png'))
    json.dump({'cell': [CW, CH], 'rows': ORDER, 'frames': meta}, open(os.path.join(dst, 'warren_people.json'), 'w'), indent=1)
    return sheet

if __name__ == '__main__':
    s = build(); print('sheet', s.size)
