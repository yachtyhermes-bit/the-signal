#!/usr/bin/env python3
"""Feather-fill a small rectangle with locally sampled paper tone + grain.

Used to erase a few pixels of seeded pseudo-lettering without disturbing the
surrounding ink linework (the target sits in a blank area, so a tone fill reads
as untouched paper).
"""
import sys

import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7])
# sample window for the surrounding tone
sx0, sy0, sx1, sy1 = (int(v) for v in sys.argv[7:11])

im = cv2.imread(src)
sample = im[sy0:sy1, sx0:sx1].reshape(-1, 3)
# keep only pale paper pixels from the sample
mask_sample = sample.min(axis=1) > 150
paper = sample[mask_sample] if mask_sample.sum() > 50 else sample
median = np.median(paper, axis=0)
std = paper.std(axis=0)
print('paper median BGR', median, 'std', std)

h, w = y1 - y0, x1 - x0
rng = np.random.default_rng(7)
patch = np.zeros((h, w, 3), np.float32) + median
patch += rng.normal(0, 1, (h, w, 1)) * std
patch = np.clip(patch, 0, 255).astype(np.uint8)

# gentle grain so it doesn't read as a flat digital blob
grain = rng.normal(0, 3.0, (h, w)).astype(np.float32)
patch = np.clip(patch.astype(np.float32) + grain[:, :, None], 0, 255).astype(np.uint8)

# feathered alpha so the seam is invisible
alpha = np.zeros((h, w), np.float32)
pad = max(2, min(h, w) // 4)
alpha[pad:h - pad, pad:w - pad] = 1.0
alpha = cv2.GaussianBlur(alpha, (0, 0), sigmaX=pad / 1.6)

roi = im[y0:y1, x0:x1].astype(np.float32)
blended = roi * (1 - alpha[:, :, None]) + patch.astype(np.float32) * alpha[:, :, None]
im[y0:y1, x0:x1] = np.clip(blended, 0, 255).astype(np.uint8)

cv2.imwrite(dst, im, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
print('wrote', dst, 'patched box', (x0, y0, x1, y1))
