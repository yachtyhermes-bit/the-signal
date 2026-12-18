#!/usr/bin/env python3
"""Locate any lettering in an image (normalized bounding box) via Gemini."""
import base64
import json
import sys

import requests

KEY_PATH = "/home/chino/video_output/.gemini_key"
PROMPT = """You are inspecting an illustration for accidental lettering.
List EVERY place where letters, words, numbers, a signature, a monogram or a
credit scrawl appear, even faint or small. For each, give its approximate
position using normalized coordinates 0-1 from the TOP-LEFT, in the format:
  ITEM: <exact text> | x0=.. y0=.. x1=.. y1=.. | <where it is on the page>
If there is no lettering at all, output exactly: NONE
Then output a line starting with "DESCRIBE:" giving one plain sentence of what
the picture shows, with no invented detail and no people."""


def main(path):
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "contents": [{"parts": [{"text": PROMPT},
                                {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 900,
                             "thinkingConfig": {"thinkingBudget": 0}},
    }
    r = requests.post(
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        data=json.dumps(payload), timeout=120)
    j = r.json()
    print(j["candidates"][0]["content"]["parts"][0]["text"].strip())


if __name__ == "__main__":
    main(sys.argv[1])
