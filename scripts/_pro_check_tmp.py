#!/usr/bin/env python3
"""Ask gemini-2.5-pro whether an image region really contains written characters."""
import base64
import json
import sys

import requests
from PIL import Image

KEY_PATH = "/home/chino/video_output/.gemini_key"
PROMPT = (
 "You are a strict print-QA inspector for an illustrated magazine. This is a crop "
 "of a hand-inked watercolour illustration. Question: is there any REAL lettering "
 "— readable letters, a word, a sign, a newspaper masthead, a signature, a credit "
 "scrawl, a watermark, or numbers? Ink hatching, dots and brush texture are NOT "
 "lettering. Answer in this exact form, nothing else:\n"
 "LETTERING: YES or NO\n"
 "IF YES -> quote the characters exactly, and say which object they sit on.\n"
 "FRAME: one sentence describing only what is visibly in the frame (no people, no invented detail)."
)


def main(path, model="gemini-2.5-pro"):
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {"contents": [{"parts": [{"text": PROMPT},
                                       {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 500}}
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=180)
    j = r.json()
    try:
        print(f"[{model}] {path}")
        print(j["candidates"][0]["content"]["parts"][0]["text"].strip())
    except Exception:
        print(json.dumps(j)[:400])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "gemini-2.5-pro")
