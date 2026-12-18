#!/usr/bin/env python3
"""Full-image lettering localization with gemini-2.5-pro (normalized box)."""
import base64
import json
import sys

import requests

KEY_PATH = "/home/chino/video_output/.gemini_key"
PROMPT = ("You are a print-QA inspector for an illustrated magazine cover. Inspect the "
 "ENTIRE illustration for accidental lettering: readable letters, any word, a newspaper "
 "masthead or headline, a label, a logo wordmark, a signature, initials, a credit scrawl, "
 "a watermark, or digits. Ink hatching and brush texture are NOT lettering.\n"
 "Answer exactly:\n"
 "LETTERING: YES or NO\n"
 "TEXT: <characters, verbatim>\n"
 "WHERE: <object it sits on and where on the page>\n"
 "BOX: <x0>,<y0>,<x1>,<y1> as fractions of the full image width/height, origin top-left\n"
 "COUNT: <how many separate lettering areas>\n"
 "FRAME: one sentence describing exactly what is depicted, no people, no invented detail.")


def main(path):
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {"contents": [{"parts": [{"text": PROMPT},
                                       {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 1200}}
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent",
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=180)
    j = r.json()
    try:
        print(j["candidates"][0]["content"]["parts"][0]["text"].strip())
    except Exception:
        print(json.dumps(j)[:500])


if __name__ == "__main__":
    main(sys.argv[1])
