#!/usr/bin/env python3
"""Overlay a lettered grid on a hero image so a vision model can report WHERE things are."""
import base64
import json
import sys

import requests
from PIL import Image, ImageDraw

KEY_PATH = "/home/chino/video_output/.gemini_key"
MODEL = "gemini-2.5-flash"
COLS, ROWS = 8, 5

PROMPT = """This image has a red grid drawn on it: columns lettered A to H left to right, rows numbered 1 to 5 top to bottom. Each cell is labelled in its top-left corner in small red type.

Ignore the red grid lines and red labels. Look at the ARTWORK underneath and answer EXACTLY this format:

SIGNATURE: <cell or cells containing any handwritten signature/initials/artist name, plus what it looks like. Write NONE if absent>
ALL_LETTERING: <for every piece of lettering/letter-like mark in the artwork, give the cell it sits in and transcribe it exactly, one per line. Write NONE if none>
BIGGEST_LETTERING: <cell of the largest most prominent piece of lettering, and what it says>
DRAGON_OR_CLUTTER: <any confusing/unreadable scribbles - cell + description, or NONE>"""


def main(src, out):
    key = open(KEY_PATH).read().strip()
    im = Image.open(src).convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)
    cw, ch = w / COLS, h / ROWS
    for c in range(COLS + 1):
        d.line([(c * cw, 0), (c * cw, h)], fill=(220, 0, 0), width=4)
    for r in range(ROWS + 1):
        d.line([(0, r * ch), (w, r * ch)], fill=(220, 0, 0), width=4)
    for c in range(COLS):
        for r in range(ROWS):
            d.rectangle([c * cw + 3, r * ch + 3, c * cw + 34, r * ch + 26], fill=(255, 255, 255))
            d.text((c * cw + 8, r * ch + 6), "%s%d" % (chr(65 + c), r + 1), fill=(200, 0, 0))
    im.save(out, "JPEG", quality=92)
    b64 = base64.b64encode(open(out, "rb").read()).decode()
    payload = {
        "contents": [{"parts": [{"text": PROMPT},
                                {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 800,
                             "thinkingConfig": {"thinkingBudget": 0}},
    }
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL,
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=120)
    j = r.json()
    try:
        print(j["candidates"][0]["content"]["parts"][0]["text"].strip())
    except Exception:  # noqa: BLE001
        print("ERR", r.status_code, json.dumps(j)[:400])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
