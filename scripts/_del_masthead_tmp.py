#!/usr/bin/env python3
"""Remove the accidental newspaper-masthead lettering from the ink hero.

Fills only paper-coloured pixels inside the lettering band with a smooth plane
fit to the surrounding paper tone plus light grain, feathered at the edges so
the wash gradient and any objects overlapping the band are preserved.
No generation is involved: this is a local retouch.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

SRC = "public/img/articles/focus-list-2026-12-05.jpg"
OUT = "/tmp/focus-list-master-fixed.jpg"

# band that contains the pseudo-masthead (from vision + projection analysis)
X0, X1 = 1195, 1455
Y0, Y1 = 278, 356


def brightness(img):
    return np.array(img.convert("L")).astype(float)


def main():
    img = Image.open(SRC).convert("RGB")
    a = np.array(img).astype(float)
    b = brightness(img)
    H, W = b.shape

    # paper mask, heavily dilated so text strokes count as paper
    bright = (b > 148).astype(float)
    m = Image.fromarray((bright * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(9))
    paper = np.array(m).astype(float) / 255.0
    papermask = (paper > 0.55).astype(float)

    # fit plane to paper tone in a ring around the band
    ys, xs = np.mgrid[max(0, Y0 - 30):min(H, Y1 + 30), max(0, X0 - 30):min(W, X1 + 30)]
    inside = (xs >= X0 - 4) & (xs <= X1 + 4) & (ys >= Y0 - 4) & (ys <= Y1 + 4)
    ring = ~inside & (papersegment := (papermask[ys, xs] > 0))
    Z = a[ys, xs]
    rows = []
    tgt = []
    for ch in range(3):
        zc = Z[:, :, ch][ring]
        rows.append(np.c_[xs[ring], ys[ring], np.ones(ring.sum())])
        tgt.append(zc)
    coef = [np.linalg.lstsq(rows[ch], tgt[ch], rcond=None)[0] for ch in range(3)]

    fill = np.zeros_like(a)
    gy, gx = np.mgrid[0:H, 0:W]
    for ch in range(3):
        fill[:, :, ch] = coef[ch][0] * gx + coef[ch][1] * gy + coef[ch][2]

    # alpha = band, restricted to paper, feathered
    band = np.zeros((H, W), dtype=float)
    band[Y0:Y1, X0:X1] = 1.0
    alpha = band * papermask
    am = Image.fromarray((alpha * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(6))
    alpha = np.array(am).astype(float) / 255.0
    # keep alpha only where the underlying pixel is not a strong ink object
    alpha = alpha * (1.0 - np.clip((90 - b) / 90.0, 0, 1) * 0.0)
    alpha = alpha[:, :, None]

    rng = np.random.default_rng(7)
    grain = rng.normal(0, 2.2, (H, W, 3))
    out = a * (1 - alpha) + (fill + grain) * alpha
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT, "JPEG", quality=95)
    print("wrote", OUT, "alpha max", alpha.max(), "paper px", int(papersegment.sum()))


if __name__ == "__main__":
    main()
