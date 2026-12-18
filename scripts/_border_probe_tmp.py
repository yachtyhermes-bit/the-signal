#!/usr/bin/env python3
"""Objective checks: near-white border strips + locate bright pale patches."""
import sys

import numpy as np
from PIL import Image

IMG = sys.argv[1]
im = Image.open(IMG).convert('RGB')
a = np.asarray(im).astype(int)
h, w, _ = a.shape
print('size', w, h)

for name, band in [
    ('top 6px', a[:6, :, :]),
    ('bottom 6px', a[-6:, :, :]),
    ('left 6px', a[:, :6, :]),
    ('right 6px', a[:, -6:, :]),
]:
    print(f'{name}: mean={band.mean():.1f} min={band.min()} '
          f'pct_pixels>235={(band.min(axis=2) > 235).mean() * 100:.1f}%')

# find pale bright patches (candidate plates) inside a region
x0, y0, x1, y1 = (int(sys.argv[2]), int(sys.argv[3]),
                  int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 0, w, h)
sub = a[y0:y1, x0:x1, :]
mask = (sub.min(axis=2) > 200)
print(f'\nregion ({x0},{y0})-({x1},{y1}) pale-pixel share: {mask.mean()*100:.2f}%')

# connected components via simple flood on downsampled mask
from scipy import ndimage
lab, n = ndimage.label(mask)
sizes = ndimage.sum(mask, lab, range(1, n + 1))
order = np.argsort(sizes)[::-1][:12]
print('largest pale blobs (x0,y0,x1,y1,w,h,area):')
for idx in order:
    if sizes[idx] < 120:
        continue
    ys, xs = np.where(lab == idx + 1)
    bx0, bx1 = xs.min() + x0, xs.max() + x0
    by0, by1 = ys.min() + y0, ys.max() + y0
    print(f'  ({bx0},{by0})-({bx1},{by1})  {bx1-bx0+1}x{by1-by0+1}  area={int(sizes[idx])}')
