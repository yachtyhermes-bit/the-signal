#!/usr/bin/env python3
"""Crop the painted white border off a hero, keeping 16:9, then resize to 1920x1080."""
import sys

import numpy as np
from PIL import Image

FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024

src = sys.argv[1]
dst = sys.argv[2]

im = Image.open(src).convert('RGB')
a = np.asarray(im).astype(int)
h, w, _ = a.shape
pale = a.min(axis=2) > 235


def thickness(share, thresh=0.9):
    i = 0
    while i < len(share) and share[i] > thresh:
        i += 1
    return i


row_share = pale.mean(axis=1)
col_share = pale.mean(axis=0)
top = thickness(row_share)
bottom = thickness(row_share[::-1])
left = thickness(col_share)
right = thickness(col_share[::-1])
print(f'detected pale border: top={top} bottom={bottom} left={left} right={right}')

pad = 4
top, bottom = top + pad, bottom + pad
left, right = left + pad, right + pad

inner_w = w - left - right
inner_h = h - top - bottom
target = FINAL_W / FINAL_H

# grow the crop to 16:9 by trimming the longer axis
if inner_w / inner_h > target:
    keep_w = int(inner_h * target)
    x0 = (w - keep_w) // 2
    box = (x0, top, x0 + keep_w, h - bottom)
else:
    keep_h = int(inner_w / target)
    y0 = (h - keep_h) // 2
    box = (left, y0, w - right, y0 + keep_h)

print('crop box', box, 'size', (box[2] - box[0], box[3] - box[1]))
c = im.crop(box).resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)

b = np.asarray(c).astype(int)
for name, band in [('top', b[:3]), ('bottom', b[-3:]), ('left', b[:, :3]), ('right', b[:, -3:])]:
    share = (band.min(axis=2) > 235).mean() * 100
    print(f'  new {name} edge pale share: {share:.1f}%')

quality = 92
while True:
    c.save(dst, 'JPEG', quality=quality, optimize=True, progressive=True)
    size = __import__('os').path.getsize(dst)
    if size <= MAX_BYTES or quality <= 72:
        break
    quality -= 4
print(f'wrote {dst} ({size // 1024} KB, q{quality})')
