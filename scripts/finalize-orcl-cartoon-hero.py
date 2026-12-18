#!/usr/bin/env python3
"""Final pass + ship: soften the blanked sign so it reads as plain painted hoarding,
then write public/ and _backup_dist/ copies under 400KB."""
import os
import sys

import numpy as np
from PIL import Image

SRC = sys.argv[1]
OUT = "/home/chino/thesignal/public/img/articles/orcl-compute-license-gate-ai-backlog-2026.jpg"
BACKUP = "/home/chino/thesignal/_backup_dist/img/articles/orcl-compute-license-gate-ai-backlog-2026.jpg"
MAX_BYTES = 400_000

a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64)
rng = np.random.default_rng(99)
BANDS = [(991, 1051, (236, 150, 116)), (1052, 1111, (134, 197, 221)), (1112, 1160, (240, 152, 116))]
Y0, Y1 = 544, 672


def smooth_noise(h, w, cells=5, amp=6.0):
    small = rng.normal(0, 1, (cells, cells))
    img = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-9) * 255).astype(np.uint8))
    big = np.asarray(img.resize((w, h), Image.BICUBIC)).astype(np.float64)
    big = (big - big.mean()) / (big.std() + 1e-9)
    return (big * amp)[:, :, None]


for x0, x1, color in BANDS:
    h, w = Y1 - Y0, x1 - x0
    band = np.empty((h, w, 3))
    band[:] = color
    band += smooth_noise(h, w, cells=4, amp=10.0)
    band += smooth_noise(h, w, cells=14, amp=4.0)
    band += rng.normal(0, 3.0, (h, w, 1))
    band += np.linspace(-4, 3, h)[:, None, None]
    # slightly darker wash pooling along the bottom edge
    edge = np.zeros((h, w, 1))
    edge[-8:] = -7
    edge[:3] = 4
    band += edge
    a[Y0:Y1, x0:x1] = np.clip(band, 0, 255)

img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
assert img.size == (1536, 864), img.size

for path in (OUT, BACKUP):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for q in (93, 91, 90, 88, 86, 84, 82, 80, 78, 76):
        img.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(path) <= MAX_BYTES:
            print("%s q=%d bytes=%d" % (path, q, os.path.getsize(path)))
            break
    else:
        print("WARN over cap: %s %d" % (path, os.path.getsize(path)))
