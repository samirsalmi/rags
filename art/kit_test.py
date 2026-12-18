"""Test corner of the Warren built from the kit (art/source/kit/*.png).

Cuts every piece out of Mr.Salmi's sheets, scales them all by the same amount
(Bram is 46 px tall), makes the ground textures tile without seams, lays out a
corner with high ground, a retaining wall, stairs down and a market around a
fire, then lights it: a dark night base plus real light from the fire,
lanterns and windows, which lights the ground, the buildings and the people
the same way.

    python art/kit_test.py      -> art/kit_test.png (1x) and art/kit_test_zoom.png (2x crop)
"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, 'source', 'kit')
SCALE = 46 / 203            # Bram is 203 px tall on the props sheet
R = random.Random(4)


# ------------------------------------------------------------------ cutting pieces out
def load_rgba(name, white_bg=False):
    a = np.array(Image.open(os.path.join(KIT, name)).convert('RGBA'))
    if white_bg:   # a sheet with a white background instead of transparency
        rgb = a[..., :3].astype(int)
        light = (rgb.min(2) > 215) & (rgb.max(2) - rgb.min(2) < 25)
        lab, k = ndimage.label(light)
        edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
        a[..., 3] = np.where(np.isin(lab, list(edge)), 0, 255)
    return a


def pieces(a, min_px=800):
    """Every separate object on a sheet, left to right, top to bottom, as RGBA images."""
    al = a[..., 3] > 60
    lab, k = ndimage.label(ndimage.binary_closing(al, iterations=3))
    objs = ndimage.find_objects(lab)
    sz = ndimage.sum(al, lab, range(1, k + 1))
    out = []
    for i, (o, s) in enumerate(zip(objs, sz)):
        if s < min_px: continue
        crop = a[o].copy()
        crop[..., 3] = np.where(lab[o] == i + 1, crop[..., 3], 0)
        cy = (o[0].start + o[0].stop) // 2
        out.append(((cy // 400, o[1].start), Image.fromarray(crop)))
    out.sort(key=lambda t: t[0])
    return [im for _, im in out]


def shrink(im, s=SCALE):
    w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
    a = np.array(im.resize((w, h), Image.LANCZOS))
    a[..., 3] = np.where(a[..., 3] > 120, 255, 0)
    return Image.fromarray(a)


# ------------------------------------------------------------------ seamless ground
def seamless(tex):
    """Make a texture tile: blend it with itself shifted by half, hiding the old
    edges behind the middle of the shifted copy. The mask is dithered, not
    blurred, so the pixels stay crisp."""
    a = np.array(tex).astype(float)
    h, w = a.shape[:2]
    sh = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
    yy, xx = np.mgrid[0:h, 0:w]
    m = np.minimum(np.minimum(xx, w - 1 - xx) / (w * 0.25), np.minimum(yy, h - 1 - yy) / (h * 0.25))
    m = np.clip(m, 0, 1)
    dither = np.random.default_rng(3).random((h, w))
    keep = m > dither
    out = np.where(keep[..., None], a, sh)
    return Image.fromarray(out.astype(np.uint8))


def ground_textures():
    g = load_rgba('ground.png')
    al = g[..., 3] > 60
    lab, k = ndimage.label(ndimage.binary_closing(al, iterations=2))
    objs = sorted([o for o, s in zip(ndimage.find_objects(lab), ndimage.sum(al, lab, range(1, k + 1))) if s > 5000],
                  key=lambda o: (o[0].start // 300, o[1].start))
    tiles = {}
    names = ['cobble', 'dirt', 'planks', 'grass']
    for name, o in zip(names, objs[:4]):
        y0, y1, x0, x1 = o[0].start + 14, o[0].stop - 14, o[1].start + 14, o[1].stop - 14     # skip the ragged rim
        crop = Image.fromarray(g[y0:y1, x0:x1])
        t = crop.resize((72, 72), Image.LANCZOS).convert('RGB')        # 72 px; stones come out ~8 px, in scale with the props
        tiles[name] = seamless(t)
    wall_o, stairs_o = objs[4], objs[5]
    wall = Image.fromarray(g[wall_o[0].start:wall_o[0].stop, wall_o[1].start + 10:wall_o[1].stop - 10])
    stairs = Image.fromarray(g[stairs_o])
    return tiles, wall, stairs


def fill(canvas, tex, mask):
    """Paint a tiling texture wherever mask is True."""
    t = np.array(tex)
    th, tw = t.shape[:2]
    H, W = mask.shape
    reps = np.tile(t, (H // th + 1, W // tw + 1, 1))[:H, :W]
    canvas[mask] = reps[mask][:, :3]


# ------------------------------------------------------------------ the scene
W, H = 640, 400
LEDGE = 128                 # the high ground ends here; the wall face drops below it


def build():
    tiles, wall_src, stairs_src = ground_textures()
    props = pieces(load_rgba('props.png'))
    shacks = pieces(load_rgba('shacks.png'), 5000)
    fences = pieces(load_rgba('fences.png'), 3000)
    P = [shrink(p) for p in props]
    # props sheet order: row 1 Bram, campfire, red stall, blue stall, green stall; row 2 crate, fruit crate, barrel, water barrel, sacks, bench, lantern post unlit, lit
    bram, fire, stall_r, stall_b, stall_g = P[0:5]
    crate, fcrate, barrel, wbarrel, sacks, bench, post_off, post_on = P[5:13]
    S = [shrink(s) for s in shacks]
    F = [shrink(f, SCALE * 0.8) for f in fences]       # palisades a little lower than a man and a half
    # fence sheet: straight, vertical, outside corner, inside corner, post, broken left, broken right, handrail
    fence_h, fence_post, handrail = F[0], F[4], F[-1]

    wall = shrink(Image.fromarray(np.array(wall_src)), SCALE)
    stairs = shrink(Image.fromarray(np.array(stairs_src)), SCALE * 1.05)
    WALL_H = wall.height

    base = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    high = yy < LEDGE + 10
    low = yy >= LEDGE + WALL_H - 6
    fill(base, tiles['dirt'], high)
    # a cobbled path along the top, and the market's cobbles below
    fill(base, tiles['cobble'], high & (yy > 70))
    fill(base, tiles['cobble'], low)
    # grass in the corners of the low ground, planks along the bottom like the start of a boardwalk
    gmask = low & (((xx < 70) & (yy > 300)) | ((xx > 590) & (yy < 260)))
    fill(base, tiles['grass'], gmask)
    fill(base, tiles['planks'], low & (yy > 368))
    img = Image.fromarray(base).convert('RGBA')

    # the retaining wall along the ledge, with a gap for the stairs
    SX = 300
    x = -R.randrange(0, 40)
    while x < W:
        img.alpha_composite(wall, (x, LEDGE - 8))
        x += wall.width - 6
    gap = Image.new('RGBA', (stairs.width, WALL_H + 10), (0, 0, 0, 0))
    img.paste(Image.fromarray(np.array(img)[LEDGE - 8:LEDGE + WALL_H, SX:SX + stairs.width]), (SX, LEDGE - 8))
    a = np.array(img)
    # stairs: cut into the wall
    img.alpha_composite(stairs, (SX, LEDGE + WALL_H - stairs.height + 2))

    items = []       # (sprite, x, y_feet, solid footprint) drawn in order of y_feet
    def put(sp, cx, fy, name=''):
        items.append((sp, int(cx - sp.width / 2), int(fy - sp.height), fy, name))

    # high ground: shacks along the back, fences at the edge of the ledge, handrails by the stairs
    put(S[0], 90, 110, 'shack_s'); put(S[1], 215, 116, 'shack_m'); put(S[2], 470, 118, 'shack_t')
    put(barrel, 150, 112); put(crate, 268, 114); put(sacks, 560, 116)
    put(post_on, 340, 104, 'lantern')
    fx = 0
    while fx < W:
        if not (SX - 30 < fx < SX + stairs.width + 4):
            put(fence_h, fx + fence_h.width / 2, LEDGE + 6)
        fx += fence_h.width - 4
    put(fence_post, SX - 6, LEDGE + 6); put(fence_post, SX + stairs.width + 6, LEDGE + 6)

    # the market below
    put(fire, 330, 300, 'fire')
    put(stall_r, 120, 262, 'stall'); put(stall_b, 540, 268, 'stall'); put(stall_g, 170, 372, 'stall')
    put(bench, 270, 330); put(bench, 400, 270)
    put(barrel, 470, 352); put(wbarrel, 488, 362); put(fcrate, 600, 360); put(crate, 40, 230)
    put(sacks, 610, 300)
    put(post_on, 250, 236, 'lantern'); put(post_on, 452, 300, 'lantern'); put(post_off, 76, 330)

    # people: Bram from the cast sheet, Mags and Hob by the fire
    sys.path.insert(0, HERE)
    import json
    sheet = Image.open(os.path.join(HERE, '..', 'godot', 'assets', 'sprites', 'warren_people.png'))
    meta = json.load(open(os.path.join(HERE, '..', 'godot', 'assets', 'sprites', 'warren_people.json')))
    CW, CH = meta['cell']
    def person(who, d='down', n=0, flip=False):
        row = meta['rows'].index(who); st, cnt = meta['frames'][who][d]
        fr = sheet.crop(((st + n % cnt) * CW, row * CH, (st + n % cnt + 1) * CW, (row + 1) * CH))
        return fr.transpose(Image.FLIP_LEFT_RIGHT) if flip else fr
    for who, d, cx, fy, fl in [('bram_hood', 'side', 286, 312, False), ('mags', 'side', 376, 306, True),
                               ('hob', 'down', 340, 340, False), ('woman', 'down', 520, 300, False), ('boy', 'down', 210, 300, False)]:
        sp = person(who, d, 0, fl)
        items.append((sp, int(cx - CW / 2), int(fy - CH + 2), fy, 'person'))

    # contact shadows, then everything in depth order
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for sp, x, y, fy, name in items:
        a = np.array(sp)[..., 3] > 0
        cols = np.nonzero(a.any(0))[0]
        if not len(cols): continue
        w = (cols[-1] - cols[0]) * 0.9
        sh = Image.new('L', (int(w) + 8, 10), 0)
        from PIL import ImageDraw
        ImageDraw.Draw(sh).ellipse([0, 0, int(w) + 7, 9], fill=120)
        sh = sh.filter(ImageFilter.GaussianBlur(2))
        shadow.paste((8, 5, 4, 255), (int(x + cols[0] + (cols[-1] - cols[0]) / 2 - w / 2 - 4), int(fy - 5)), sh)
    img.alpha_composite(shadow)
    emissive = np.zeros((H, W), float)
    for sp, x, y, fy, name in sorted(items, key=lambda t: t[3]):
        img.alpha_composite(sp, (x, y))
        # glowing pixels (fire, flames, lit windows and lanterns) shine through the dark
        s = np.array(sp).astype(float)
        hot = (s[..., 3] > 0) & (s[..., 0] > 170) & (s[..., 0] - s[..., 2] > 70) & (s[..., 1] > 90)
        ys, xs = np.nonzero(hot)
        ok = (ys + y >= 0) & (ys + y < H) & (xs + x >= 0) & (xs + x < W)
        emissive[ys[ok] + y, xs[ok] + x] = 1.0

    # ------------------------------------------------------------------ lighting
    lights = [(330, 288, 210, (1.0, 0.62, 0.30), 1.4)]             # the fire
    for sp, x, y, fy, name in items:
        if name == 'lantern': lights.append((x + sp.width * 0.75, y + sp.height * 0.45, 95, (1.0, 0.70, 0.38), 1.0))
        if name == 'stall': lights.append((x + sp.width * 0.5, y + sp.height * 0.4, 55, (1.0, 0.72, 0.40), 0.5))
        if name.startswith('shack'): lights.append((x + sp.width * 0.5, y + sp.height * 0.7, 70, (1.0, 0.70, 0.40), 0.55))
    amb = np.array([0.30, 0.31, 0.44])
    light = np.ones((H, W, 3)) * amb
    for lx, ly, r, c, s in lights:
        d = np.sqrt((xx - lx) ** 2 + ((yy - ly) * 1.3) ** 2)
        f = np.clip(1 - d / r, 0, 1) ** 1.8
        light += f[..., None] * np.array(c) * s
    light = np.clip(light, 0, 1.3)
    rgb = np.array(img)[..., :3].astype(float)
    lit = rgb * light
    em = emissive[..., None]
    lit = lit * (1 - em) + rgb * em * 1.05                        # glowing pixels keep their full brightness
    glow = ndimage.gaussian_filter(emissive, 6)[..., None]
    lit += glow * np.array([255, 150, 60]) * 0.55                 # a soft halo round each flame
    out = Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8))
    return out


if __name__ == '__main__':
    im = build()
    im.save(os.path.join(HERE, 'kit_test.png'))
    im.crop((190, 170, 430, 305)).resize((960, 540), Image.NEAREST).save(os.path.join(HERE, 'kit_test_zoom.png'))
    print('ok')
