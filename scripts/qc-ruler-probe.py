#!/usr/bin/env python3
"""Ask a vision model for pixel geometry of an object using a numbered ruler overlay.

Usage: qc-ruler-probe.py <img> x0 y0 x1 y1 <scale> "<question>"
Ruler: ticks every 10 px of ORIGINAL coordinates, major ticks labelled every 50.
"""
import base64
import json
import sys

import requests
from PIL import Image, ImageDraw

KEY_PATH = "/home/chino/video_output/.gemini_key"
MODEL = "gemini-2.5-flash"


def main():
    img = sys.argv[1]
    x0, y0, x1, y1 = map(int, sys.argv[2:6])
    scale = float(sys.argv[6])
    q = sys.argv[7]

    base = Image.open(img).convert("RGB").crop((x0, y0, x1, y1))
    w, h = base.width, base.height
    im = base.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    # rulers outside the art: pad the canvas
    pad = 46
    canvas = Image.new("RGB", (im.width + pad, im.height + pad), (255, 255, 255))
    canvas.paste(im, (pad, pad))
    d = ImageDraw.Draw(canvas)
    for x in range(0, w + 1, 10):
        px = pad + x * scale
        major = (x + x0) % 50 == 0
        d.line([(px, pad - (16 if major else 8)), (px, pad - 2)], fill=(200, 0, 0), width=2)
        if major:
            d.text((px - 10, 2), str(x + x0), fill=(200, 0, 0))
    for y in range(0, h + 1, 10):
        py = pad + y * scale
        major = (y + y0) % 50 == 0
        d.line([(pad - (16 if major else 8), py), (pad - 2, py)], fill=(200, 0, 0), width=2)
        if major:
            d.text((2, py - 4), str(y + y0), fill=(200, 0, 0))
    out = "/tmp/ruler_%d_%d.jpg" % (x0, y0)
    canvas.save(out, "JPEG", quality=93)

    prompt = (q + "\n\nThe red rulers around the picture are labelled in ORIGINAL IMAGE PIXEL "
              "COORDINATES (x along the top, y down the left). Read the tick numbers and answer "
              "with pixel numbers.")
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(out, "rb").read()).decode()
    payload = {"contents": [{"parts": [{"text": prompt},
                                       {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 500,
                                    "thinkingConfig": {"thinkingBudget": 0}}}
    r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL,
                      headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                      data=json.dumps(payload), timeout=120)
    j = r.json()
    print("OVERLAY=", out)
    try:
        print(j["candidates"][0]["content"]["parts"][0]["text"].strip())
    except Exception:  # noqa: BLE001
        print("ERR", r.status_code, json.dumps(j)[:400])


if __name__ == "__main__":
    main()
