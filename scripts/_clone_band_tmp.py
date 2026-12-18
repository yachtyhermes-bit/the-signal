#!/usr/bin/env python3
"""Replace the lettering band with inked newsprint texture cloned from a clean
nearby band of the same newspaper, with tone matching and feathered edges."""
import sys

import numpy as np
from PIL import Image, ImageFilter

SRC = "/home/chino/thesignal/public/img/articles/focus-list-2026-12-05.jpg"

X0, X1 = 1200, 1444
Y0, Y1 = 296, 358


def main(dy, src_path, out_path, feather=5):
    img = Image.open(src_path).convert("RGB")
    a = np.array(img).astype(float)
    H, W = a.shape[:2]

    src = a[Y0 + dy:Y1 + dy, X0:X1].copy()
    # mirror horizontally + vertically so direction of hatching flips naturally
    src = src[::-1, ::-1]

    dst = a[Y0:Y1, X0:X1]
    # match per-channel mean of the clone to the destination's neighbourhood tone
    nb = np.concatenate([
        a[Y0:Y1, max(0, X0 - 18):X0 - 2].reshape(-1, 3),
        a[Y0:Y1, X1 + 2:min(W, X1 + 18)].reshape(-1, 3)], axis=0)
    tone = nb.mean(axis=0)
    src = src + (tone - src.reshape(-1, 3).mean(axis=0))

    m = np.ones(dst.shape[:2])
    m[:4, :] = 0; m[-4:, :] = 0; m[:, :4] = 0; m[:, -4:] = 0
    mask = Image.fromarray((m * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(feather))
    am = np.array(mask).astype(float)[:, :, None] / 255.0
    a[Y0:Y1, X0:X1] = dst * (1 - am) + src * am
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out_path, "JPEG", quality=95)
    print("wrote", out_path, "src offset", dy)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3])
