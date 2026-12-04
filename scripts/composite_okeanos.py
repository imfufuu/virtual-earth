#!/usr/bin/env python3
"""Bake the separated Okeanos ring texture into its portrait.

Source parts: okeanos-body.png (no rings) and ../rings/okeanos-ring.png.
The script handles back/front ring occlusion, the planet shadow on the rings,
and the ring shadow on the planet, then writes the full-resolution portrait
and the web-sized copy used by the site and the orrery.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[1]
BODY = ROOT / "assets/system/planets/okeanos-body.png"
RING = ROOT / "assets/system/rings/okeanos-ring.png"
OUT = ROOT / "assets/system/planets/okeanos.png"
WEB = ROOT / "assets/system/web/planets/okeanos.jpg"

S = 1440
R = 260.0
INNER, OUTER = 1.35 * R, 2.55 * R
Q = 0.26
THETA = np.deg2rad(-24.0)

body = Image.open(BODY).convert("RGB")
planet = np.asarray(body.resize((int(2 * R), int(2 * R)), Image.LANCZOS)).astype(np.float32)
P = np.zeros((S, S, 3), np.float32)
x0 = y0 = int(S / 2 - R)
P[y0:y0 + int(2 * R), x0:x0 + int(2 * R)] = planet

tex = np.asarray(Image.open(RING).convert("RGB").resize((S, S), Image.LANCZOS)).astype(np.float32)
tc = S / 2
r_in_tex, r_out_tex = 325.0, 625.0
y, x = np.mgrid[0:S, 0:S].astype(np.float32)
dx, dy = x - S / 2, y - S / 2
ct, st = np.cos(THETA), np.sin(THETA)
u, v = ct * dx + st * dy, -st * dx + ct * dy
X, Y = u, v / Q
rho = np.sqrt(X ** 2 + Y ** 2)
ring_mask = (rho >= INNER) & (rho <= OUTER)
r_tex = r_in_tex + (rho - INNER) / (OUTER - INNER) * (r_out_tex - r_in_tex)
phi_x = np.divide(X, rho, out=np.zeros_like(X), where=rho > 1e-6)
phi_y = np.divide(Y, rho, out=np.zeros_like(Y), where=rho > 1e-6)
tx, ty = tc + phi_x * r_tex, tc + phi_y * r_tex
ring = np.zeros((S, S, 3), np.float32)
for ch in range(3):
    ring[..., ch] = map_coordinates(tex[..., ch], [ty, tx], order=1, mode="constant", cval=0)
del tex, tx, ty, phi_x, phi_y, r_tex
ring = np.clip(ring * 1.20, 0, 255)
lum = ring.mean(-1)
alpha = np.clip(lum / 70.0, 0, 1) * 0.96 * ring_mask
shadow = (X > 0) & (np.abs(Y) < R * 0.95)
alpha *= 1 - 0.62 * shadow
del X, Y, rho, ring_mask, shadow, lum

dist = np.sqrt(dx ** 2 + dy ** 2)
M = np.clip((R - dist) / 2.0 + 0.5, 0, 1)
band = np.clip(1 - np.abs(v) / (R * Q * 0.55), 0, 1) * M
P *= 1 - 0.30 * band[..., None]

a_back = alpha * (v <= 0) * (1 - M)
base = np.clip(255.0 * (1 - (1 - ring * (a_back[..., None] / 255.0))), 0, 255)
result = base * (1 - M[..., None]) + P * M[..., None]
a_front = alpha * (v > 0)
result = result * (1 - a_front[..., None]) + ring * a_front[..., None]
result = np.clip(result, 0, 255).astype(np.uint8)

out = Image.fromarray(result).resize((2880, 2880), Image.LANCZOS)
out.save(OUT)
out.resize((512, 512), Image.LANCZOS).save(WEB, quality=92, optimize=True)
print("wrote", OUT.relative_to(ROOT), "and", WEB.relative_to(ROOT))
