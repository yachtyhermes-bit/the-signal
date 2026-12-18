#!/usr/bin/env python3
"""Pass 3: repaint the whole 3-panel sign interior as three clean colour bands with a
soft painterly texture, killing the leftover white letter strokes at the panel seams."""
import sys

import numpy as np
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.float64)
rng = np.random.default_rng(33)

BANDS = [(991, 1051, (236, 150, 116)),   # orange, left
         (1052, 1111, (134, 197, 221)),  # blue, middle
         (1112, 1160, (240, 152, 116))]  # orange, right
Y0, Y1 = 544, 672


def smooth_noise(h, w, cells=6, amp=5.0):
    small = rng.normal(0, 1, (cells, cells))
    img = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-9) * 255).astype(np.uint8))
    big = np.asarray(img.resize((w, h), Image.BICUBIC)).astype(np.float64)
    big = (big - big.mean()) / (big.std() + 1e-9)
    return (big * amp)[:, :, None]


for x0, x1, color in BANDS:
    h, w = Y1 - Y0, x1 - x0
    band = np.empty((h, w, 3))
    band[:] = color
    band += smooth_noise(h, w, cells=5, amp=6.0)
    band += rng.normal(0, 2.5, (h, w, 1))
    # gentle vertical drift, like a wash pooling at the bottom
    band += np.linspace(-3, 3, h)[:, None, None]
    a[Y0:Y1, x0:x1] = np.clip(band, 0, 255)
    print("band x=%d-%d" % (x0, x1))

Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(DST, "JPEG", quality=93, optimize=True)
print("wrote", DST)
