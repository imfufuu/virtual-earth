#!/usr/bin/env python3
"""Conform a generated panorama to 2:1 and soften its longitude wrap seam."""
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

def edge_rows(arr):
    # Smooth the colour correction vertically so it cannot create streaks.
    out=[]
    for c in range(3):
        band=Image.fromarray(np.uint8(np.clip(arr[:,c:c+1],0,255)),'L')
        out.append(np.asarray(band.filter(ImageFilter.GaussianBlur(18)),dtype=np.float64))
    return np.concatenate(out,axis=1)

def finish(src,dst,size=(4096,2048)):
    im=Image.open(src).convert('RGB')
    if im.size != size:
        im=im.resize(size,Image.Resampling.LANCZOS)
    a=np.asarray(im,dtype=np.float64)
    h,w,_=a.shape
    # Match low-frequency colour/exposure across the longitude wrap.
    band=768
    left=a[:,:band].copy(); right=a[:,-band:][:,::-1].copy()
    delta=(right[:,0]-left[:,0])/2
    delta=edge_rows(delta)
    x=np.arange(band)[None,:,None]
    weight=(1-x/band)**2
    a[:,:band]=np.clip(left+delta[:,None,:]*weight,0,255)
    a[:,-band:]=np.clip((right-delta[:,None,:]*weight)[:,::-1],0,255)
    # A narrow cross-fade hides any residual hard pixel discontinuity.
    n=24
    left=a[:,:n].copy(); right=a[:,-n:][:,::-1].copy()
    alpha=np.linspace(.5,0,n)[None,:,None]
    a[:,:n]=left*(1-alpha)+right*alpha
    a[:,-n:]=(right*(1-alpha)+left*alpha)[:,::-1]
    out=Image.fromarray(np.uint8(np.clip(a,0,255)))
    # A 360 camera's nadir is a single close-focus point and often softens.
    # A short optical falloff hides equirectangular stretching without a logo.
    soft=np.asarray(out.filter(ImageFilter.GaussianBlur(9)),dtype=np.float64)
    cap=144
    yy=np.arange(h)[:,None,None]
    alpha=np.clip((yy-(h-cap))/cap,0,1)**1.6
    a=a*(1-alpha)+soft*alpha
    out=Image.fromarray(np.uint8(np.clip(a,0,255)))
    out.save(dst,quality=92,subsampling=0,optimize=True,progressive=True)

if __name__=='__main__':
    finish(ROOT/'assets/panos/ochre-mirror.jpg',ROOT/'assets/panos/ochre-mirror.jpg')
