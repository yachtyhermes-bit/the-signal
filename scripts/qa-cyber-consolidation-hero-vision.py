#!/usr/bin/env python3
"""Vision QA for the cybersecurity platform consolidation SOC hero.

Usage: python3 qa-cyber-consolidation-hero-vision.py <image.jpg>
"""
import base64
import os
import sys

IMG = sys.argv[1]

Q = (
    "You are a strict photo editor inspecting a news-site hero image. Answer in "
    "EXACTLY these lines, no preamble:\n"
    "TEXT: YES or NO, then list every legible OR garbled letter, word, number, digit, "
    "logo, brand mark or watermark anywhere in frame (NONE if none).\n"
    "DATACENTER: YES or NO, then say whether the frame reads as a data center / server room "
    "(server racks, aisle of cabinets, blinking hardware walls, cable trays) rather than an "
    "office or security operations centre.\n"
    "PEOPLE: YES or NO, then how many people and what are they doing.\n"
    "BANNED: YES or NO, then list any of these present: neon or synthwave colours, glowing "
    "geometric lines, circuit-board patterns, abstract digital art, 3D-render/CGI look, HUD "
    "overlays, holograms.\n"
    "PHOTO: YES or NO, then say whether it reads as a real photograph (lens blur, grain, real "
    "light) rather than an illustration or render.\n"
    "SCENE: three sentences describing exactly what is in the frame, the light, the depth of "
    "field, and the mood.\n"
    "VERDICT: USABLE or REJECT, then one short reason."
)


def load_fal_key():
    env_path = "/home/chino/hermes-workspace/studio-api/.env"
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith("FAL_KEY="):
                    os.environ["FAL_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
                    return os.environ["FAL_KEY"]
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
