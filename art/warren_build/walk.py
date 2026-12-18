import numpy as np
from PIL import Image
from scipy import ndimage
import build5, terrain4
from build5 import ITEMS, GROUND
W, H = terrain4.W, terrain4.H

def footprint():
    F = np.zeros((H, W), bool)
    for it in ITEMS:
        if it['name'] == 'person': continue
        a = np.array(it['im'])[..., 3] > 0
        h = a.shape[0]; n = min(16, max(6, int(h * 0.22)))
        if it['name'] in ('house', 'workshop', 'dome', 'wren', 'tower', 'gate', 'stall', 'furnace'): n = h - 4 if it['name'] != 'stall' else int(h * 0.7)
        if it['name'] == 'noglow' and h < 30: n = 6
        sub = a[h - n:]
        ys, xs = np.nonzero(sub); ys = ys + it['y'] + h - n; xs = xs + it['x']
        ok = (ys >= 0) & (ys < H) & (xs >= 0) & (xs < W); F[ys[ok], xs[ok]] = True
    return F

def compute(stair_boxes):
    E, face, cap = GROUND['E'], GROUND['face'], GROUND['cap']
    town = terrain4.poly_mask(terrain4.TOWN)
    gate = np.zeros((H, W), bool); gate[20:130, 712:772] = True
    M = GROUND['M']
    gully = (E == 1) & town & (M == 'dark')
    ground = (E >= 1) & (town | gate) & ~gully
    edge = ndimage.binary_dilation(face, iterations=9) & ~face | face
    block = footprint(); block = ndimage.binary_dilation(block, iterations=2)
    walk = ground & ~edge & ~block
    # the capstone rim: the player may stand on it, but not on its outer 8px
    walk = ndimage.binary_erosion(walk, iterations=7, border_value=0)
    for x0, x1, y0, y1 in stair_boxes:              # the flight itself, and a landing at each end
        w = x1 - x0; walk[y0 - 12:y1 + 14, x0 + int(w * .3):x1 - int(w * .3)] = True
    pl = np.isin(GROUND['M'], ['planks', 'broken']) & (E == 1)
    walk |= ndimage.binary_erosion(pl & ~block, iterations=5, border_value=0)
    walk[320:356, 1190:1536] = True                    # East Street out over the bridge
    walk[16:128, 728:758] = True                       # under the gate arch
    return walk, block, edge

if __name__ == '__main__':
    base, E, M, face, cap, sb = terrain4.build_ground()
    lit, day, E = build5.render()
    # stair boxes after render come from build_ground inside render; recompute
    walk, block, edge = compute(GROUND['sb'] if 'sb' in GROUND else sb)
    np.save('walk.npy', walk)
    lab, n = ndimage.label(walk)
    sizes = ndimage.sum(walk, lab, range(1, n + 1)); order = np.argsort(sizes)[::-1]
    print('components', n, [int(sizes[i]) for i in order[:8]])
