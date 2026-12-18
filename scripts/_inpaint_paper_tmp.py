#!/usr/bin/env python3
"""Inpaint the masthead lettering inside the paper region only, following the
paper's real (diagonal) edge so the dark ground boundary is untouched.

Mask = connected light-paper component + the dark strokes embedded in it.
Fill = onion-peel diffusion from the surrounding paper.
"""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

SRC = "/home/chino/thesignal/_backup_dist/img/articles/focus-list-2026-12-05.jpg"
WIN = (1100, 250, 1500, 400)          # x0,y0,x1,y1 generous window
SEEDS = [(1300, 345), (1250, 340), (1390, 330), (1220, 330)]


def main(out_path, strength=0.9):
    img = Image.open(SRC).convert("RGB")
    a = np.array(img).astype(float)
    g = np.array(img.convert("L")).astype(float)

    wx0, wy0, wx1, wy1 = WIN
    sub = g[wy0:wy1, wx0:wx1]
    light = sub > 158
    h, w = light.shape

    # connected component growth from seeds over light pixels
    seen = np.zeros_like(light)
    dq = deque()
    for sx, sy in SEEDS:
        x, y = sx - wx0, sy - wy0
        if 0 <= x < w and 0 <= y < h and light[y, x]:
            seen[y, x] = True
            dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and light[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                dq.append((ny, nx))
    paper = seen

    # strokes inside the paper region: dark pixels whose local paper
    # neighbourhood is light, i.e. gaps in the paper component
    from PIL import ImageFilter as IF
    pm = Image.fromarray((paper * 255).astype(np.uint8)).filter(IF.MaxFilter(13))
    pm = np.array(pm.filter(IF.GaussianBlur(6))).astype(float) > 110
    strokes = pm & ~paper & (sub < 190)
    mask = paper.copy()
    mask &= True
    # only erase strokes in the upper band of the paper (where lettering sits)
    band = np.zeros_like(mask)
    by0 = max(0, 300 - wy0)
    by1 = min(h, 362 - wy0)
    band[by0:by1, :] = True
    mask = strokes & band
    mask &= (np.arange(h)[:, None] > (285 - wy0))

    # dilate a touch so anti-aliased edges go too
    mm = Image.fromarray((mask * 255).astype(np.uint8)).filter(IF.MaxFilter(5))

    work = a[wy0:wy1, wx0:wx1].copy()
    m = np.array(mm) > 127
    print("mask px", int(m.sum()))
    for _ in range(600):
        if not m.any():
            break
        acc = np.zeros_like(work)
        cnt = np.zeros(m.shape)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                shifted = np.roll(work, (dy, dx), axis=(0, 1))
                shm = np.roll(~m, (dy, dx), axis=(0, 1))
                acc += shifted * shm[:, :, None]
                cnt += shm
        with np.errstate(invalid="ignore", divide="ignore"):
            avg = acc / np.maximum(cnt, 1)[:, :, None]
        upd = m & (cnt > 0)
        work[upd] = avg[upd]
        m = m & ~upd
    # blur the filled area slightly and blend
    soft = np.stack([np.array(Image.fromarray(work[:, :, c].astype(np.uint8)).filter(
        IF.GaussianBlur(2.0))).astype(float) for c in range(3)], axis=2)
    al = np.array(Image.fromarray(((np.array(mm) > 127) * 255).astype(np.uint8)).filter(
        IF.GaussianBlur(2))).astype(float)[:, :, None] / 255.0 * strength
    a[wy0:wy1, wx0:wx1] = a[wy0:wy1, wx0:wx1] * (1 - al) + soft * al
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out_path, "JPEG", quality=95)
    print("wrote", out_path)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.9)
