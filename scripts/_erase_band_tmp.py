#!/usr/bin/env python3
"""Erase the pseudo-masthead band on the newspaper by horizontal interpolation.

For each row of the band, the paper tone is sampled just outside the band on the
left and right and interpolated across; the fill is applied only to paper-coloured
pixels and feathered, so objects crossing the band are left intact.
"""
import numpy as np
from PIL import Image, ImageFilter

SRC = "/home/chino/thesignal/public/img/articles/focus-list-2026-12-05.jpg"
OUT = "/tmp/focus-list-master-fixed2.jpg"

X0, X1 = 1188, 1452           # band to erase
Y0, Y1 = 294, 362
PAD = 26                      # sampling margin outside the band


def main():
    img = Image.open(SRC).convert("RGB")
    a = np.array(img).astype(float)
    g = np.array(img.convert("L")).astype(float)
    H, W = g.shape

    left = a[Y0:Y1, X0 - PAD:X0 - 4]
    right = a[Y0:Y1, X1 + 4:X1 + PAD]
    # per-row robust paper tone on each side (median of the brighter 60%)
    def row_tone(block):
        out = np.zeros((block.shape[0], 3))
        for i in range(block.shape[0]):
            lum = block[i].mean(axis=1)
            sel = block[i][lum >= np.percentile(lum, 55)]
            out[i] = sel.mean(axis=0) if len(sel) else block[i].mean(axis=0)
        return out
    lcol, rcol = row_tone(left), row_tone(right)

    w = X1 - X0
    t = np.linspace(0, 1, w)[None, :, None]
    fill = lcol[:, None, :] * (1 - t) + rcol[:, None, :] * t   # rows x w x 3
    # smooth vertically so sampling noise doesn't band
    for ch in range(3):
        fill[:, :, ch] = np.apply_along_axis(
            lambda v: np.convolve(v, np.ones(5) / 5, mode="same"), 0, fill[:, :, ch])

    # paper mask (dilated so ink strokes count as paper)
    bright = (g > 150).astype(float)
    m = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))
    paper = np.array(m).astype(float) / 255.0
    alpha = np.zeros((H, W))
    alpha[Y0:Y1, X0:X1] = 1.0
    alpha *= (paper > 0.5)
    am = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    alpha = (np.array(am).astype(float) / 255.0)[:, :, None]

    rng = np.random.default_rng(11)
    grain = rng.normal(0, 1.8, fill.shape)
    region = a[Y0:Y1, X0:X1]
    reg_alpha = alpha[Y0:Y1, X0:X1]
    a[Y0:Y1, X0:X1] = region * (1 - reg_alpha) + (fill + grain) * reg_alpha

    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT, "JPEG", quality=95)
    print("wrote", OUT, "mean fill", fill.reshape(-1, 3).mean(axis=0).round(1),
          "mean orig region", region.reshape(-1, 3).mean(axis=0).round(1))


if __name__ == "__main__":
    main()
