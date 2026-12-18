#!/usr/bin/env python3
"""Deterministic post-fix for the INTC foundry cartoon hero (no image generation).

The fal flux/schnell pass produced the right staging but stamped a small
"@louplants.com" watermark in the bottom-right margin. The 3-generation cap was
already spent, so this repairs the chosen frame by hand: inpaint ONLY the dark
glyph strokes inside the watermark band, leaving the drawn hatching untouched.
Same approach as scripts/patch-cartoon-label.py.

Usage: python3 scripts/patch-cartoon-watermark.py <in.jpg> [out.jpg]
"""
import sys

import cv2
import numpy as np
from PIL import Image

SRC = sys.argv[1]
DST = sys.argv[2] if len(sys.argv) > 2 else SRC
MAX_BYTES = 400_000

img = cv2.imread(SRC)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# watermark band (glyphs only, confirmed by connected-component scan + OCR)
x0, y0, x1, y1 = 1246, 750, 1450, 814
sub = gray[y0:y1, x0:x1]
mask = np.zeros(gray.shape, np.uint8)
mask[y0:y1, x0:x1] = (sub < 150).astype(np.uint8) * 255
mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)

print("ink px removed:", int((mask > 0).sum()))
clean = cv2.inpaint(img, mask, 6, cv2.INPAINT_TELEA)

out = Image.fromarray(cv2.cvtColor(clean, cv2.COLOR_BGR2RGB))
assert out.size == (1536, 864), out.size
for q in (94, 92, 90, 88, 86, 84, 82, 80, 78, 76, 74):
    out.save(DST, "JPEG", quality=q, optimize=True, progressive=True)
    n = len(open(DST, "rb").read())
    if n <= MAX_BYTES:
        print("saved q=%d bytes=%d -> %s dims=%s" % (q, n, DST, out.size))
        break
