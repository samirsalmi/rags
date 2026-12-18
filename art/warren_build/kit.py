"""Shared kit loading: every sheet cut into pieces, in the same order as the numbered inventory."""
import os, numpy as np
from PIL import Image
from scipy import ndimage
KIT='/home/claude/samirsalmi/rags/art/source/kit'
_c={}
def sheet(name):
    if name not in _c:
        a=np.array(Image.open(f'{KIT}/{name}.png').convert('RGBA'))
        al=a[...,3]>60
        lab,k=ndimage.label(ndimage.binary_closing(al,iterations=3))
        objs=ndimage.find_objects(lab); sz=ndimage.sum(al,lab,range(1,k+1))
        out=[(o,i+1) for i,(o,s) in enumerate(zip(objs,sz)) if s>=1500]
        out.sort(key=lambda t:((t[0][0].start+t[0][0].stop)//2//400, t[0][1].start))
        ps=[]
        for o,i in out:
            crop=a[o].copy(); crop[...,3]=np.where(lab[o]==i,crop[...,3],0)
            ps.append(Image.fromarray(crop))
        _c[name]=ps
    return _c[name]
def piece(name,i): return sheet(name)[i]
def shrink(im, s=None, h=None, w=None):
    if h: s=h/im.height
    if w: s=w/im.width
    W,H=max(1,round(im.width*s)),max(1,round(im.height*s))
    a=np.array(im.resize((W,H),Image.LANCZOS)); a[...,3]=np.where(a[...,3]>120,255,0)
    return Image.fromarray(a)
