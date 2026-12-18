#!/usr/bin/env python3
"""Probe one region of a hero image at high zoom and ask a specific question.

Usage: qc-region-probe.py <img> x0 y0 x1 y1 <scale> "<question>"
"""
import base64
import json
import sys

import requests
from PIL import Image

KEY_PATH = "/home/chino/video_output/.gemini_key"
MODEL = "gemini-2.5-flash"


def main():
    img, x0, y0, x1, y1, scale = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6])
    q = sys.argv[7]
    im = Image.open(img).convert("RGB").crop((x0, y0, x1, y1))
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    path = "/tmp/probe_%d_%d.jpg" % (x0, y0)
    im.save(path, "JPEG", quality=93)
    prompt = (q + "\n\nAnswer concisely but precisely. If you report a position, give it as "
              "fractions of the CROP width/height (0.0-1.0) for left, right, top, bottom.")
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "contents": [{"parts": [{"text": prompt},
                                {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 600,
                             "thinkingConfig": {"thinkingBudget": 0}},
    }
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL,
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=120)
    j = r.json()
    print("CROP=%s size=%s" % (path, im.size))
    try:
        print(j["candidates"][0]["content"]["parts"][0]["text"].strip())
    except Exception:  # noqa: BLE001
        print("ERR", r.status_code, json.dumps(j)[:400])


if __name__ == "__main__":
    main()
