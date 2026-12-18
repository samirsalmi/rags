"""The second kit (walls, stairs, quay, terrace and row houses, fillers, ground), cut and colour-matched."""
import numpy as np
from PIL import Image
from scipy import ndimage
D = '/home/claude/work/newkit'
FIG = 159                       # the hooded figure on these sheets
S = 46 / FIG                    # so Bram is 46 px
# brightness/tint per sheet so the stone matches the old kit (target stone mean ~ (60, 55, 54))
GAIN = {'walls': (0.70, 0.64, 0.70), 'walls_fix': (0.70, 0.64, 0.70), 'stairs': (0.70, 0.64, 0.70), 'quay': (0.74, 0.68, 0.74),
        'terrace_houses': (0.95, 0.92, 0.95), 'rows': (0.92, 0.90, 0.93), 'rows2': (0.92, 0.90, 0.93),
        'fillers': (0.85, 0.82, 0.85), 'textures': (0.95, 0.92, 0.95), 'patches': (0.92, 0.90, 0.92)}
ROWS = {'walls': 280, 'walls_fix': 2000, 'stairs': 390, 'quay': 280, 'terrace_houses': 400, 'rows': 380, 'rows2': 380,
        'fillers': 200, 'textures': 330, 'patches': 250}
_c = {}
def sheet(name, min_px=600, close=3):
    k = (name, min_px)
    if k in _c: return _c[k]
    a = np.array(Image.open(f'{D}/{name}.png').convert('RGBA')).astype(np.float32)
    g = np.array(GAIN.get(name, (1, 1, 1)), np.float32)
    a[..., :3] = np.clip(a[..., :3] * g, 0, 255)
    a = a.astype(np.uint8)
    al = a[..., 3] > 60
    lab, n = ndimage.label(ndimage.binary_closing(al, iterations=close))
    objs = ndimage.find_objects(lab); sz = ndimage.sum(al, lab, range(1, n + 1))
    out = [(o, i + 1) for i, (o, s) in enumerate(zip(objs, sz)) if s >= min_px]
    rh = ROWS[name]
    out.sort(key=lambda t: ((t[0][0].start + t[0][0].stop) // 2 // rh, t[0][1].start))
    ps = []
    for o, i in out:
        crop = a[o].copy(); crop[..., 3] = np.where(lab[o] == i, crop[..., 3], 0)
        ps.append(Image.fromarray(crop))
    _c[k] = ps
    return ps
def shrink(im, s=S):
    W, H = max(1, round(im.width * s)), max(1, round(im.height * s))
    a = np.array(im.resize((W, H), Image.LANCZOS)); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return Image.fromarray(a)
