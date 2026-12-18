#!/usr/bin/env python3
"""Cross-check a hero image with a second vision model, targeted at text."""
import base64
import os
import sys

IMG = sys.argv[1]
MODEL = sys.argv[2] if len(sys.argv) > 2 else "google/gemini-2.0-flash-001"

Q = (
    "Inspect this photograph closely and answer with numbered lines, no preamble.\n"
    "1. Is there ANY legible word, letter, number or logo anywhere in the frame "
    "(including small street signs, licence plates, window decals, posters, "
    "stickers, screen contents)? Answer YES or NO, and if YES quote it.\n"
    "2. Is this a photograph taken with a real camera (as opposed to an "
    "illustration, 3D render or digital art)? Answer PHOTO or RENDER.\n"
    "3. Is any part of the image a computer server room, data centre, server "
    "rack, or an aisle of equipment racks? Answer YES or NO.\n"
    "4. Describe what is actually in the frame, in one plain sentence.\n"
    "5. Does the image look broken, smeared, garbled, or anatomically wrong "
    "anywhere? Answer YES or NO and say where."
)


def load_key():
    for env_path in ("/home/chino/hermes-workspace/studio-api/.env",
                     "/home/chino/.hermes/profiles/yachty/.env"):
        if os.path.exists(env_path):
            with open(env_path) as f:
                for line in f:
                    if line.strip().startswith("FAL_KEY="):
                        k = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if k:
                            os.environ["FAL_KEY"] = k
                            return k
    return os.environ.get("FAL_KEY")


def main():
    import fal_client
    load_key()
    with open(IMG, "rb") as f:
        url = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    out = fal_client.subscribe(
        "fal-ai/any-llm/vision",
        arguments={"prompt": Q, "image_url": url, "model": MODEL},
    )
    print(f"[model={MODEL}]")
    print(str(out.get("output", out)).strip())


if __name__ == "__main__":
    main()
