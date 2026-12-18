import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
import build2, build5, walk, terrain4
from build5 import GROUND, ITEMS
build5.CAST[:] = []                       # the game draws its own people
lit, day, E = build5.render()
walk.GROUND, walk.ITEMS = GROUND, ITEMS
w, block, edge = walk.compute(GROUND['sb'])
lab, n = ndimage.label(w); sz = ndimage.sum(w, lab, range(1, n + 1))
main = lab == (1 + int(np.argmax(sz)))
REPO = '/home/claude/samirsalmi/rags/godot/assets/maps'
lit.save(f'{REPO}/warren_ground.png')
Image.fromarray((main * 255).astype(np.uint8), 'L').save(f'{REPO}/warren_walk.png')
L = np.clip(build2.LAST_LIGHT / 1.35, 0, 1)
Image.fromarray((L * 255).astype(np.uint8)).save(f'{REPO}/warren_light.png')
d, (iy, ix) = ndimage.distance_transform_edt(~main, return_indices=True)
def snap(x, y): return int(ix[y, x]), int(iy[y, x])
want = dict(start=(772, 512), north=(742, 104), travel=(806, 524), mags=(712, 506), hob=(340, 262), nell=(214, 770),
            sim=(262, 880), brack=(770, 128), wren=(270, 560))
out = {k: snap(*v) for k, v in want.items()}
print(json.dumps(out))
json.dump(out, open('snap.json', 'w'))
