#!/usr/bin/env python3
"""QC a hero candidate against the factory-floor brief via fal any-llm/vision."""
import base64
import json
import os
import sys

IMG = sys.argv[1]

for p in ("/home/chino/hermes-workspace/studio-api/.env",):
    if os.path.exists(p):
        with open(p) as f:
            for line in f:
                if line.startswith("FAL_KEY="):
                    os.environ["FAL_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")

import fal_client

Q = (
    "You are a photo editor judging this image as a news-article hero banner about a computer "
    "maker's AI server backlog. Answer each numbered line briefly and bluntly.\n"
    "1. Is this a real photograph (camera/stock photography) or a computer render / digital art?\n"
    "2. Is the setting a FACTORY / MANUFACTURING or ASSEMBLY plant (workbenches, production line, "
    "conveyor, tooling, industrial hall) or a DATA CENTRE (long hallway, aisle of server racks, "
    "cold-aisle blue glow, glass machine room)?\n"
    "3. Is there a human technician/worker visible, and what are they doing?\n"
    "4. List every piece of legible text, lettering, numeral, logo, decal, brand name or watermark. "
    "Say 'none' if truly none.\n"
    "5. Any neon, glowing lines, digital-art effects, abstract or geometric patterns?\n"
    "6. Any obvious AI defects (melted machinery, extra limbs, garbled hands, nonsense shapes)?\n"
    "7. Describe the composition and depth of field in one sentence.\n"
    "8. FINAL: USABLE or REJECT, then one sentence why."
)

with open(IMG, "rb") as f:
    b64 = base64.b64encode(f.read()).decode()

out = fal_client.subscribe(
    "fal-ai/any-llm/vision",
    arguments={
        "model": "google/gemini-flash-1.5",
        "prompt": Q,
        "image_url": "data:image/jpeg;base64," + b64,
    },
)
print(str(out.get("output", json.dumps(out)))[:4000])
