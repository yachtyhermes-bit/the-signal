#!/usr/bin/env python3
"""Locate lettering inside a box using gemini-2.5-pro on sub-tiles."""
import base64
import json
import sys

import requests
from PIL import Image

KEY_PATH = "/home/chino/video_output/.gemini_key"
PROMPT = ("Crop of a hand-inked watercolour illustration. Is there REAL lettering "
          "(readable letters, a word, a masthead, a signature, numbers, a watermark)? "
          "Hatching and texture are not lettering. Reply exactly:\n"
          "LETTERING: YES or NO\n"
          "TEXT: <the characters>\n"
          "PLACE: <which object, and where in this crop: left/centre/right, top/middle/bottom>\n"
          "BOX: <x0>,<y0>,<x1>,<y1> as fractions of this crop (0-1, origin top-left)\n"
          "If NO, give just LETTERING: NO and a one-line description.")


def ask(key, path, model="gemini-2.5-pro"):
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {"contents": [{"parts": [{"text": PROMPT},
                                       {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 900}}
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=180)
    j = r.json()
    try:
        return j["candidates"][0]["content"]["parts"][0]["text"].strip().replace("\n", " | ")
    except Exception:
        return "ERR " + json.dumps(j)[:150]


def main(src, x0, y0, x1, y1, nx, ny):
    key = open(KEY_PATH).read().strip()
    im = Image.open(src)
    tw, th = (x1 - x0) / nx, (y1 - y0) / ny
    for j in range(ny):
        for i in range(nx):
            a0, b0 = int(x0 + i * tw), int(y0 + j * th)
            a1, b1 = int(x0 + (i + 1) * tw), int(y0 + (j + 1) * th)
            c = im.crop((a0, b0, a1, b1))
            f = max(2, int(900 / max(c.width, 1)))
            c = c.resize((c.width * f, c.height * f), Image.Resampling.LANCZOS)
            p = f"/tmp/sub_{j}_{i}.jpg"
            c.save(p, "JPEG", quality=92)
            print(f"[{a0},{b0}-{a1},{b1}] {ask(key, p)}", flush=True)


if __name__ == "__main__":
    v = sys.argv[1:]
    main(v[0], int(v[1]), int(v[2]), int(v[3]), int(v[4]), int(v[5]), int(v[6]))
