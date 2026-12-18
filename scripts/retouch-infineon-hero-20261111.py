#!/usr/bin/env python3
"""Retouch the stray printed marking off the wafer of the chosen hero, then
re-fit to 16:9 1920x1080 and save under the target size.

No image generation — pure local pixel work (patch clone + feather + grain).

Usage: python3 retouch-infineon-hero-20261111.py [--crop-bottom]
"""
import os
import sys
import numpy as np
from PIL import Image

SRC = "/tmp/infineon-a2-raw.jpg"
OUT = "/home/chino/thesignal/public/img/articles/infineon-fy2027-ai-power-guidance-raise-2026.jpg"

# marking centre / size as fractions of the raw frame (from vision localisation)
CX, CY = 0.50, 0.88
MW, MH = 0.05, 0.01
# generous padded box around the marking
PAD_X, PAD_Y = 0.045, 0.022
# where to clone the replacement pixels from (fraction of frame, relative offset)
SRC_DY = -0.085

FINAL_W, FINAL_H = 1920, 1080


def crop_to_16x9(img, w=FINAL_W, h=FINAL_H):
    iw, ih = img.size
    target_ratio = w / h
    cur_ratio = iw / ih
    if cur_ratio > target_ratio:
        new_w = int(ih * target_ratio)
        left = (iw - new_w) // 2
        img = img.crop((left, 0, left + new_w, ih))
    elif cur_ratio < target_ratio:
        new_h = int(iw / target_ratio)
        top = (ih - new_h) // 2
        img = img.crop((0, top, iw, top + new_h))
    return img.resize((w, h), Image.LANCZOS)


def main():
    crop_bottom = "--crop-bottom" in sys.argv
    img = Image.open(SRC).convert("RGB")
    iw, ih = img.size

    if crop_bottom:
        # drop the bottom band containing the marking, then re-fit to 16:9
        cut = int(ih * (1 - (CY - MH / 2 - 0.012)))
        img = img.crop((0, 0, iw, cut))
        print(f"cropped bottom band: new size {img.size}")
        out = crop_to_16x9(img)
    else:
        arr = np.asarray(img).astype(np.float32)
        x0 = int((CX - MW / 2 - PAD_X) * iw)
        x1 = int((CX + MW / 2 + PAD_X) * iw)
        y0 = int((CY - MH / 2 - PAD_Y) * ih)
        y1 = int((CY + MH / 2 + PAD_Y) * ih)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(iw, x1), min(ih, y1)
        bw, bh = x1 - x0, y1 - y0
        sy0 = max(0, y0 + int(SRC_DY * ih))
        sy1 = sy0 + bh
        patch = arr[sy0:sy1, x0:x1].copy()

        # feathered elliptical mask so the clone melts into the wafer
        yy, xx = np.mgrid[0:bh, 0:bw]
        nx = (xx - bw / 2) / (bw / 2)
        ny = (yy - bh / 2) / (bh / 2)
        r = np.sqrt(nx ** 2 + ny ** 2)
        mask = np.clip((1.0 - r) / 0.35, 0, 1)[..., None]
        mask = mask * mask * (3 - 2 * mask)  # smoothstep

        region = arr[y0:y1, x0:x1]
        blended = region * (1 - mask) + patch * mask
        arr[y0:y1, x0:x1] = blended

        # faint matching grain over the patched area so it is not unnaturally clean
        rng = np.random.default_rng(7)
        grain = rng.normal(0, 1.6, (bh, bw, 1))
        arr[y0:y1, x0:x1] += grain * mask

        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        print(f"patched box x={x0}-{x1} y={y0}-{y1} from y offset {SRC_DY}")
        out = crop_to_16x9(img)

    q = 92
    out.save(OUT, "JPEG", quality=q, optimize=True)
    size = os.path.getsize(OUT)
    while size > 390000 and q > 60:
        q -= 4
        out.save(OUT, "JPEG", quality=q, optimize=True)
        size = os.path.getsize(OUT)
    print(f"saved {OUT} dims={out.size} bytes={size} q={q}")


if __name__ == "__main__":
    main()
