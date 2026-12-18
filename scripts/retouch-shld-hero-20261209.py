#!/usr/bin/env python3
"""Paint the ground back into the SHLD hero.

The flux render arrived on a pale cream ground with near-white frame edges
(top edge mean 222, 74% of pixels above 230) which breaks the ink/watercolour
lane's painted dark ground. No third FAL generation is permitted, so the ground
is re-painted here: a lamp-anchored falloff combined with a border wash, both
broken up by two octaves of value noise, a mild global tone-down, paper grain,
then a resize to the house 1536x864.
"""
import os
import numpy as np
from PIL import Image, ImageFilter

SRC = '/home/chino/thesignal/public/img/articles/etf-review-shld-2026-12-09.jpg'
BAK = '/tmp/shld-raw-before-ground.jpg'
OUT_W, OUT_H = 1536, 864
MAX_BYTES = 400 * 1024

img = Image.open(BAK).convert('RGB')
a = np.asarray(img).astype(np.float32)
H, W, _ = a.shape
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# --- falloff 1: light falls away from the lamp (left of centre) ------------
dx = (xx - W * 0.16) / (W * 0.92)
dy = (yy - H * 0.42) / (H * 0.95)
t_lamp = np.clip((np.sqrt(dx * dx + dy * dy) - 0.30) / 0.62, 0, 1)
t_lamp = t_lamp * t_lamp * (3 - 2 * t_lamp)

# --- falloff 2: the frame itself is painted ground, outer ~14% ------------
ex = np.abs(xx - W / 2) / (W / 2)
ey = np.abs(yy - H / 2) / (H / 2)
t_edge = np.clip((np.maximum(ex, ey) - 0.80) / 0.20, 0, 1)
t_edge = t_edge * t_edge * (3 - 2 * t_edge)

t = np.maximum(t_lamp, t_edge)

# --- break the contour with value noise so it reads as wash, not filter ----
def noise(h, w, seed):
    f = np.random.default_rng(seed).random((h, w)).astype(np.float32)
    return np.asarray(Image.fromarray((f * 255).astype(np.uint8))
                      .resize((W, H), Image.Resampling.BICUBIC)).astype(np.float32) / 255.0

n = 0.58 * noise(9, 16, 3) + 0.42 * noise(24, 42, 11)
n = (n - n.min()) / (n.max() - n.min() + 1e-6)

# mottle the darkness amount so even the extreme border is uneven
strength = np.clip(t * (0.70 + 0.34 * n), 0, 0.96)

# --- 1. global tone-down: pull the glare off the pale ground ---------------
out = 255.0 * np.power(np.clip(a, 0, 255) / 255.0, 1.12)

# --- 2. multiply the wash in, keeping hue and brush texture -----------------
out = out * (1.0 - 0.56 * strength[..., None])

# --- 3. float charcoal ink into the deepest part of the falloff ------------
charcoal = np.array([44.0, 40.0, 38.0], dtype=np.float32)
k = (np.clip((strength - 0.45) / 0.52, 0, 1) * 0.22)[..., None]
out = out * (1 - k) + charcoal * k

# --- 4. desaturate only the deepest wash ----------------------------------
luma = (out * np.array([0.299, 0.587, 0.114], dtype=np.float32)).sum(axis=2, keepdims=True)
d = (np.clip((strength - 0.55) / 0.42, 0, 1) * 0.26)[..., None]
out = out * (1 - d) + luma * d

out = np.clip(out, 0, 255).astype(np.uint8)
final = Image.fromarray(out).resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)

# --- 5. reshape highlights and lay paper tooth at FINAL resolution ---------
# (grain added before the downscale is averaged away, which is why the first
#  pass left the card faces looking like flat white plastic)
f = np.asarray(final).astype(np.float32)
H2, W2, _ = f.shape
L = f.mean(axis=2, keepdims=True)
w = np.clip((L - 208.0) / 42.0, 0, 1)
target = 208.0 + (np.clip(L, 208, 255) - 208.0) * 0.50
f = f * (1.0 + (target / np.maximum(L, 1.0) - 1.0) * w)
f = f * (1 - w * np.array([0.0, 0.020, 0.080], dtype=np.float32))   # cream tint

def noise2(h, w_, seed):
    r = np.random.default_rng(seed).random((h, w_)).astype(np.float32)
    return np.asarray(Image.fromarray((r * 255).astype(np.uint8))
                      .resize((W2, H2), Image.Resampling.BICUBIC)).astype(np.float32) / 255.0

mott = (noise2(11, 19, 31) - 0.5)
f = f + mott[..., None] * (w * 9.0 + 3.0)

# two octaves of fine grain: paper tooth on the cards, wash granulation in the ground
g1 = np.random.default_rng(21).normal(0, 3.5, (H2, W2, 1)).astype(np.float32)
g2 = np.random.default_rng(22).normal(0, 1.5, (H2, W2, 1)).astype(np.float32)
strength2 = np.asarray(Image.fromarray((np.clip(strength, 0, 1) * 255).astype(np.uint8))
                       .resize((W2, H2), Image.Resampling.BILINEAR)).astype(np.float32) / 255.0
f = f + (g1 + g2) * (0.55 + 0.50 * strength2[..., None] + 0.45 * w)

f = np.clip(f, 0, 255).astype(np.uint8)
final = Image.fromarray(f).filter(ImageFilter.UnsharpMask(radius=1.5, percent=55, threshold=2))

quality = 88
while True:
    final.save(SRC, 'JPEG', quality=quality, optimize=True, progressive=True)
    size = os.path.getsize(SRC)
    if size <= MAX_BYTES - 10240 or quality <= 74:
        break
    quality -= 2

b = np.asarray(Image.open(SRC).convert('RGB')).astype(int)
print(f'wrote {SRC} {final.size} {size} bytes q{quality} overall mean {int(b.mean())}')
for name, sl in (('top', b[:8]), ('bottom', b[-8:]), ('left', b[:, :8]), ('right', b[:, -8:])):
    print(f'  {name:6s} mean {int(sl.mean()):3d}  frac>230 {(sl.min(axis=2) > 230).mean():.3f}  max {sl.max()}')
print('corners (32px):')
for name, sl in (('TL', b[:32, :32]), ('TR', b[:32, -32:]), ('BL', b[-32:, :32]), ('BR', b[-32:, -32:])):
    print(f'  {name} mean {int(sl.mean())}')
