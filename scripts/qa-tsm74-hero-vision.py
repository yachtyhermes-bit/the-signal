#!/usr/bin/env python3
"""Vision QA for the TSM 74%-share ink hero.

Checks: (a) fab/cleanroom scene, (b) no lettering/signature, (c) no white border
or drawn frame, (d) not photoreal and not neon.

Usage: qa-tsm74-hero-vision.py <image.jpg>
"""
import base64
import json
import sys

import requests

KEY_PATH = "/home/chino/video_output/.gemini_key"
MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]

PROMPT = """You are a strict art-direction QA inspector for hand-inked editorial hero illustrations.

Answer in EXACTLY this format, nothing else:

SCENE: <one sentence on what the picture actually shows>
FAB: <YES or NO> — does it read as a semiconductor fabrication cleanroom / fab bay (bunny suits, wafer, steppers, wafer pods)?
TEXT: <YES or NO> — is there ANY lettering at all: text, words, numbers, signage lettering, logo, brand name, caption, watermark, or artist signature/scrawl in any corner?
TEXTLIST: <the exact lettering you see and where, or "none">
BORDER: <YES or NO> — is there a white margin, white border strip, or drawn rectangular frame around the image edge?
PHOTOREAL: <YES or NO> — does it look like a photograph or 3D/CGI render rather than a drawn ink-and-watercolour illustration?
NEON: <YES or NO> — are there neon / synthwave / glowing-line / digital-sheen elements?
STYLE: <one sentence on whether it reads as fine-liner ink linework with flat watercolour wash>
VERDICT: <PASS if FAB=YES and TEXT=NO and BORDER=NO and PHOTOREAL=NO and NEON=NO, else FAIL>"""


def inspect(path):
    key = open(KEY_PATH).read().strip()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "contents": [{"parts": [
            {"text": PROMPT},
            {"inline_data": {"mime_type": "image/jpeg", "data": b64}},
        ]}],
        "generationConfig": {
            "temperature": 0,
            "maxOutputTokens": 900,
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }
    last = None
    for model in MODELS:
        url = ("https://generativelanguage.googleapis.com/v1beta/models/"
               f"{model}:generateContent")
        r = requests.post(url,
                          headers={"x-goog-api-key": key,
                                   "Content-Type": "application/json"},
                          data=json.dumps(payload), timeout=180)
        if r.status_code == 200:
            j = r.json()
            try:
                return model, j["candidates"][0]["content"]["parts"][0]["text"].strip()
            except Exception as e:  # noqa: BLE001
                return model, f"PARSE ERROR {e}: {json.dumps(j)[:300]}"
        last = f"{model} -> HTTP {r.status_code}: {r.text[:200]}"
        print(f"  [warn] {last}", file=sys.stderr)
    return None, last or "no model responded"


if __name__ == "__main__":
    model, out = inspect(sys.argv[1])
    print(f"MODEL={model}")
    print(out)
