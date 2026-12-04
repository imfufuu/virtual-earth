#!/usr/bin/env python3
"""Repair wrap seams and high-resolution tile seams without regenerating art.

Base textures are made periodic with a narrow symmetric cross-fade at the
longitude wrap. High-resolution satellite tiles are first matched to the
geographic reference (level 0) in mean/contrast, then blended across their
shared edges. No AI generation and no geographic warping are applied.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "assets/images"
OUT = ROOT / "assets/textures"
TILE_SRC = ROOT / "assets/tiles/satellite/level-1"
SIZE = 2048


def wrap_seam(a, band=16):
    """Make the horizontal wrap continuous with a small symmetric cross-fade."""
    a = a.astype(np.float32)
    h, w = a.shape[:2]
    for k in range(band):
        wgt = 0.5 * np.cos(np.pi * k / (2 * band))
        left = a[:, k].copy()
        right = a[:, w - 1 - k].copy()
        a[:, k] = (1 - wgt) * left + wgt * right
        a[:, w - 1 - k] = (1 - wgt) * right + wgt * left
    return np.clip(a, 0, 255).astype(np.uint8)


def build_base():
    sources = {
        "satellite.jpg": ("satellite.png", "JPEG"),
        "outline.png": ("outline.png", "PNG"),
        "temperature.jpg": ("climate-temperature.png", "JPEG"),
        "precipitation.jpg": ("climate-precipitation.png", "JPEG"),
    }
    for dest, (src, fmt) in sources.items():
        im = Image.open(TEX / src).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
        fixed = wrap_seam(np.asarray(im), band=16)
        out = Image.fromarray(fixed)
        if fmt == "JPEG":
            out.save(OUT / dest, quality=90, optimize=True)
        else:
            out.save(OUT / dest, optimize=True)
        print("base", dest)


def stats(im):
    a = np.asarray(im.resize((720, 720), Image.LANCZOS)).astype(np.float32)
    return a.mean(axis=(0, 1)), a.std(axis=(0, 1))


def build_tiles():
    reference = Image.open(TEX / "satellite.png").convert("RGB")
    tiles = {}
    for r in range(2):
        for c in range(2):
            tile = Image.open(TILE_SRC / f"tile-{r}-{c}.png").convert("RGB")
            ref = reference.crop((c * 1440, r * 1440, (c + 1) * 1440, (r + 1) * 1440))
            tm, ts = stats(tile)
            rm, rs = stats(ref)
            a = np.asarray(tile).astype(np.float32)
            # Conservative radiometric match; geometry is left untouched.
            scale = np.clip(rs / np.maximum(ts, 1e-6), 0.94, 1.06)
            a = (a - tm) * scale + rm
            tiles[r, c] = np.clip(a, 0, 255).astype(np.uint8)
            print("tile colour", r, c, "offset", np.round(rm - tm, 2).tolist())

    band = 24
    # Vertical seams: left/right tile pairs.
    for r in range(2):
        left, right = tiles[r, 0], tiles[r, 1]
        for k in range(band):
            wgt = 0.5 * np.cos(np.pi * k / (2 * band))
            l = left[:, -1 - k].astype(np.float32).copy()
            rr = right[:, k].astype(np.float32).copy()
            left[:, -1 - k] = np.clip((1 - wgt) * l + wgt * rr, 0, 255)
            right[:, k] = np.clip((1 - wgt) * rr + wgt * l, 0, 255)
    # Horizontal seams: top/bottom tile pairs.
    for c in range(2):
        top, bottom = tiles[0, c], tiles[1, c]
        for k in range(band):
            wgt = 0.5 * np.cos(np.pi * k / (2 * band))
            t = top[-1 - k].astype(np.float32).copy()
            b = bottom[k].astype(np.float32).copy()
            top[-1 - k] = np.clip((1 - wgt) * t + wgt * b, 0, 255)
            bottom[k] = np.clip((1 - wgt) * b + wgt * t, 0, 255)

    for (r, c), a in tiles.items():
        Image.fromarray(a).save(TILE_SRC / f"tile-{r}-{c}.jpg", quality=88, optimize=True)
        print("tile seam", r, c)

    composite = np.concatenate(
        [np.concatenate([tiles[0, 0], tiles[0, 1]], axis=1),
         np.concatenate([tiles[1, 0], tiles[1, 1]], axis=1)], axis=0)
    Image.fromarray(composite).save(TILE_SRC / "composite.png", optimize=True)
    Image.fromarray(composite).resize((2048, 2048), Image.LANCZOS).save(
        TILE_SRC / "preview.jpg", quality=88, optimize=True)
    print("composite and preview updated")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    build_base()
    build_tiles()
