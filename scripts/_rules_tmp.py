#!/usr/bin/env python3
"""After the stroke inpaint, put back plausible newsprint structure: a hairline
header rule across the blank masthead area and two thin column rules running
down from it, drawn only where the paper is."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = "/tmp/fix_D.jpg"
WIN = (1100, 250, 1500, 400)
SEEDS = [(1300, 345), (1250, 340), (1390, 330), (1220, 330)]


def paper_mask(g):
    wx0, wy0, wx1, wy1 = WIN
    sub = g[wy0:wy1, wx0:wx1] > 158
    h, w = sub.shape
    seen = np.zeros_like(sub)
    from collections import deque
    dq = deque()
    for sx, sy in SEEDS:
        x, y = sx - wx0, sy - wy0
        if 0 <= x < w and 0 <= y < h and sub[y, x]:
            seen[y, x] = True
            dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and sub[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                dq.append((ny, nx))
    out = np.zeros(g.shape, bool)
    out[wy0:wy1, wx0:wx1] = seen
    return out


def main(out_path):
    img = Image.open(SRC).convert("RGB")
    g = np.array(img.convert("L")).astype(float)
    pm = paper_mask(g)

    # restrict to the cleaned band's rows, then find the widest run per row
    ys, xs = np.nonzero(pm)
    if not len(ys):
        raise SystemExit("no paper")
    # header rule sits along the paper edge above the blank area
    y_rule = 352
    rows = pm[y_rule]
    cols = np.nonzero(rows)[0]
    if not len(cols):
        y_rule = 348
        cols = np.nonzero(pm[y_rule])[0]
    x0, x1 = int(cols.min()) + 8, int(cols.max()) - 8

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ink = (46, 42, 38, 165)
    soft = (60, 56, 50, 120)
    d.line((x0, y_rule, x1, y_rule), fill=ink, width=1)
    for k in (0.30, 0.62):
        xr = int(x0 + (x1 - x0) * k)
        col = np.nonzero(pm[:, xr])[0]
        if len(col):
            yb = int(col[col > y_rule].max()) - 4 if (col > y_rule).any() else y_rule + 30
            d.line((xr, y_rule + 4, xr, min(yb, y_rule + 34)), fill=soft, width=1)
    # keep the drawn rules inside paper only
    arr = np.array(layer).astype(float)
    alpha = arr[:, :, 3] * pm
    arr[:, :, 3] = alpha
    layer = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(0.4))
    out = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    out.save(out_path, "JPEG", quality=95)
    print("wrote", out_path, "rule", x0, x1, y_rule)


if __name__ == "__main__":
    main(sys.argv[1])
