#!/usr/bin/env python3
"""Full-image QA: lettering + retouch artifacts, gemini-2.5-pro."""
import base64
import json
import sys

import requests

KEY_PATH = "/home/chino/video_output/.gemini_key"
PROMPT = ("Print QA for an illustrated magazine hero image. Answer exactly:\n"
 "LETTERING: YES or NO — any readable letters, words, masthead, headline, label, logo "
 "wordmark, signature, initials, digits or watermark ANYWHERE. Ink hatching, ruled "
 "column lines and abstract pen scribbles are NOT lettering.\n"
 "TEXT: <verbatim characters, or 'none'>\n"
 "BOX: <x0>,<y0>,<x1>,<y1> fractions of the full image, or 'none'\n"
 "PEOPLE: YES or NO\n"
 "ARTIFACT: YES or NO — any obvious erased rectangle, smudge, blurred patch, pasted "
 "block or unnatural flat stripe?\n"
 "ARTIFACT_WHERE: <location or 'none'>\n"
 "MARGIN: YES or NO — any unpainted white margin or border round the edge?\n"
 "FRAME: one sentence describing exactly what is in the picture (no people, no invention).")


def main(path):
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {"contents": [{"parts": [{"text": PROMPT},
                                       {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 1400}}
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
