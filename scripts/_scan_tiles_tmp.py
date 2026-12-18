#!/usr/bin/env python3
"""Whole-image tile scan for lettering."""
import base64
import json
import sys

import requests
from PIL import Image

KEY_PATH = "/home/chino/video_output/.gemini_key"
PROMPT = ("Magnified patch of a hand-inked watercolour illustration. Are there clearly "
          "written characters (letters, words, numbers), a logo wordmark or a signature? "
          "Reply on one line: 'YES | <exact characters> | <object they sit on> | "
          "horizontal position in this patch as a fraction 0-1, vertical position as a fraction 0-1' "
          "or 'NO | <short description of the patch>'. Only say YES for shapes that are "
          "unmistakably written characters, not hatching or pen texture.")


def ask(key, path):
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {"contents": [{"parts": [{"text": PROMPT},
                                       {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 120,
                                    "thinkingConfig": {"thinkingBudget": 0}}}
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=120)
    j = r.json()
    try:
        return j["candidates"][0]["content"]["parts"][0]["text"].strip().replace("\n", " ")
    except Exception:
        return "ERR " + json.dumps(j)[:100]


def main(src, nx=5, ny=3):
    key = open(KEY_PATH).read().strip()
    im = Image.open(src)
    W, H = im.size
    tw, th = W / nx, H / ny
    for j in range(ny):
        for i in range(nx):
            bx0, by0 = int(i * tw), int(j * th)
            bx1, by1 = int((i + 1) * tw), int((j + 1) * th)
            c = im.crop((bx0, by0, bx1, by1))
            c = c.resize((760, int(760 * c.height / c.width)), Image.Resampling.LANCZOS)
            p = f"/tmp/scan_{j}_{i}.jpg"
            c.save(p, "JPEG", quality=90)
            print(f"[{bx0},{by0}-{bx1},{by1}] {ask(key, p)}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
