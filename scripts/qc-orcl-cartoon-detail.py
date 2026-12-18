#!/usr/bin/env python3
"""Zoomed corner/region inspection of a hero JPEG for signatures and props."""
import base64
import json
import sys

import requests
from PIL import Image

KEY_PATH = "/home/chino/video_output/.gemini_key"
MODEL = "gemini-2.5-flash"

PROMPT = """Look at this image and answer EXACTLY this format, nothing else:

SIGNATURE_LOCATION: <if there is any signature/initials/monogram/handwriting-like mark, say WHERE it is (top-left, top-right, bottom-left, bottom-right, middle) and what it looks like. If none, write NONE>
MARKS_IN_CORNERS: <describe any mark, dot, squiggle or lettering in each of the four corners>
OBJECTS: <does the image show each of these: (a) a stack of paper IOUs or a fistful of papers, (b) a golden/brass key, (c) a padlock symbol drawn on a document, (d) a moving van or truck, (e) construction cranes, (f) a large sign with big capital letters? Answer present/absent for each>
LETTERS_ON_SIGN: <if there is a sign, transcribe its letters character by character exactly as painted>
OVERALL: <one sentence on whether this reads as a polished, publishable single-panel editorial cartoon>"""


def call(img_path):
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(img_path, "rb").read()).decode()
    payload = {
        "contents": [{"parts": [{"text": PROMPT},
                                {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 700,
                             "thinkingConfig": {"thinkingBudget": 0}},
    }
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL,
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=120)
    j = r.json()
    try:
        return j["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:  # noqa: BLE001
        return "ERR HTTP %s %s" % (r.status_code, json.dumps(j)[:300])


if __name__ == "__main__":
    src = sys.argv[1]
    out_dir = "/tmp/qc_" + src.split("/")[-1].replace(".jpg", "")
    import os
    os.makedirs(out_dir, exist_ok=True)
    im = Image.open(src)
    w, h = im.size
    crops = {
        "full": im,
        "bottom_right": im.crop((int(w * 0.62), int(h * 0.62), w, h)),
        "bottom_left": im.crop((0, int(h * 0.62), int(w * 0.38), h)),
        "top_right": im.crop((int(w * 0.62), 0, w, int(h * 0.38))),
        "top_left": im.crop((0, 0, int(w * 0.38), int(h * 0.38))),
    }
    for name, c in crops.items():
        p = os.path.join(out_dir, name + ".jpg")
        c = c.convert("RGB")
        if name != "full":
            c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        c.save(p, "JPEG", quality=92)
        print("=== %s (%s) ===" % (name, p))
        print(call(p))
        print()
