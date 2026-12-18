#!/usr/bin/env python3
"""Vision QC for hero image via fal any-llm/vision (no OpenRouter key available)."""
import base64
import json
import os
import sys

import fal_client

IMG = sys.argv[1]

PROMPT = (
    "You are a strict photo editor QC-ing a hero image for a stock-market "
    "article about Cerebras wafer-scale AI chips. Answer in this exact form:\n"
    "SCENE: <one sentence: what is actually depicted, and is the main object a "
    "silicon wafer?>\n"
    "WAFER: <YES/NO - does the main object clearly read as a silicon wafer "
    "(circular disc, die grid, iridescent/mirror surface)?>\n"
    "TEXT: <YES/NO + quote any text/letters/numbers/logos seen>\n"
    "PHOTO: <PASS/FAIL - is this photo-realistic stock photography, not "
    "digital art / neon / abstract / illustration?>\n"
    "DATACENTER: <YES/NO - any data center hallway, server aisle or server racks?>\n"
    "FACES: <YES/NO - any people's faces in focus?>\n"
    "VERDICT: <CLEAN or REJECT>\n"
)


def load_fal_key():
    p = "/home/chino/hermes-workspace/studio-api/.env"
    if os.path.exists(p):
        for line in open(p):
            if line.startswith("FAL_KEY="):
                k = line.split("=", 1)[1].strip().strip('"').strip("'")
                os.environ["FAL_KEY"] = k
                return k
    return os.environ.get("FAL_KEY")


load_fal_key()
b64 = base64.b64encode(open(IMG, "rb").read()).decode()
url = "data:image/jpeg;base64," + b64

for model in ("google/gemini-2.5-flash", "openai/gpt-4o-mini",
              "google/gemini-flash-1.5"):
    try:
        res = fal_client.subscribe(
            "fal-ai/any-llm/vision",
            arguments={"model": model, "prompt": PROMPT,
                       "image_url": url, "max_tokens": 400},
        )
        print("MODEL:", model)
        print(res.get("output") or res)
        break
    except Exception as e:
        print(f"[{model}] failed: {str(e)[:300]}")
