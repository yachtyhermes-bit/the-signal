#!/usr/bin/env python3
"""Retouch the chosen ORCL cartoon.

1) Erase the fake artist signature in the bottom-left paper margin (mask = dense dark
   clusters only, so the chain-link fence lines survive).
2) Blank the garbled three-panel sign: repaint each panel interior with its own median
   colour + paper grain, keeping the black frame and divider rules.

Sign geometry measured from a numbered-ruler vision probe: x 985-1168, y 539-680,
dividers at x=1049 and x=1108.
"""
import sys

import numpy as np
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float64)
H, W = a.shape[:2]
lum = a.mean(axis=2)


def dilate(m, it=1):
    for _ in range(it):
        p = np.pad(m, 1, mode="edge")
        m = (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
    return m


def local_density(m, k=13):
    """Fraction of mask pixels in a k x k window (box filter, numpy cumsum)."""
    pad = k // 2
    p = np.pad(m.astype(np.float64), pad, mode="edge")
    c = p.cumsum(0).cumsum(1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def inpaint(mask, grain=2.5, seed=3):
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


# ---- 1) signature ----
x0, y0, x1, y1 = 0, 755, 165, 864
dark = np.zeros((H, W), bool)
dark[y0:y1, x0:x1] = lum[y0:y1, x0:x1] < 150
dense = np.zeros((H, W), bool)
dense[y0:y1, x0:x1] = local_density(dark[y0:y1, x0:x1], 13) > 0.30
mask = dilate(dense, 2)
print("signature mask px:", int(mask.sum()))
a, left = inpaint(mask, grain=2.0, seed=11)
print("  unfilled:", left)

# ---- 2) three-panel sign ----
rng = np.random.default_rng(21)
sx = [985, 1049, 1108, 1168]
sy0, sy1 = 539, 680
inset_x, inset_y = 5, 5
for i in range(3):
    px0, px1 = sx[i] + inset_x, sx[i + 1] - inset_x
    py0, py1 = sy0 + inset_y, sy1 - inset_y
    reg = a[py0:py1, px0:px1].reshape(-1, 3)
    color = np.median(reg, axis=0)
    patch = np.empty((py1 - py0, px1 - px0, 3))
    patch[:] = color
    # subtle vertical wash drift so it doesn't look like a flat rectangle of paint
    grad = np.linspace(-4, 4, py1 - py0)[:, None, None]
    patch += grad
    patch += rng.normal(0, 3.0, (py1 - py0, px1 - px0, 1))
    a[py0:py1, px0:px1] = np.clip(patch, 0, 255)
    print("panel %d x=%d-%d colour=%s" % (i + 1, px0, px1, color.astype(int)))

Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(DST, "JPEG", quality=93, optimize=True)
print("wrote", DST)
