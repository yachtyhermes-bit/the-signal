#!/usr/bin/env python3
"""Photographic finishing pass for a generated hero.

Adds the optical artefacts a real scanned negative has and a diffusion render
lacks: fine luminance/chroma grain, highlight halation, micro-contrast, a faint
lens softness at the extreme corners, and a gentle low-pass on the out-of-focus
background so no pseudo-letterforms resolve there.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else SRC

img = Image.open(SRC).convert('RGB')
W, H = img.size

# 1. Slight background low-pass: soften the upper band (chalkboard) so chalk
#    marks stay as haze rather than resolvable pseudo-script.
top = img.crop((0, 0, W, int(H * 0.42))).filter(ImageFilter.GaussianBlur(1.6))
img.paste(top, (0, 0))

a = np.asarray(img).astype(np.float32) / 255.0

# 2. Micro-contrast (small-radius unsharp) for paper fibre and wood grain.
blur = np.asarray(
    img.filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255.0
a = np.clip(a + 0.22 * (a - blur), 0, 1)

# 3. Highlight halation: bloom the bright window light and screen it back.
lum = a.mean(axis=2, keepdims=True)
hi = np.clip((lum - 0.72) / 0.28, 0, 1) ** 1.6
hi_img = Image.fromarray((hi[:, :, 0] * 255).astype(np.uint8))
hi_blur = np.asarray(
    hi_img.filter(ImageFilter.GaussianBlur(18))).astype(np.float32) / 255.0
tint = np.array([1.0, 0.86, 0.70], dtype=np.float32)
a = 1 - (1 - a) * (1 - hi_blur[:, :, None] * 0.13 * tint)

# 4. Photographic grain, strongest in the midtones and shadows.
lum = a.mean(axis=2, keepdims=True)
mid = 1.0 - np.abs(lum - 0.45) / 0.55
rng = np.random.default_rng(20261213)
grain = rng.normal(0.0, 1.0, (H, W, 1)).astype(np.float32)
grain = np.repeat(grain, 3, axis=2)
chroma = rng.normal(0.0, 1.0, (H, W, 3)).astype(np.float32)
a = a + grain * 0.017 * mid + chroma * 0.006 * mid

# 5. Faint optical warmth in the highlights, cool in the shadow.
a[..., 0] = np.clip(a[..., 0] * 1.012, 0, 1)
a[..., 2] = np.clip(a[..., 2] * 0.988, 0, 1)

out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), 'RGB')

q = 92
while True:
    out.save(OUT, 'JPEG', quality=q, optimize=True, progressive=True)
    size = __import__('os').path.getsize(OUT)
    if size <= 400 * 1024 or q <= 74:
        break
    q -= 3
print(f'wrote {OUT} ({size // 1024} KB, q{q})')
