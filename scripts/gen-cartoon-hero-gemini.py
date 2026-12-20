#!/usr/bin/env python3
"""Cartoon-lane hero generator using Gemini image model (FAL fallback).

Same STYLE prompt as gen-cartoon-hero.py, rendered via Gemini when the FAL
account is locked. Writes 1920x1080 JPEG to both trees.

Usage:
  SLUG=<slug> SUBJECT="a scene description" python3 scripts/gen-cartoon-hero-gemini.py
"""
import base64
import importlib.util
import json
import os
import sys

import requests
from PIL import Image

HERE = "/home/chino/thesignal/scripts"
spec = importlib.util.spec_from_file_location("cartoon", f"{HERE}/gen-cartoon-hero.py")
cartoon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cartoon)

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
    slug = sys.argv[1]
    subject = os.environ["SUBJECT"].strip()
    details = os.environ.get("DETAILS", "").strip()
    prompt = cartoon.build_prompt(subject, "", details)
    out = os.path.join(OUT_DIR, slug + ".jpg")
    backup = os.path.join(BACKUP_DIR, slug + ".jpg")
    raw = f"/tmp/{slug}-gemini-cartoon.png"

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
        data=json.dumps(payload), timeout=300,
    )
    r.raise_for_status()
    j = r.json()
    parts = j["candidates"][0]["content"]["parts"]
    saved = False
    for p in parts:
        inline = p.get("inlineData") or p.get("inline_data")
        if inline and inline.get("data"):
            open(raw, "wb").write(base64.b64decode(inline["data"]))
            saved = True
            break
    if not saved:
        print("NO IMAGE:", json.dumps(j)[:500])
        sys.exit(1)

    img = Image.open(raw).convert("RGB")
    print("raw size", img.size)
    cw, ch = img.size
    target = FINAL_W / FINAL_H
    if cw / ch > target:
        nw = int(ch * target)
        img = img.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
    else:
        nh = int(cw / target)
        img = img.crop((0, (ch - nh) // 2, cw, (ch + nh) // 2))
    img = img.resize((FINAL_W, FINAL_H), Image.Resampling.LANCZOS)
    q = 92
    while True:
        img.save(out, "JPEG", quality=q, optimize=True, progressive=True)
        size = os.path.getsize(out)
        if size <= MAX_BYTES or q <= 72:
            break
        q -= 4
    os.makedirs(os.path.dirname(backup), exist_ok=True)
    img.save(backup, "JPEG", quality=q, optimize=True, progressive=True)
    print(f"wrote {out} ({size} bytes, q{q}) and backup ({os.path.getsize(backup)} bytes)")


if __name__ == "__main__":
    main()
