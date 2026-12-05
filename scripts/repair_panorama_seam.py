#!/usr/bin/env python3
"""Repair the longitude-wrap seam of an equirectangular panorama.

A narrow colour cross-fade cannot join different terrain. This uses a
1024-pixel overlap and five-band Laplacian blending, then restores the
4096x2048 delivery size. Run once on the finished panorama, not repeatedly.
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def pyramid_blend(a, b, mask, levels=5):
    a = a.astype(np.float32)/255
    b = b.astype(np.float32)/255
    mask = mask.astype(np.float32)
    ga, gb, gm = [a], [b], [mask]
    for _ in range(levels):
        size = (max(1, a.shape[1]//2), max(1, a.shape[0]//2))
        a = cv2.resize(a, size, interpolation=cv2.INTER_AREA)
        b = cv2.resize(b, size, interpolation=cv2.INTER_AREA)
        mask = cv2.resize(mask, size, interpolation=cv2.INTER_AREA)
        ga.append(a); gb.append(b); gm.append(mask)
    la, lb, masks = [ga[-1]], [gb[-1]], [gm[-1]]
    for i in range(levels, 0, -1):
        shape = (ga[i-1].shape[1], ga[i-1].shape[0])
        la.append(cv2.subtract(ga[i-1], cv2.resize(ga[i], shape, interpolation=cv2.INTER_LINEAR)))
        lb.append(cv2.subtract(gb[i-1], cv2.resize(gb[i], shape, interpolation=cv2.INTER_LINEAR)))
        masks.append(gm[i-1])
    la, lb, masks = la[::-1], lb[::-1], masks[::-1]
    blended = []
    for x, y, m in zip(la, lb, masks):
        if m.ndim == 2: m = m[:,:,None]
        blended.append(x*m + y*(1-m))
    result = blended[-1]
    for i in range(levels-1, -1, -1):
        target = blended[i]
        result = cv2.resize(result, (target.shape[1], target.shape[0]), interpolation=cv2.INTER_LINEAR)
        result = cv2.add(result, target)
    return np.clip(result*255, 0, 255).astype(np.uint8)

def repair(src, dst, overlap=1024):
    src = np.array(Image.open(src).convert('RGB'))
    h, w, _ = src.shape
    rolled = np.roll(src, w//2, axis=1)
    left, right = rolled[:, :w//2], rolled[:, w//2:]
    mask = np.repeat(np.linspace(1, 0, overlap, dtype=np.float32)[None,:], h, axis=0)
    blended = pyramid_blend(left[:, w//2-overlap:], right[:, :overlap], mask)
    out = np.concatenate([left[:, :w//2-overlap], blended, right[:, overlap:]], axis=1)
    out = cv2.resize(out, (w, h), interpolation=cv2.INTER_LANCZOS4)
    out = np.roll(out, -w//2, axis=1)
    Image.fromarray(out).save(dst, quality=92, subsampling=0, optimize=True, progressive=True)

def repair_at(src, dst, center_x, overlap=1024):
    """Blend an internal vertical seam, then restore the original orientation."""
    image = Image.open(src)
    w, h = image.size
    shift = w//2 - center_x
    rolled = np.roll(np.array(image.convert('RGB')), shift, axis=1)
    tmp_in = Path('/tmp/pano-internal-in.png')
    tmp_out = Path('/tmp/pano-internal-out.png')
    Image.fromarray(rolled).save(tmp_in)
    repair(tmp_in, tmp_out, overlap=overlap)
    result = np.roll(np.array(Image.open(tmp_out)), -shift, axis=1)
    Image.fromarray(result).save(dst, quality=92, subsampling=0, optimize=True, progressive=True)

if __name__ == '__main__':
    repair(ROOT/'assets/panos/ochre-mirror.jpg', ROOT/'assets/panos/ochre-mirror.jpg')
