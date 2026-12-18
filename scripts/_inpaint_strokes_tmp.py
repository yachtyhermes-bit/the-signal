#!/usr/bin/env python3
"""Stroke-level inpaint of the pseudo-masthead: remove only the dark strokes in
the band by diffusing surrounding paper into them, so no rectangle is created."""
import sys

import numpy as np
from PIL import Image, ImageFilter

SRC = "/home/chino/thesignal/public/img/articles/focus-list-2026-12-05.jpg"
X0, X1 = 1196, 1448
Y0, Y1 = 294, 360


def main(out_path, thr=150):
    img = Image.open(SRC).convert("RGB")
    a = np.array(img).astype(float)
    g = np.array(img.convert("L")).astype(float)

    band = np.zeros(g.shape, bool)
    band[Y0:Y1, X0:X1] = True
    # ink strokes only: dark relative to the local paper
    low = np.array(Image.fromarray(g.astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(9))).astype(float)
    strokes = band & (g < thr) & (low - g > 22)
    sm = Image.fromarray((strokes * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    strokes = np.array(sm) > 127

    work = a.copy()
    for _ in range(90):
        med = np.stack([np.array(Image.fromarray(
            work[:, :, c].astype(np.uint8)).filter(ImageFilter.MedianFilter(5))).astype(float)
            for c in range(3)], axis=2)
        work[strokes] = med[strokes]
    # soften residual edges inside the mask
    soft = np.stack([np.array(Image.fromarray(
        work[:, :, c].astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)
        for c in range(3)], axis=2)
    edge = np.array(Image.fromarray((strokes * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(2))).astype(float)[:, :, None] / 255.0
    a = a * (1 - edge * 0.85) + soft * (edge * 0.85)

    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out_path, "JPEG", quality=95)
    print("wrote", out_path, "stroke px", int(strokes.sum()))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 150)
