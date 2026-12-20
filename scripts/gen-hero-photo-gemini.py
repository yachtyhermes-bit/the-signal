#!/usr/bin/env python3
"""Photoreal hero fallback: same editorial-photograph STYLE prompt as
gen-hero-photo.py, rendered via the Gemini image model when the FAL account
is locked/exhausted.

Usage:
  SUBJECT="a scene description" /home/chino/video-venv/bin/python3 \
      scripts/gen-hero-photo-gemini.py <slug>
Optional: DETAILS="..."  GEMINI_MODEL=gemini-3-pro-image
"""
import base64
import importlib.util
import json
import os
import sys

import requests
from PIL import Image

HERE = "/home/chino/thesignal/scripts"
spec = importlib.util.spec_from_file_location("photo", f"{HERE}/gen-hero-photo.py")
photo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(photo)

FINAL_W, FINAL_H = 1920, 1080
MAX_BYTES = 400 * 1024
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-pro-image")
OUT_DIR = "/home/chino/thesignal/public/img/articles"
BACKUP_DIR = "/home/chino/thesignal/_backup_dist/img/articles"


def key():
    p = "/home/chino/video_output/.gemini_key"
    if os.path.exists(p):
        k = open(p).read().strip()
        if k:
            return k
    return os.environ.get("GOOGLE_API_KEY")


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: gen-hero-photo-gemini.py <slug>  (SUBJECT env var required)")
    slug = sys.argv[1]
    subject = os.environ["SUBJECT"].strip()
    details = os.environ.get("DETAILS", "").strip()
    prompt = photo.STYLE.format(subject=subject) + photo.NO_TEXT
    if details:
        prompt += " " + details
    out = os.path.join(OUT_DIR, slug + ".jpg")
    backup = os.path.join(BACKUP_DIR, slug + ".jpg")
    raw = f"/tmp/{slug}-gemini-photo.png"

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "imageConfig": {"aspectRatio": "16:9"},
            "responseModalities": ["IMAGE"],
        },
    }
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        headers={"x-goog-api-key": key(), "Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=300,
    )
    if r.status_code != 200:
        print("ERROR", r.status_code, r.text[:600])
        sys.exit(1)
    data = r.json()
    part = None
    for cand in data.get("candidates", []):
        for p in cand.get("content", {}).get("parts", []):
            if "inlineData" in p:
                part = p["inlineData"]
                break
        if part:
            break
    if not part:
        print("ERROR: no image in response", json.dumps(data)[:600])
        sys.exit(1)
    open(raw, "wb").write(base64.b64decode(part["data"]))

    img = Image.open(raw).convert("RGB")
    cw, ch = img.size
    target = FINAL_W / FINAL_H
    if cw / ch > target:
        nw = int(ch * target)
        img = img.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
    else:
        nh = int(cw / target)
        img = img.crop((0, (ch - nh) // 2, cw, (ch + nh) // 2))
    img = img.resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)

    os.makedirs(OUT_DIR, exist_ok=True)
    quality = 90
    while True:
        img.save(out, "JPEG", quality=quality, optimize=True, progressive=True)
        size = os.path.getsize(out)
        if size <= MAX_BYTES or quality <= 72:
            break
        quality -= 4
    os.makedirs(os.path.dirname(backup), exist_ok=True)
    img.save(backup, "JPEG", quality=quality, optimize=True, progressive=True)
    print(f"wrote {out} ({size // 1024} KB, q{quality}) and backup ({MODEL}, raw {cw}x{ch})")


if __name__ == "__main__":
    main()
