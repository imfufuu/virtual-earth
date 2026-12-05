#!/usr/bin/env python3
"""Build link-preview artwork and app icons from the Hephaestus portrait."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'icons'
SOURCE = ROOT / 'assets' / 'system' / 'planets' / 'hephaestus.png'
OUT.mkdir(parents=True, exist_ok=True)
portrait = Image.open(SOURCE).convert('RGB')


def planet(size, inset=0):
    """Circular, softly masked planet on transparency."""
    image = portrait.resize((size, size), Image.Resampling.LANCZOS).convert('RGBA')
    mask = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((inset, inset, size - inset - 1, size - inset - 1), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(max(1, size // 256)))
    image.putalpha(mask)
    return image


# Open Graph / Twitter large-card image: 1200×630, no embedded copy so the
# localized title and description remain selectable text in the host app.
w, h = 1200, 630
y, x = np.mgrid[0:h, 0:w]
base = np.zeros((h, w, 3), dtype=np.float32)
base[:] = (4, 7, 12)
vertical = y / (h - 1)
base += np.array((3, 8, 17))[None, None, :] * (1 - vertical[:, :, None])
glow = np.exp(-((x - 895) ** 2 + (y - 315) ** 2) / (2 * 260 ** 2))
base += glow[:, :, None] * np.array((12, 24, 40))
card = Image.fromarray(np.uint8(np.clip(base, 0, 255)), 'RGB').convert('RGBA')
disc = planet(560, 8)
card.alpha_composite(disc, (615, 35))
card.convert('RGB').save(OUT / 'share.jpg', quality=88, optimize=True, progressive=True)

# App icons keep the same portrait and dark background at every size.
for size, name in [(512, 'icon-512.png'), (192, 'icon-192.png'),
                   (180, 'apple-touch-icon.png'), (32, 'favicon-32.png'),
                   (16, 'favicon-16.png')]:
    icon = Image.new('RGBA', (size, size), (5, 7, 12, 255))
    p = planet(round(size * .94), max(1, size // 64))
    icon.alpha_composite(p, ((size - p.width) // 2, (size - p.height) // 2))
    if size >= 192:
        icon = icon.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    icon.save(OUT / name, optimize=True)

icon_images = [Image.open(OUT / f'favicon-{s}.png').convert('RGBA') for s in (16, 32)]
icon_images[0].save(OUT / 'favicon.ico', sizes=[(16, 16), (32, 32)],
                    append_images=icon_images[1:])
print('wrote share.jpg and favicon/app icons')
