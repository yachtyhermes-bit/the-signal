#!/usr/bin/env python3
"""QC a hero candidate via fal any-llm/vision for the RKLB article."""
import base64
import json
import sys

import fal_client

sys.path.insert(0, "/home/chino/thesignal/scripts")
import importlib
gen = importlib.import_module("gen-rklb-neutron-hero-20261109")
gen.load_fal_key()

img_path = sys.argv[1]
with open(img_path, "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

question = (
    "You are a photo editor judging this image as a news-article hero banner "
    "for a story about a rocket launch company. Answer each line briefly:\n"
    "1. Does this look like a real photograph taken on a camera, or a computer "
    "render / illustration?\n"
    "2. List every piece of visible text, lettering, numeral, logo, wordmark or "
    "watermark anywhere in the frame. Say 'none' if there is truly none.\n"
    "3. Is there a rocket visible? Describe its shape, colour and whether it "
    "stands upright on a launch pad.\n"
    "4. Is a launch pad / launch site clearly readable? What ground structures, "
    "tower or hardware are visible?\n"
    "5. What is behind the rocket — do you see ocean, hills, horizon? Describe "
    "the sky and light quality (is it dawn / golden / hazy?).\n"
    "6. Is there any vapour, frost or venting visible near the rocket?\n"
    "7. Any neon, glowing lines, geometric patterns, holograms, data center or "
    "server racks?\n"
    "8. Composition: is the rocket well framed and dominant, or small/lost in "
    "empty sky? Is the frame cluttered?\n"
    "9. Any obvious rendering defects (melted machinery, duplicated parts, "
    "impossible geometry)?\n"
    "10. FINAL: USABLE or REJECT, and one sentence why."
)

result = fal_client.subscribe(
    "fal-ai/any-llm/vision",
    arguments={
        "model": "google/gemini-flash-1.5",
        "prompt": question,
        "image_url": "data:image/jpeg;base64," + b64,
    },
)
print(result.get("output", json.dumps(result))[:5000])
