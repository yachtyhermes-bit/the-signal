#!/usr/bin/env python3
"""Deterministic post-fix for the ASML export-controls hero (no image generation).

The third and final flux/schnell pass staged the scene correctly (technician
servicing an open lithography/optics scanner, wafer on the stage, strapped
shipping crate with wax seal) but left three faults: faux lettering on the
burnt-orange badge on the plinth, faux lettering on the crate's paper label,
and a pale unpainted paper bleed on all four edges. The 3-generation cap was
spent, so repair locally: blank the badge and the label (house rule is that
every label is an unmarked surface), trim the paper bleed, re-fit 16:9.

Usage: retouch-asml-export-controls-hero.py <raw.jpg> <out.jpg>
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageFilter

SRC, DST = sys.argv[1], sys.argv[2]
BACKUP = ('/home/chino/thesignal/_backup_dist/img/articles/'
          'asml-export-controls-modernization-act-servicing-2027.jpg')

FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024

# --- lettering boxes measured on the 1920x1080 flux frame -------------------
BADGE = (1076, 867, 1295, 900, (245, 125, 30))   # orange badge, plinth front
LABEL = (1622, 434, 1661, 473, (250, 249, 244))  # paper label on the crate

# --- pale paper bleed trimmed off each edge (px) ---------------------------
TRIM = dict(top=18, bottom=100, left=20, right=26)


def blank_box(a, box, colour, feather=3, grain=3.0, blotch=14.0, seed=11):
    x0, y0, x1, y1 = box
    bh, bw = y1 - y0, x1 - x0
    rng = np.random.default_rng(seed)
    fill = np.zeros((bh, bw, 3), np.float32) + np.array(colour, np.float32)
    small = rng.normal(0, 1, (bh // 5 + 2, bw // 5 + 2))
    smin, smax = small.min(), small.max()
    norm = ((small - smin) / (smax - smin + 1e-6) * 255).astype(np.uint8)
    soft = np.asarray(Image.fromarray(norm).resize((bw, bh), Image.Resampling.BICUBIC),
                      np.float32) / 255.0 - 0.5
    fill += soft[..., None] * blotch
    fill += rng.normal(0, grain, (bh, bw, 1))
    m = np.ones((bh, bw), np.float32)
    for i in range(feather):
        k = (i + 1) / (feather + 1)
        m[i, :] *= k
        m[bh - 1 - i, :] *= k
        m[:, i] *= k
        m[:, bw - 1 - i] *= k
    mask = m[..., None]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - mask) + np.clip(fill, 0, 255) * mask


def main():
    img = Image.open(SRC).convert('RGB')
    a = np.asarray(img).astype(np.float32)

    for box in (BADGE, LABEL):
        blank_box(a, box[:4], box[4])
        print('blanked', box[:4])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    w, h = img.size
    inner = (TRIM['left'], TRIM['top'], w - TRIM['right'], h - TRIM['bottom'])
    img = img.crop(inner)
    iw, ih = img.size
    target = FINAL_W / FINAL_H
    if iw / ih > target:
        kw = int(ih * target)
        left = (iw - kw) // 2
        img = img.crop((left, 0, left + kw, ih))
    else:
        kh = int(iw / target)
        top = (ih - kh) // 2
        img = img.crop((0, top, iw, top + kh))
    print('trimmed to', img.size, '->', (FINAL_W, FINAL_H))
    img = img.resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=45, threshold=3))

    q = 92
    while True:
        img.save(DST, 'JPEG', quality=q, optimize=True, progressive=True)
        size = os.path.getsize(DST)
        if size <= MAX_BYTES or q <= 72:
            break
        q -= 4
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copyfile(DST, BACKUP)  # byte-identical mirror, no re-encode
    print(f'wrote {DST} ({size // 1024} KB, q{q}) + backup')


if __name__ == '__main__':
    main()
