#!/usr/bin/env python3
"""Vision QA for a hero where a person IS expected: checks for any legible text
and describes the scene. Usage: qa-people.py <image.jpg>"""
import base64
import os
import sys

IMG = sys.argv[1]
Q = (
    "You are a strict QA inspector for a financial news site hero image.\n"
    "Answer in EXACTLY three lines, no preamble:\n"
    "TEXT: YES or NO, then list every legible OR garbled letter, word, number, digit, tick mark, "
    "logo, brand name, watermark or on-screen chart label you can see anywhere in the frame "
    "(say NONE if none). Be picky: any visible glyph counts as YES.\n"
    "REALISM: PHOTO or ART, then one sentence saying whether it looks like a real photograph or "
    "like digital/AI art.\n"
    "SCENE: one precise sentence describing who is in frame, what they are doing, what they hold, "
    "the lighting, and the setting.\n"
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
