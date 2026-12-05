#!/usr/bin/env python3
"""Level a generated equirectangular panorama without changing its viewpoint.

Nano Banana sometimes puts the eye-level plane above the equirectangular
midline. The viewer then renders a U-shaped ground plane, which looks like a
basin. Move the measured eye-level row to the exact midline, stretching the sky
and compressing the ground with continuous piecewise-linear resampling.
"""
from pathlib import Path
import argparse
import cv2
import numpy as np
from PIL import Image


def level(src, dst, horizon):
    image = np.asarray(Image.open(src).convert('RGB'))
    height, width = image.shape[:2]
    middle = height / 2
    if not 0 < horizon < height:
        raise ValueError('horizon must be inside the image')
    y = np.arange(height, dtype=np.float32)
    source_y = np.where(
        y < middle,
        y * horizon / middle,
        horizon + (y - middle) * (height - horizon) / (height - middle)
    )
    xx = np.repeat(np.arange(width, dtype=np.float32)[None, :], height, axis=0)
    yy = np.repeat(source_y[:, None], width, axis=1)
    result = cv2.remap(image, xx, yy, cv2.INTER_LANCZOS4,
                       borderMode=cv2.BORDER_REFLECT_101)
    Image.fromarray(result).save(dst, quality=94, subsampling=0, optimize=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('src')
    parser.add_argument('dst')
    parser.add_argument('--horizon', type=float, required=True,
                        help='eye-level row in the source image (4096×2048: 0–2048)')
    args = parser.parse_args()
    level(args.src, args.dst, args.horizon)
