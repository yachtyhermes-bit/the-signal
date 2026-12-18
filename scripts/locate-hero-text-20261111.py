#!/usr/bin/env python3
"""Locate any text/print on a hero image so it can be retouched out (vision only)."""
import base64
import os
import sys

IMG = sys.argv[1]

Q = (
    "Look carefully at this photograph for any letters, digits or printed "
    "marking anywhere in the frame. Answer exactly:\n"
    "FOUND: YES or NO\n"
    "STRINGS: the exact characters you can read, comma separated.\n"
    "LOCATION_FRACTION: for each string, its centre position as a fraction of "
    "the image width and height measured from the top-left corner, like "
    "x=0.62,y=0.91.\n"
    "SIZE_FRACTION: approximate width and height of the marked area as a "
    "fraction of the image, like w=0.08,h=0.03.\n"
    "SURROUNDINGS: what material/surface surrounds the marking (so it can be "
    "retouched), plus whether it sits over the wafer, a garment, equipment or "
    "the background."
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
