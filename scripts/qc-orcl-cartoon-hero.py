#!/usr/bin/env python3
"""QC a cartoon hero: legible label spelling, banned signatures/watermarks, banned compositions."""
import base64
import json
import sys

import requests

KEY_PATH = "/home/chino/video_output/.gemini_key"
MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]

PROMPT = """You are a strict image QA inspector for a satirical editorial cartoon hero. Look carefully and answer in EXACTLY this format, nothing else:

TEXT: <all legible text you can read, quoted exactly, including partially painted or half-finished lettering; or "no legible text">
SIGN_LETTERS: <list every sign/lettering in the image and spell out exactly the characters it shows>
SIGNATURE: <YES or NO> - any artist signature, initials, monogram, stamp, chop mark, or handwriting in any corner or margin
WATERMARK: <YES or NO> - any watermark, logo, brand mark, or watermark-style overlay
STYLE: <"cartoon/illustration" or "photo/render"> and one sentence why
COMPOSITION: <one sentence: what is actually happening in the scene, who is where>
SERVER_ROOM: <YES or NO> - is this a data-center hallway, server room, server aisle, or GPU rack interior corridor?
PROBLEMS: <bullet list of any defects: garbled/gibberish lettering, misspelled label, extra fake letters, broken anatomy, duplicated figures, unreadable signage, or NONE>"""


def inspect(path):
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "contents": [{"parts": [{"text": PROMPT},
                                {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 900,
                             "thinkingConfig": {"thinkingBudget": 0}},
    }
    for model in MODELS:
        url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model
        r = requests.post(url, headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                          data=json.dumps(payload), timeout=120)
        if r.status_code == 200:
            j = r.json()
            try:
                return model, j["candidates"][0]["content"]["parts"][0]["text"].strip()
            except Exception as e:  # noqa: BLE001
                return model, "PARSE ERROR %s: %s" % (e, json.dumps(j)[:300])
        print("  [warn] %s -> HTTP %s: %s" % (model, r.status_code, r.text[:200]))
    return None, "all models failed"


if __name__ == "__main__":
    model, out = inspect(sys.argv[1])
    print("MODEL=%s" % model)
    print(out)
