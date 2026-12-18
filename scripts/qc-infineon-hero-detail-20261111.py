#!/usr/bin/env python3
"""Detailed vision QC for a candidate hero (no image generation, vision only)."""
import base64
import os
import sys

IMG = sys.argv[1]

Q = (
    "You are auditing a stock-photo hero image for a financial news site. "
    "Answer concisely, one line per item:\n"
    "1. SCENE: what exactly is shown (objects, materials, setting)?\n"
    "2. WAFER_OR_MODULE: is there a silicon/semiconductor wafer or power "
    "module, and does it read as such (rainbow diffraction, device pattern, "
    "bond wires) or does it look like a plain metal disc?\n"
    "3. CLEANROOM: does it read as a semiconductor cleanroom / lab (bunny suit, "
    "FOUP, wafer handling equipment)? YES/NO + why.\n"
    "4. LIGHT: is the light amber/yellow/warm realistic industrial lighting? "
    "Any neon, glow, synthwave, holograms, glowing lines, HUD overlays? "
    "YES/NO.\n"
    "5. TEXT_LOGOS: any legible or garbled text, letters, numbers, logos, "
    "watermark, captions? List them or say NONE.\n"
    "6. DATACENTER: any server racks, server aisle, server room, rows of "
    "computers? YES/NO.\n"
    "7. PHOTO_QUALITY: does it look like a real photograph (lens blur, grain, "
    "realistic light) or CGI/render/illustration?\n"
    "8. ANATOMY: any malformed hands, arms, faces or extra limbs? Describe.\n"
    "9. VERDICT: GOOD / ACCEPTABLE / BAD for this brief, one sentence why."
)


def load_fal_key():
    for env_path in ("/home/chino/hermes-workspace/studio-api/.env",):
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    if line.startswith("FAL_KEY="):
                        key = line.split("=", 1)[1].strip().strip('"').strip("'")
                        os.environ["FAL_KEY"] = key
                        return key
    return os.environ.get("FAL_KEY")


def main():
    import fal_client
    load_fal_key()
    with open(IMG, "rb") as f:
        url = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    out = fal_client.subscribe(
        "fal-ai/any-llm/vision",
        arguments={"prompt": Q, "image_url": url, "model": "google/gemini-flash-1.5"},
    )
    print(str(out.get("output", out)).strip())


if __name__ == "__main__":
    main()
