"""The Warren's light map, worked out from the painting itself: how bright and
what colour the light is at each spot, blurred so it changes smoothly. People
on the map are tinted by it, so they darken in the alleys and warm by the fire.
Writes godot/assets/maps/warren_light.png (the game multiplies it by 1.35)."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
a = np.array(Image.open(os.path.join(HERE, 'source', 'warren_map_hd.png')).convert('RGB')).astype(float) / 255
b = np.dstack([ndimage.gaussian_filter(a[..., i], 14) for i in range(3)])
lum = b.mean(2, keepdims=True)
ref = np.percentile(lum, 97)                    # the brightest lamp-lit ground counts as full light
level = np.clip(lum / ref, 0.38, 1.0)          # never pitch black: people stay readable
hue = b / np.maximum(lum, 1e-3)                 # the light's colour, kept gentle
hue = 1 + (hue - 1) * 0.35
light = np.clip(level * hue, 0, 1.35) / 1.35
Image.fromarray((light * 255).astype('uint8')).save(os.path.join(HERE, '..', 'godot', 'assets', 'maps', 'warren_light.png'))
print('ok')
