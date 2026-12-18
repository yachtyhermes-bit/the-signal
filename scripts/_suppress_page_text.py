#!/usr/bin/env python3
"""Suppress resolvable pseudo-letterforms on the manuscript pages.

Applies a feathered, DOF-consistent low-pass across the page plane so the printed
marks stay as grey texture and nothing reads as writing, then restores grain so
the surface does not go plastic.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]

img = Image.open(SRC).convert('RGB')
W, H = img.size

# page plane (fractions of width/height), from visual localisation
BOX = (0.115, 0.392, 0.742, 0.952)
x0, y0, x1, y1 = (int(BOX[0] * W), int(BOX[1] * H), int(BOX[2] * W), int(BOX[3] * H))

soft = img.filter(ImageFilter.GaussianBlur(3.4))

# feathered mask: ramp 46px inside the box edge so surrounding sharp objects
# (pencil, mug) do not look pasted
mask = Image.new('L', (W, H), 0)
m = np.zeros((H, W), dtype=np.float32)
pad = 46
yy, xx = np.mgrid[0:H, 0:W]
ramp = (
    np.clip((xx - (x0 + pad)) / pad, 0, 1) *
    np.clip(((x1 - pad) - xx) / pad, 0, 1) *
    np.clip((yy - (y0 + pad)) / pad, 0, 1) *
    np.clip(((y1 - pad) - yy) / pad, 0, 1)
)
m = np.where((xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1), ramp, 0.0)
mask = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))

out = Image.composite(soft, img, mask)

a = np.asarray(out).astype(np.float32) / 255.0
rng = np.random.default_rng(7)
g = rng.normal(0, 1, (H, W, 1)).astype(np.float32)
g = np.repeat(g, 3, axis=2)
a = np.clip(a + g * 0.014, 0, 1)
out = Image.fromarray((a * 255).astype(np.uint8), 'RGB')

q = 92
while True:
    out.save(OUT, 'JPEG', quality=q, optimize=True, progressive=True)
    size = __import__('os').path.getsize(OUT)
    if size <= 400 * 1024 or q <= 74:
        break
    q -= 3
print(f'wrote {OUT} ({size // 1024} KB, q{q})')
