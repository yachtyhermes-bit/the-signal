#!/usr/bin/env python3
"""Second pass: remove residual white letter fragments inside the blanked 3-panel sign."""
import sys

import numpy as np
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64)
H, W = a.shape[:2]
lum = a.mean(axis=2)
chroma = a.max(axis=2) - a.min(axis=2)


def dilate(m, it=1):
    for _ in range(it):
        p = np.pad(m, 1, mode="edge")
        m = (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
    return m


def inpaint(mask, grain=3.0, seed=7):
    out = a.copy()
    m = mask.copy()
    rng = np.random.default_rng(seed)
    for _ in range(60):
        if not m.any():
            break
        p = np.pad(out, ((1, 1), (1, 1), (0, 0)), mode="edge")
        pm = np.pad(m, 1, mode="constant", constant_values=True)
        nb = np.zeros_like(out)
        cnt = np.zeros(m.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sl = (slice(1 + dy, 1 + dy + H), slice(1 + dx, 1 + dx + W))
            ok = ~pm[sl]
            nb += p[sl] * ok[..., None]
            cnt += ok
        upd = m & (cnt > 0)
        out[upd] = nb[upd] / cnt[upd][:, None]
        m &= ~upd
    noise = rng.normal(0, grain, (H, W, 1))
    out[mask] = np.clip(out[mask] + noise[mask], 0, 255)
    return out, int(m.sum())


sx = [985, 1049, 1108, 1168]
sy0, sy1 = 539, 680
mask = np.zeros((H, W), bool)
for i in range(3):
    px0, px1 = sx[i] + 5, sx[i + 1] - 5
    py0, py1 = sy0 + 5, sy1 - 5
    sub_m = (lum[py0:py1, px0:px1] > 200) & (chroma[py0:py1, px0:px1] < 90)
    mask[py0:py1, px0:px1] = sub_m
mask = dilate(mask, 3)
print("residual mask px:", int(mask.sum()))
a, left = inpaint(mask, grain=3.0, seed=7)
print("unfilled:", left)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(DST, "JPEG", quality=93, optimize=True)
print("wrote", DST)
