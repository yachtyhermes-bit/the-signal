#!/usr/bin/env python3
"""Erase the pseudo-masthead band, but re-texture the patch with paper grain
harvested from a clean strip of the same newspaper so no flat stripe appears."""
import numpy as np
from PIL import Image, ImageFilter

SRC = "/home/chino/thesignal/public/img/articles/focus-list-2026-12-05.jpg"
OUT = "/tmp/focus-list-master-fixed3.jpg"

X0, X1 = 1188, 1452
Y0, Y1 = 294, 362
PAD = 26
CLEAN = (1196, 244, 1448, 292)   # clean paper strip just above the band


def fmt(img):
    return np.array(img).astype(float)


def main():
    img = Image.open(SRC).convert("RGB")
    a = fmt(img)
    g = fmt(img.convert("L"))
    H, W = g.shape

    left = a[Y0:Y1, X0 - PAD:X0 - 4]
    right = a[Y0:Y1, X1 + 4:X1 + PAD]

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
    fill = lcol[:, None, :] * (1 - t) + rcol[:, None, :] * t

    # high-frequency paper grain from the clean strip, tiled to the band width
    cx0, cy0, cx1, cy1 = CLEAN
    clean = a[cy0:cy1, cx0:cx1]
    low = np.array(Image.fromarray(clean.astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(5))).astype(float)
    detail = clean - low
    h = Y1 - Y0
    # mirror-pad so the grain never repeats with a hard seam
    need_y = max(0, h - detail.shape[0])
    need_x = max(0, w - detail.shape[1])
    tile = np.pad(detail, ((0, need_y), (0, need_x), (0, 0)), mode="reflect")
    tile = tile[:h, :w]
    # soften grain so it doesn't look sharper than its surroundings
    tile = np.stack([np.array(Image.fromarray(
        (np.clip(tile[:, :, c] + 128, 0, 255)).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(0.8))).astype(float) - 128 for c in range(3)], axis=2)

    fill = fill + tile

    bright = (g > 150).astype(float)
    m = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))
    paper = np.array(m).astype(float) / 255.0
    alpha = np.zeros((H, W))
    alpha[Y0:Y1, X0:X1] = 1.0
    alpha *= (paper > 0.5)
    am = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))
    alpha = (np.array(am).astype(float) / 255.0)[:, :, None]

    region = a[Y0:Y1, X0:X1]
    ra = alpha[Y0:Y1, X0:X1]
    a[Y0:Y1, X0:X1] = region * (1 - ra) + fill * ra

    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT, "JPEG", quality=95)
    resid = (a[Y0:Y1, X0:X1] - region).reshape(-1, 3).mean(axis=0)
    print("wrote", OUT, "mean delta", resid.round(1))


if __name__ == "__main__":
    main()
