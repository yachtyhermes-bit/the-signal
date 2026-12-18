#!/usr/bin/env python3
"""Re-ink the cleaned newspaper band with dense non-literal hatching so its tone
and texture match the surrounding newsprint (no bright hole, no letters)."""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = "/tmp/fix_D.jpg"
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


def main(out_path, target_mean=196.0):
    img = Image.open(SRC).convert("RGB")
    g = np.array(img.convert("L")).astype(float)
    pm = paper_mask(g)

    x0, y0, x1, y1 = BAND
    band = np.zeros_like(pm)
    band[y0:y1, x0:x1] = True
    m = pm & band
    m = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(13))) > 127
    mimg = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    mm = np.array(mimg) > 127

    # paper base tone from bright pixels just outside the band, same sheet
    ring = []
    for box in ((1180, 300, 1196, 356), (1444, 300, 1462, 356),
                (1200, 366, 1440, 380)):
        rx0, ry0, rx1, ry1 = box
        block = np.array(img)[ry0:ry1, rx0:rx1].reshape(-1, 3)
        lum = block.mean(axis=1)
        ring.append(block[lum >= np.percentile(lum, 60)])
    base = np.concatenate(ring, axis=0).mean(axis=0)
    print("paper base", base.round(1))

    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # dense diagonal hatching, angle echoing the board's linework
    rng = np.random.default_rng(5)
    step = 3
    for k in range(-int((y1 - y0 + x1 - x0) / step), int((x1 - x0) / step)):
        xs = x0 + k * step
        wob = rng.normal(0, 0.8)
        alpha = int(np.clip(rng.normal(150, 30), 90, 200))
        d.line((xs + wob, y0 + 6, xs - (y1 - y0) + wob, y1 - 6),
               fill=(52, 46, 40, alpha), width=1)
    # a couple of lighter horizontal column rules
    for yy in (y0 + 9, y0 + 20, y0 + 31):
        d.line((x0 + 4, yy, x1 - 4, yy), fill=(70, 62, 52, 90), width=1)

    arr = np.array(layer).astype(float)
    arr[:, :, 3] *= mm
    layer = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    base_img = Image.new("RGB", img.size, tuple(base.astype(int)))
    textured = Image.alpha_composite(base_img.convert("RGBA"), layer).convert("RGB")

    # composite textured version into the mask with a soft edge
    soft = np.array(Image.fromarray((mm * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(2))).astype(float)[:, :, None] / 255.0
    a = np.array(img).astype(float)
    t = np.array(textured).astype(float)
    a = a * (1 - soft * 0.97) + t * (soft * 0.97)

    cur = a[y0:y1, x0:x1][mm[y0:y1, x0:x1]]
    print("result mean", round(cur.mean(), 1))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out_path, "JPEG", quality=95)
    print("wrote", out_path)


if __name__ == "__main__":
    main(sys.argv[1])
