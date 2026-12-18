"""Cut the generated Warren cast sheet (source/warren_cast_generated.png) into
the game sheet godot/assets/sprites/warren_people.png and its frame list.

Finds every pose, skips the large portraits, groups poses into each character's
rows, then scales them so Bram is 32 px tall, like the doors on the Warren map.
"""
from PIL import Image, ImageDraw
import numpy as np, json
from scipy import ndimage
import os
im=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'source', 'warren_cast_generated.png')); a=np.array(im); A=a[...,3]>60
S=1536/1152
G={'bram_hood':(0,0,302,262),'bram':(302,0,592,262),'mags':(592,0,880,262),'hob':(880,0,1152,262),
   'nell':(0,262,302,548),'sim':(302,262,580,548),'brack':(580,262,872,548),'wren':(872,262,1152,548),
   'old_man':(0,548,280,768),'laundress':(280,548,575,768),'boy':(575,548,860,768),'seller':(860,548,1152,768)}
PORT=[(238,72,303,200),(538,90,592,200),(808,62,880,210),(1068,42,1140,198),(237,322,298,452),(498,302,555,415),(777,305,850,445),(1078,312,1138,462),(1068,592,1140,725)]
A=A.copy()
for (x0,y0,x1,y1) in PORT: A[int(y0*S):int(y1*S),int(x0*S):int(x1*S)]=False
lab,k=ndimage.label(ndimage.binary_closing(A,iterations=2))
objs=ndimage.find_objects(lab); szs=ndimage.sum(A,lab,range(1,k+1))
bx=[(o[1].start,o[0].start,o[1].stop,o[0].stop) for o,s in zip(objs,szs) if s>500]
H0=100; W0=62
def split(b):
    bw,bh=b[2]-b[0],b[3]-b[1]; s2=A[b[1]:b[3],b[0]:b[2]]
    if bw>1.75*W0 and bh<1.6*H0:
        pr=s2.sum(0).astype(float); lo=int(bw*0.3); hi=int(bw*0.7); c=lo+int(np.argmin(pr[lo:hi]))
        return split((b[0],b[1],b[0]+c,b[3]))+split((b[0]+c,b[1],b[2],b[3]))
    if bh>1.6*H0 and bw<=1.75*W0:
        pr=s2.sum(1).astype(float); lo=int(bh*0.3); hi=int(bh*0.7); c=lo+int(np.argmin(pr[lo:hi]))
        return split((b[0],b[1],b[2],b[1]+c))+split((b[0],b[1]+c,b[2],b[3]))
    if bw>1.75*W0 and bh>1.6*H0:
        pr=s2.sum(0).astype(float); lo=int(bw*0.3); hi=int(bw*0.7); c=lo+int(np.argmin(pr[lo:hi]))
        return split((b[0],b[1],b[0]+c,b[3]))+split((b[0]+c,b[1],b[2],b[3]))
    return [b]
fin=[]
for b in bx: fin+=split(b)
tight=[]
for b in fin:
    s2=A[b[1]:b[3],b[0]:b[2]]; ys,xs=np.nonzero(s2)
    if len(ys)<400: continue
    tight.append((b[0]+xs.min(),b[1]+ys.min(),b[0]+xs.max()+1,b[1]+ys.max()+1))
res={n:[] for n in G}
for b in tight:
    cx,cy=(b[0]+b[2])/2/S,(b[1]+b[3])/2/S
    for n,(x0,y0,x1,y1) in G.items():
        if x0<=cx<x1 and y0<=cy<y1: res[n].append(b)
out={}
for n,bs in res.items():
    hs=np.median([b[3]-b[1] for b in bs])
    portrait=[b for b in bs if (b[3]-b[1])>1.4*hs]
    bs=[b for b in bs if b not in portrait]
    bs.sort(key=lambda b:(b[1]+b[3])/2)
    rows=[]
    for b in bs:
        cy=(b[1]+b[3])/2
        if rows and abs(cy-np.mean([(r[1]+r[3])/2 for r in rows[-1]]))<0.45*hs: rows[-1].append(b)
        else: rows.append([b])
    out[n]=[sorted(r) for r in rows]
    print(n,[len(r) for r in rows],'portrait',len(portrait), int(hs))
