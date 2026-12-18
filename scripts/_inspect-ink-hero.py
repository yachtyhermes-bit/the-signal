#!/usr/bin/env python3
"""Inspect an ink+watercolour hero: text, medium lane, scene content."""
import base64
import json
import sys

import requests

KEY_PATH = "/home/chino/video_output/.gemini_key"
MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]

PROMPT = """You are a strict art-director QA inspector for an editorial site whose hero images are hand-inked pen-and-watercolour TECHNICAL ILLUSTRATIONS.

Answer in EXACTLY this format, nothing else:

TEXT: <YES or NO> — <exact text you can read, or "none">
CORNER_MARK: <YES or NO> — any text-like mark, signature, scrawl, stamp or watermark in any corner or along the bottom edge?
MEDIUM: <"ink+watercolour illustration" | "photograph" | "3D render/CGI" | "digital painting"> — and one clause why
SCENE: <one or two sentences: what objects are actually visible and what is happening>
CLEANROOM: <YES or NO> — does it read as a semiconductor fab cleanroom with wafer-handling equipment?
BUNNY_SUIT: <YES or NO> — is a technician in a full cleanroom bunny suit visible?
WAFERS: <YES or NO> — are silicon wafers or a wafer pod/carrier clearly visible?
SERVER_AISLE: <YES or NO> — does it look like a generic server room, data-center rack aisle, or cable-run hallway instead?
NEON: <YES or NO> — any neon, glowing lines, synthwave colour, or glossy digital sheen?
FRAME: <YES or NO> — is there a drawn border, white margin, or unfilled white edge?
PALETTE: <one clause on whether colours read as concrete grey / cream / burnt orange / dusty blue on a dark painted ground>
OVERALL: <one sentence verdict: would this pass as a house-style ink+watercolour technical illustration? what is the single biggest flaw?>"""


def load_key():
    with open(KEY_PATH) as f:
        return f.read().strip()


def inspect(path):
    key = load_key()
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": PROMPT},
                    {"inline_data": {"mime_type": "image/jpeg", "data": b64}},
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "maxOutputTokens": 900,
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }
    last = None
    for model in MODELS:
        url = "https://generativelanguage.googleapis.com/v1beta/models/" f"{model}:generateContent"
        r = requests.post(
            url, headers={"x-goog-api-key": key, "Content-Type": "application/json"},
            data=json.dumps(payload), timeout=120,
        )
        if r.status_code == 200:
            j = r.json()
            try:
                return model, j["candidates"][0]["content"]["parts"][0]["text"].strip()
            except Exception as e:  # noqa: BLE001
                return model, f"PARSE ERROR {e}: {json.dumps(j)[:300]}"
        last = f"{model} -> HTTP {r.status_code}: {r.text[:200]}"
        print(f"  [warn] {last}")
    return None, last


if __name__ == "__main__":
    model, out = inspect(sys.argv[1])
    print(f"MODEL={model}")
    print(out)
