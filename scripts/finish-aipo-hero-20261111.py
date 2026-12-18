#!/usr/bin/env python3
"""Restore the ATTEMPT-1 AIPO hero from its existing fal URL (no new generation),
re-finalize to 1536x864 JPEG under the byte cap, and mirror to _backup_dist.

NOTE: re-download of an already-generated asset only. No fal call is made.
"""
import os
import shutil
import subprocess
import sys
import tempfile

import requests
from PIL import Image

SLUG = "etf-review-aipo-2026-11-11"
OUTPUT = f"/home/chino/thesignal/public/img/articles/{SLUG}.jpg"
BACKUP = f"/home/chino/thesignal/_backup_dist/img/articles/{SLUG}.jpg"
URL = "https://v3b.fal.media/files/b/0ab21179/Cd6Nx5HKv3ZO8X3xQhRJg.jpg"
W, H = 1536, 864
MAX_BYTES = 480 * 1024

r = requests.get(URL, timeout=180)
r.raise_for_status()
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
with open(OUTPUT, "wb") as f:
    f.write(r.content)
img = Image.open(OUTPUT).convert("RGB")
print(f"downloaded orig size={img.size} bytes={len(r.content)}")

w, h = img.size
ratio = W / H
cur = w / h
if cur > ratio:
    nw = int(h * ratio)
    img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
elif cur < ratio:
    nh = int(w / ratio)
    img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
img = img.resize((W, H), Image.LANCZOS)

for q in (93, 91, 89, 87, 85, 82, 79):
    img.save(OUTPUT, "JPEG", quality=q, optimize=True, progressive=True)
    size = os.path.getsize(OUTPUT)
    if size <= MAX_BYTES:
        print(f"saved q={q} bytes={size}")
        break
else:
    print(f"WARNING bytes={os.path.getsize(OUTPUT)}")

shutil.copyfile(OUTPUT, BACKUP)
print(f"mirrored -> {BACKUP}")
for p in (OUTPUT, BACKUP):
    v = Image.open(p)
    print(f"VERIFY {p} {v.size[0]}x{v.size[1]} bytes={os.path.getsize(p)}")

exe = shutil.which("tesseract")
if exe:
    with tempfile.TemporaryDirectory() as td:
        base = os.path.join(td, "ocr")
        subprocess.run([exe, OUTPUT, base, "--psm", "11", "tsv"],
                       capture_output=True, timeout=180)
        tsv = base + ".tsv"
        readable = []
        if os.path.exists(tsv):
            rows = [ln.rstrip("\n").split("\t") for ln in open(tsv, errors="ignore") if ln.strip()]
            for row in rows[1:]:
                if len(row) < 12:
                    continue
                try:
                    conf = float(row[10])
                except ValueError:
                    continue
                txt = row[11].strip()
                if conf >= 70 and len("".join(c for c in txt if c.isalnum())) >= 3:
                    readable.append((txt, conf))
        print("OCR:", "clean" if not readable else f"WARNING {readable[:10]}")
else:
    print("OCR: tesseract not found")
