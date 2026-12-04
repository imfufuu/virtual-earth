#!/usr/bin/env python3
"""Build low-resolution Mercator-ready sphere textures from the portraits.

The original portraits are never modified. Black studio background is removed
by border-connected flood fill and inpainted, then the artwork is fitted to a
128x64 equirectangular/Mercator map for the lightweight 3D sphere renderer.
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "assets/system/web"
OUT = ROOT / "assets/system/mercator"
W, H = 128, 64


def remove_background(rgb):
    small = cv2.resize(rgb, (256, 256), interpolation=cv2.INTER_AREA)
    mx = small.max(axis=2)
    dark = (mx < 22).astype(np.uint8)
    # Only dark areas connected to the image border are studio background.
    ff = dark.copy()
    mask = np.zeros((258, 258), np.uint8)
    for x in range(256):
        for y in (0, 255):
            if ff[y, x]:
                cv2.floodFill(ff, mask, (x, y), 2)
    for y in range(256):
        for x in (0, 255):
            if ff[y, x] == 1:
                cv2.floodFill(ff, mask, (x, y), 2)
    bg = (ff == 2).astype(np.uint8)
    if bg.any():
        small = cv2.inpaint(small, bg, 7, cv2.INPAINT_TELEA)
    return small


def make_texture(src):
    rgb = np.asarray(Image.open(src).convert("RGB"))
    clean = remove_background(rgb)
    # A gentle lift compensates for the portrait's baked studio lighting.
    clean = np.clip(clean.astype(np.float32) * 1.08 + 3, 0, 255).astype(np.uint8)
    tex = cv2.resize(clean, (W, H), interpolation=cv2.INTER_AREA)
    # Remove the longitude wrap discontinuity.
    a = tex.astype(np.float32)
    for k in range(8):
        w = 0.5 * np.cos(np.pi * k / 16)
        left, right = a[:, k].copy(), a[:, W - 1 - k].copy()
        a[:, k] = (1 - w) * left + w * right
        a[:, W - 1 - k] = (1 - w) * right + w * left
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def main():
    jobs = []
    for p in sorted((WEB / "planets").glob("*.jpg")):
        jobs.append((p, OUT / "planets" / (p.stem + ".png")))
    for p in sorted((WEB / "moons").glob("*.jpg")):
        jobs.append((p, OUT / "moons" / (p.stem + ".png")))
    jobs.append((WEB / "aether.jpg", OUT / "aether.png"))
    # Okeanos uses its separated body, never the ring-baked display portrait.
    jobs = [j for j in jobs if j[1].name != "okeanos.png"]
    jobs.append((ROOT / "assets/system/planets/okeanos-body.png",
                 OUT / "planets/okeanos.png"))
    for src, dest in jobs:
        dest.parent.mkdir(parents=True, exist_ok=True)
        make_texture(src).save(dest, optimize=True)
        print(dest.relative_to(ROOT))


if __name__ == "__main__":
    main()
