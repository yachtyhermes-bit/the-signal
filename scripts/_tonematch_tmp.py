#!/usr/bin/env python3
"""Tone-match the cleaned band back to the original wash density:
gain-correct the inpainted image with the original's low-pass luminance so no
bright hole is left, then add fine paper grain."""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter

ORIG = "/home/chino/thesignal/_backup_dist/img/articles/focus-list-2026-12-05.jpg"
CLEAN = "/tmp/fix_D.jpg"
WIN = (1100, 250, 1500, 420)
SEEDS = [(1300, 345), (1250, 340), (1390, 330), (1220, 330)]
BAND = (1196, 296, 1444, 360)


def paper_mask(g):
    wx0, wy0, wx1, wy1 = WIN
    light = g[wy0:wy1, wx0:wx1] > 155
    h, w = light.shape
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
    out = np.zeros(g.shape, bool)
    out[wy0:wy1, wx0:wx1] = seen
    return out


def main(out_path, sigma=7.0, grain=2.6):
    o = np.array(Image.open(ORIG).convert("RGB")).astype(float)
    c = np.array(Image.open(CLEAN).convert("RGB")).astype(float)
    go = np.array(Image.open(ORIG).convert("L")).astype(float)
    gc = np.array(Image.open(CLEAN).convert("L")).astype(float)

    pm = paper_mask(go)
    x0, y0, x1, y1 = BAND
    m = np.zeros_like(pm)
    m[y0:y1, x0:x1] = True
    m &= pm
    # irregular edge so the retouch has no rectangular footprint
    rng0 = np.random.default_rng(99)
    wob = rng0.normal(0, 6.0, m.shape)
    wob = np.array(Image.fromarray(((wob - wob.min()) / (np.ptp(wob)) * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(4))).astype(float)
    wob = (wob - wob.min()) / (np.ptp(wob) + 1e-6)
    mm_img = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    edge = np.array(mm_img.filter(ImageFilter.GaussianBlur(12))).astype(float) / 255.0
    m = (edge * 0.75 + 0.25) > (0.55 + (wob - 0.5) * 0.35)

    lo = np.array(Image.fromarray(np.clip(go, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(sigma))).astype(float)
    lc = np.array(Image.fromarray(np.clip(gc, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(sigma))).astype(float)
    gain = np.clip(lo / np.maximum(lc, 1.0), 0.7, 2.1)

    soft = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(9))).astype(float)[:, :, None] / 255.0
    g3 = gain[:, :, None]
    out = c * (1 + (g3 - 1) * soft)

    rng = np.random.default_rng(17)
    n = rng.normal(0, grain, out.shape)
    out = out + n * soft

    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(out_path, "JPEG", quality=95)
    band = np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("L")).astype(float)[y0:y1, x0:x1]
    ring = np.concatenate([gc[y0:y1, 1150:1195].ravel(), gc[y0:y1, 1445:1490].ravel()])
    print("wrote", out_path, "band mean", round(band.mean(), 1), "ring mean", round(ring.mean(), 1))


if __name__ == "__main__":
    main(sys.argv[1])
