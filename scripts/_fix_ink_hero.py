#!/usr/bin/env python3
"""Trim ink-hero artifacts (paper margin + flux corner signature) and re-fit to 1536x864."""
import sys
from PIL import Image

SRC = sys.argv[1] if len(sys.argv) > 1 else None
OUT = sys.argv[2] if len(sys.argv) > 2 else SRC
BOTTOM = int(sys.argv[3]) if len(sys.argv) > 3 else 40
SIDE = int(sys.argv[4]) if len(sys.argv) > 4 else 16

W, H = 1536, 864
MAX = 400 * 1024

im = Image.open(SRC).convert('RGB')
w, h = im.size
im = im.crop((SIDE, SIDE, w - SIDE, h - BOTTOM))
w, h = im.size
target = W / H
if w / h > target:
    nw = int(round(h * target))
    im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
else:
    nh = int(round(w / target))
    im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
im = im.resize((W, H), Image.Resampling.LANCZOS)
q = 90
while True:
    im.save(OUT, 'JPEG', quality=q, optimize=True, progressive=True)
    size = __import__('os').path.getsize(OUT)
    if size <= MAX or q <= 72:
        break
    q -= 4
print(f'{OUT} {im.size} {size} bytes q{q}')
