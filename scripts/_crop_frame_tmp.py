#!/usr/bin/env python3
"""Crop the white margin + drawn frame rule off an ink hero, re-fit to 1920x1080."""
import os
import sys

from PIL import Image

SLUG = sys.argv[1]
PAD = int(sys.argv[2]) if len(sys.argv) > 2 else 22  # px to drop inside the frame rule
FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024

pub = f'/home/chino/thesignal/public/img/articles/{SLUG}.jpg'
bak = f'/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg'

img = Image.open(pub).convert('RGB')
w, h = img.size
iw, ih = w - 2 * PAD, h - 2 * PAD
target = FINAL_W / FINAL_H
if iw / ih > target:
    nw = int(ih * target)
    box = ((w - nw) // 2, PAD, (w + nw) // 2, h - PAD)
else:
    nh = int(iw / target)
    box = (PAD, (h - nh) // 2, w - PAD, (h + nh) // 2)
img = img.crop(box)
print('crop box', box, '->', img.size)
img = img.resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)

q = 90
while True:
    img.save(pub, 'JPEG', quality=q, optimize=True, progressive=True)
    size = os.path.getsize(pub)
    if size <= MAX_BYTES or q <= 72:
        break
    q -= 4
os.makedirs(os.path.dirname(bak), exist_ok=True)
img.save(bak, 'JPEG', quality=q, optimize=True, progressive=True)
print(f'rewrote {pub} ({size} bytes, q{q}) and {bak} ({os.path.getsize(bak)} bytes)')
