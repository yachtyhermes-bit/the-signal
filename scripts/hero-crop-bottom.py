#!/usr/bin/env python3
"""Crop the bottom N px off a hero (kills Flux signatures/watermarks), re-resize
to the standard 1920x1080, and re-save to public + backup dist.

Usage: hero-crop-bottom.py <slug> [pixels=130]
"""
import os
import sys

from PIL import Image

FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024

slug = sys.argv[1]
crop_px = int(sys.argv[2]) if len(sys.argv) > 2 else 130

out = f'/home/chino/thesignal/public/img/articles/{slug}.jpg'
backup = f'/home/chino/thesignal/_backup_dist/img/articles/{slug}.jpg'

img = Image.open(out).convert('RGB')
w, h = img.size
img = img.crop((0, 0, w, h - crop_px))
cw, ch = img.size
target = FINAL_W / FINAL_H
if cw / ch > target:
    nw = int(ch * target)
    img = img.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
else:
    nh = int(cw / target)
    img = img.crop((0, (ch - nh) // 2, cw, (ch + nh) // 2))
img = img.resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)

quality = 92
while True:
    img.save(out, 'JPEG', quality=quality, optimize=True, progressive=True)
    size = os.path.getsize(out)
    if size <= MAX_BYTES or quality <= 72:
        break
    quality -= 4
os.makedirs(os.path.dirname(backup), exist_ok=True)
img.save(backup, 'JPEG', quality=quality, optimize=True, progressive=True)
print(f'cropped {crop_px}px -> {img.size}, wrote {out} ({size // 1024} KB, q{quality}) and backup')
