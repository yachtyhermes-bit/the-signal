#!/usr/bin/env python3
"""Crop a region of a hero, upscale it, and ask Gemini what is there."""
import base64
import json
import sys

import requests
from PIL import Image

KEY_PATH = "/home/chino/video_output/.gemini_key"


def main(path, x0, y0, x1, y1, out="/tmp/zoom.jpg"):
    im = Image.open(path)
    c = im.crop((int(x0), int(y0), int(x1), int(y1)))
    c = c.resize((c.width * 3, c.height * 3), Image.Resampling.LANCZOS)
    c.save(out, "JPEG", quality=92)
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(out, "rb").read()).decode()
    prompt = ("This is a magnified crop of an illustration. Is there any "
              "lettering, word, signature or monogram visible? If yes quote it "
              "exactly and say roughly where it sits in this crop (left/right, "
              "top/bottom, and what object it is printed on). If none, say NONE. "
              "Then describe the objects visible.")
    payload = {"contents": [{"parts": [{"text": prompt},
                                       {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 400,
                                    "thinkingConfig": {"thinkingBudget": 0}}}
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=120)
    j = r.json()
    print(f"crop={out} box={im.crop((int(x0),int(y0),int(x1),int(y1))).size}")
    print(j["candidates"][0]["content"]["parts"][0]["text"].strip())


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4]))