# ---------------------------------------------------------------- build the game sheet
# Which poses face which way, read off the generated sheet. 'L' = the pose faces
# left (flipped so every side pose faces right in the game sheet).
PICK = {
    'bram_hood': dict(down=[(0, i) for i in range(4)], up=[(1, i) for i in range(4)], side=[(2, i) for i in range(4)], side_faces='L'),
    'bram':      dict(down=[(0, i) for i in range(4)], up=[(1, i) for i in range(4)], side=[(2, i) for i in range(4)], side_faces='L'),
    'mags':      dict(down=[(0, i) for i in range(4)], up=[], side=[(1, i) for i in range(4)], side_faces='L'),
    'hob':       dict(down=[(0, i) for i in range(3)], up=[(2, i) for i in range(3)], side=[(1, 1), (1, 2)], side_faces='R'),
    'nell':      dict(down=[(0, i) for i in range(4)], up=[(1, 2)], side=[(2, i) for i in range(4)], side_faces='L'),
    'sim':       dict(down=[(0, i) for i in range(3)], up=[(1, i) for i in range(3)], side=[(2, 3)], side_faces='R'),
    'brack':     dict(down=[(1, i) for i in range(3)], up=[], side=[(0, i) for i in range(3)], side_faces='L'),
    'wren':      dict(down=[(2, i) for i in range(3)], up=[], side=[(1, i) for i in range(3)], side_faces='L'),
    'old_man':   dict(down=[(0, i) for i in range(4)], up=[(1, 1), (1, 2)], side=[(1, 0)], side_faces='L'),
    'laundress': dict(down=[(0, i) for i in range(4)], up=[], side=[], side_faces='L'),
    'boy':       dict(down=[(0, 0), (0, 1), (0, 2), (1, 0)], up=[(0, 3), (1, 3)], side=[], side_faces='L'),
    'seller':    dict(down=[(0, 0), (0, 1)], up=[], side=[(1, 2)], side_faces='L'),
}
SCALE = 32 / 100          # Bram is about 100 px tall on the generated sheet; 32 px in the game, like the map's doors
CW, CH = 40, 48           # one cell
ORDER = list(PICK)

def cut(name, r, c):
    b = out[name][r][c]
    sp = im.crop(b)
    # keep only this sprite's own pixels (a neighbour's can poke into the box)
    m = np.array(sp)[..., 3] > 60
    lab2, k2 = ndimage.label(ndimage.binary_dilation(m, iterations=2))
    if k2 > 1:
        big = np.argmax(ndimage.sum(m, lab2, range(1, k2 + 1))) + 1
        a2 = np.array(sp); a2[lab2 != big] = 0; sp = Image.fromarray(a2)
    w, h = sp.size
    nw, nh = max(1, round(w * SCALE)), max(1, round(h * SCALE))
    sm = sp.resize((nw, nh), Image.LANCZOS)
    a3 = np.array(sm); al = a3[..., 3]
    a3[..., 3] = np.where(al > 110, 255, 0)
    return Image.fromarray(a3)

sheet = Image.new('RGBA', (CW * 12, CH * len(ORDER)), (0, 0, 0, 0))
meta = {}
for ri, name in enumerate(ORDER):
    p = PICK[name]
    col = 0; meta[name] = {}
    for d in ('down', 'up', 'side'):
        frames = p[d] or p['down']
        start = col
        for (r, c) in frames[:4]:
            sp = cut(name, r, c)
            if d == 'side' and p[d] and p['side_faces'] == 'L': sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            x = col * CW + (CW - sp.width) // 2
            y = ri * CH + CH - 2 - sp.height
            sheet.alpha_composite(sp, (x, max(ri * CH, y)))
            col += 1
        meta[name][d] = [start, col - start]
import os
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot', 'assets', 'sprites')
sheet.save(os.path.join(dst, 'warren_people.png'))
json.dump({'cell': [CW, CH], 'rows': ORDER, 'frames': meta}, open(os.path.join(dst, 'warren_people.json'), 'w'), indent=1)
print('sheet', sheet.size)
