#!/usr/bin/env python3
"""Two retouch variants for the newspaper masthead band:
   A) elliptical soft clone from an adjacent clean band of the same sheet
   B) paper fill + native ruled column lines
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = "/home/chino/thesignal/public/img/articles/focus-list-2026-12-05.jpg"
X0, X1 = 1148, 1448
Y0, Y1 = 286, 364


def ellipse_mask(w, h, inset=8, blur=10):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse((inset, inset, w - inset, h - inset), fill=255)
    return np.array(m.filter(ImageFilter.GaussianBlur(blur))).astype(float) / 255.0


def variant_a(out, dy=76):
    img = Image.open(SRC).convert("RGB")
    a = np.array(img).astype(float)
    h, w = Y1 - Y0, X1 - X0
    src = a[Y0 + dy:Y1 + dy, X0:X1].copy()[::-1, ::-1]
    nb = np.concatenate([a[Y0:Y1, X0 - 24:X0 - 4].reshape(-1, 3),
                         a[Y0:Y1, X1 + 4:X1 + 24].reshape(-1, 3)])
    src += nb.mean(axis=0) - src.reshape(-1, 3).mean(axis=0)
    # match texture amplitude too
    dst = a[Y0:Y1, X0:X1]
    al = ellipse_mask(w, h)[:, :, None]
    a[Y0:Y1, X0:X1] = dst * (1 - al * 0.95) + src * (al * 0.95)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out, "JPEG", quality=95)
    print("wrote", out)


def variant_b(out):
    img = Image.open(SRC).convert("RGB")
    a = np.array(img).astype(float)
    h, w = Y1 - Y0, X1 - X0
    # per-row paper tone sampled just outside the band
    left = a[Y0:Y1, X0 - 30:X0 - 6]
    right = a[Y0:Y1, X1 + 6:X1 + 30]

    def tone(block):
        out_ = np.zeros((block.shape[0], 3))
        for i in range(block.shape[0]):
            lum = block[i].mean(axis=1)
            sel = block[i][lum >= np.percentile(lum, 50)]
            out_[i] = sel.mean(axis=0)
        return out_

    l, r = tone(left), tone(right)
    t = np.linspace(0, 1, w)[None, :, None]
    fill = l[:, None, :] * (1 - t) + r[:, None, :] * t
    rng = np.random.default_rng(3)
    fill += rng.normal(0, 3.2, fill.shape)
    al = ellipse_mask(w, h, inset=6, blur=7)[:, :, None]
    dst = a[Y0:Y1, X0:X1]
    patched = dst * (1 - al * 0.92) + fill * (al * 0.92)
    a[Y0:Y1, X0:X1] = patched

    # native ruled lines: a hairline rule under a blank masthead + column rules
    ink = np.array([42, 40, 38], dtype=float)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    y_rule = Y0 + int(h * 0.78)
    d.line((X0 + 14, y_rule, X1 - 14, y_rule), fill=tuple(ink.astype(int)), width=1)
    for k in (0.34, 0.66):
        x_rule = X0 + int(w * k)
        d.line((x_rule, y_rule + 3, x_rule, Y1 - 6),
               fill=tuple((ink * 0.55 + 200 * 0.45).astype(int)), width=1)
    im.save(out, "JPEG", quality=95)
    print("wrote", out)


if __name__ == "__main__":
    variant_a("/tmp/fix_A.jpg")
    variant_b("/tmp/fix_B.jpg")
